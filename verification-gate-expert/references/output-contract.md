# Shared Output Contract

Use this contract for outputs that need to be consumed by another skill or by a final verification gate. Keep field names identical across skills.

## Required Fields

```yaml
summary: ""
findings: []
evidence: []
confidence: high
blockers: []
next_actions: []
verdict: INSUFFICIENT_EVIDENCE
unverified: []
```

## Field Semantics

- `summary`: one or two sentences stating the conclusion in task terms. Do not hide failures here.
- `findings`: factual observations. Each finding should be short and traceable to evidence.
- `evidence`: paths, commands, log lines, artifact names, manifests, or process states that support the findings. Prefer `path + line/excerpt` form.
- `confidence`: `high`, `medium`, or `low`. Lower confidence requires an entry in `unverified`.
- `blockers`: issues that prevent a successful completion verdict. An empty list does not guarantee `PASS`; acceptance criteria still need evidence.
- `next_actions`: concrete commands, files to change, or checks to run. Avoid vague advice.
- `verdict`: see Verdict Values below.
- `unverified`: criteria that were not checked or could not be checked. Never silently drop a required criterion.

## Verdict Values

Use the unified verdict at the final gate:

- `PASS`: every acceptance criterion has sufficient evidence and no blocking failure pattern exists.
- `FAIL`: at least one acceptance criterion failed or a blocking failure pattern was found.
- `INSUFFICIENT_EVIDENCE`: one or more acceptance criteria cannot be confirmed from available evidence.

Domain skills may add their own intermediate verdicts:

- `DIAGNOSIS_CONFIRMED`: root cause is supported by logs or variable expansion.
- `DIAGNOSIS_UNCONFIRMED`: hypothesis exists but evidence is insufficient.
- `NOT_APPLICABLE`: the check does not apply to the task.

When handing off to `verification-gate-expert`, map intermediate verdicts to one of the unified three:

- `DIAGNOSIS_CONFIRMED` plus successful remediation evidence → `PASS`
- `DIAGNOSIS_CONFIRMED` without remediation evidence → `INSUFFICIENT_EVIDENCE`
- `DIAGNOSIS_UNCONFIRMED` → `INSUFFICIENT_EVIDENCE`
- blocking unresolved failure → `FAIL`

## Evidence Rules

- Reference evidence by file path, command, line number, or artifact path when possible.
- Do not paste large logs. Include only decisive excerpts.
- A zero exit code alone is not sufficient evidence.
- A warning is not a failure unless it blocks acceptance criteria.
- Mark non-fatal warnings as benign only with a reason.
- Missing evidence must be reported in `unverified`; do not infer it from expected behavior.

## Handoff Rules

When a domain skill finishes:

1. Fill the shared fields.
2. Include all evidence paths and decisive excerpts.
3. List unresolved blockers and unverified items.
4. Map the domain verdict to a unified verdict.
5. Invoke `verification-gate-expert` for the final completion judgment.
