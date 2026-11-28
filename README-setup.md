# Aura PM: setup

Flow: **issue -> stories + acceptance criteria -> PR that closes the issue -> traceability + Salesforce review.**

1. Copy these files into your Salesforce repo (keep paths).
2. Add repo secret `ANTHROPIC_API_KEY` (Settings > Secrets and variables > Actions).
3. Create a label named `needs-stories`.
4. Edit `.aura-pm/story-standards.md` and `.aura-pm/salesforce-review-guidelines.md` to match your team.

Using it
- Write a requirement as a GitHub issue, then add the `needs-stories` label. Aura PM comments with
  stories, numbered criteria (S1-AC1...), edge cases, Salesforce considerations, and questions,
  and says whether the work is ready for development.
- Open a PR with `Closes #<issue>` in the description. Aura PM checks every criterion against the
  diff, flags changes nobody asked for, and adds technical findings. It updates the same comment on each push.
- To change criteria, edit the issue description and re-apply the label (the label must be removed and added again).

Limits and safety
- It only sees the diff. "Evidenced" means the diff appears to implement a criterion, not that it works.
- Quoted evidence is checked against the diff; unmatched claims are downgraded or labeled as assumptions.
- Fork PRs are skipped (no secrets, by design). Issue and PR text is treated as untrusted input.
- Each run sends issue and diff content to the Anthropic API. Use only where that is authorized.
- Override the model with `AURA_MODEL`.
