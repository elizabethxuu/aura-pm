# Story Standards

Edit to match how your team writes and accepts work. Aura PM loads this when generating stories.

## Format
- "As a <persona>, I want <goal>, so that <benefit>." Personas are real Salesforce roles (Sales Rep, Service Agent, Admin, Partner User), not "user".
- Acceptance criteria: Given / When / Then, one observable behavior each, testable by someone who didn't write the code.
- Keep stories independently deliverable. Prefer a thin vertical slice over a layer ("build the object").

## Definition of ready
- Business outcome is stated and measurable where possible.
- No open question that changes the data model, security model, or automation design.
- Who can see and edit the data is specified (profiles / permission sets / sharing).
- Success and failure behavior is specified (validation messages, what happens on error).

## Salesforce prompts (ask when relevant)
- Which objects, fields, record types, and page layouts are touched? New or existing?
- What existing automation (flows, triggers, validation rules, assignment rules) fires on those objects?
- Who needs access? Any field-level security or sharing implications? Experience Cloud users?
- Data volume and bulk behavior: data loads, integrations, and batch jobs hitting the same logic.
- Integrations and external systems; what happens when they're down?
- Existing data: migration, backfill, or cleanup needed?
- Reporting and dashboards affected? Mobile or Lightning-only behavior?
- Test plan: sandbox data needs, UAT owner, rollback approach.
