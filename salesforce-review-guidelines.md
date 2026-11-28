# Salesforce Review Guidelines

Edit this file to encode your team's standards. Aura PM loads it on every review.

## Apex: bulkification and governor limits
- SOQL or DML inside a `for` loop (directly or via a called method) is HIGH or CRITICAL.
- Triggers must handle up to 200 records per invocation. Look for `Trigger.new[0]` or single-record assumptions.
- Check for unbounded queries (no `LIMIT`, no selective `WHERE`), unnecessary queries in loops, and repeated describe calls.
- Watch for CPU-heavy nested loops over collections; prefer Maps keyed by Id.
- Callouts inside loops or after uncommitted DML in the same transaction.
- Recursion: triggers or flows that update records causing themselves to re-fire without a guard.

## Apex: security
- `WITH SECURITY_ENFORCED`, `WITH USER_MODE`, or `Security.stripInaccessible` for user-facing queries and DML. Flag `without sharing` unless justified in a comment.
- Dynamic SOQL built from user input without `String.escapeSingleQuotes` or bind variables (SOQL injection).
- `@AuraEnabled` / `@RestResource` methods exposing data without CRUD/FLS checks.
- Hardcoded Ids, credentials, endpoints, or secrets.

## Apex: quality and tests
- One trigger per object, logic in handler classes.
- Tests must assert behavior (`Assert.areEqual`), not just execute lines for coverage.
- Tests should cover bulk (200+ records), negative paths, and permission contexts (`System.runAs`).
- `@isTest(SeeAllData=true)` is a finding unless justified.
- Catch blocks that swallow exceptions silently.

## Flow
- Record-triggered flows: check entry criteria, whether they can re-trigger themselves, and interaction with Apex triggers on the same object.
- DML, Get Records, or Subflow/Action elements inside loops.
- Missing fault paths on DML, callouts, and actions.
- Hardcoded Ids or record type names.
- Screen flows running in system context unintentionally.

## Metadata and deployment risk
- Permission set or profile changes that broaden access (View All, Modify All, Author Apex).
- Field type or API name changes on populated fields; deleted fields referenced elsewhere.
- Validation rules that could block integrations or data loads.
- Changes to sharing settings or OWD.

## LWC / Aura
- Imperative Apex calls without error handling, `innerHTML` use, and missing `@wire` error handling.

## Severity scale
- **critical**: security breach, data loss, or production outage likely.
- **high**: governor-limit failure or access-control gap under realistic load or usage.
- **medium**: correctness, maintainability, or test gaps with real regression risk.
- **low**: style or minor improvement.
- **info**: question or observation.
