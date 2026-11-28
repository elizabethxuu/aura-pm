"""Shared helpers: GitHub API, GitHub Models (OpenAI-compatible) structured calls, comment upsert."""
import json
import os
import re
import urllib.error
import urllib.request

GITHUB_API = "https://api.github.com"
MODELS_URL = "https://models.github.ai/inference/chat/completions"
MODEL = os.environ.get("AURA_MODEL", "openai/gpt-4.1")
STORIES_MARKER = "<!-- aura-pm-stories -->"
DATA_RE = re.compile(r"<!-- aura-pm-data:(.*?) -->", re.S)
OUTPUT_LIMITS = (
    "\n\nOutput limits: your whole answer must fit in roughly 3000 tokens. Be concise: at most 6 findings, "
    "8 criteria, 4 stories, and short sentences. Every required field must be present."
)


def _headers():
    return {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }


def gh(method, path, body=None):
    req = urllib.request.Request(
        f"{GITHUB_API}{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers=_headers(),
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or "null")


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def upsert_comment(repo, number, marker, body):
    comments = gh("GET", f"/repos/{repo}/issues/{number}/comments?per_page=100")
    existing = next((c for c in comments if marker in c["body"]), None)
    if existing:
        gh("PATCH", f"/repos/{repo}/issues/comments/{existing['id']}", {"body": body})
    else:
        gh("POST", f"/repos/{repo}/issues/{number}/comments", {"body": body})


def _default(schema):
    return {"array": [], "string": "", "boolean": False, "object": {}}.get(schema.get("type"))


def fill(schema, value):
    """Models sometimes omit required fields; fill safe empty defaults so rendering never crashes."""
    t = schema.get("type")
    if t == "object" and isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                value[key] = _default(schema["properties"][key])
        for key, sub in schema.get("properties", {}).items():
            if key in value:
                value[key] = fill(sub, value[key])
    elif t == "array" and isinstance(value, list):
        value = [fill(schema.get("items", {}), v) for v in value]
    return value


def call_model(system, user, tool, max_tokens=4000):
    """Force a structured answer through one function call. `tool` uses {name, description, input_schema}."""
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system + OUTPUT_LIMITS}, {"role": "user", "content": user}],
        "tools": [{"type": "function", "function": {
            "name": tool["name"], "description": tool["description"], "parameters": tool["input_schema"]}}],
        "tool_choice": {"type": "function", "function": {"name": tool["name"]}},
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }
    headers = {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    req = urllib.request.Request(MODELS_URL, method="POST", data=json.dumps(payload).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
            status, final_url, ctype = resp.status, resp.geturl(), resp.headers.get("Content-Type")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"GitHub Models error {e.code} for model {MODEL}: {e.read().decode()[:600]}") from None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise RuntimeError(
            f"GitHub Models returned a non-JSON reply (HTTP {status}, final url {final_url}, "
            f"content-type {ctype}, {len(raw)} bytes). First 500 chars: {raw[:500]!r}"
        ) from None

    choice = data["choices"][0]
    calls = choice["message"].get("tool_calls")
    if not calls:
        raise RuntimeError("Model returned no structured answer.")
    if choice.get("finish_reason") == "length":
        raise RuntimeError("Model output was cut off (too long). Try a smaller PR or lower AURA_MAX_DIFF_CHARS.")
    return fill(tool["input_schema"], json.loads(calls[0]["function"]["arguments"]))


call_claude = call_model  # backward-compatible name used by stories.py and review.py


def embed_data(data):
    """Machine-readable payload hidden in a comment. '--' is escaped so it can't close the comment."""
    return "<!-- aura-pm-data:" + json.dumps(data).replace("--", "\\u002d\\u002d") + " -->"
