"""Shared helpers: GitHub API, Claude structured calls, comment upsert."""
import json
import os
import re
import urllib.request

import anthropic

GITHUB_API = "https://api.github.com"
MODEL = os.environ.get("AURA_MODEL", "claude-sonnet-5-5")
STORIES_MARKER = "<!-- aura-pm-stories -->"
DATA_RE = re.compile(r"<!-- aura-pm-data:(.*?) -->", re.S)


def gh(method, path, body=None):
    req = urllib.request.Request(
        f"{GITHUB_API}{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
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


def call_claude(system, user, tool, max_tokens=8000):
    """Force a structured answer through a single tool call."""
    response = anthropic.Anthropic().messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        tools=[tool],
        tool_choice={"type": "tool", "name": tool["name"]},
        messages=[{"role": "user", "content": user}],
    )
    return next(b.input for b in response.content if b.type == "tool_use")


def embed_data(data):
    """Machine-readable payload hidden in a comment. '--' is escaped so it can't close the comment."""
    return "<!-- aura-pm-data:" + json.dumps(data).replace("--", "\\u002d\\u002d") + " -->"
