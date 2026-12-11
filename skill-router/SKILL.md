---
name: skill-router
version: 0.2.0
verified_on: 2026-12-11
knowledge_version: user-skill-catalog-2026-12
risk_profile: read-only-routing
description: Skill selection and conflict arbitration helper. This skill should be used when a task could match multiple skills, when the correct skill boundary is unclear, or when domain skills need to be composed with verification-gate-expert for a final completion judgment.
---

# Skill Router

## Purpose

Select the most appropriate skill for a task and define the minimum skill chain needed to complete it. Resolve overlapping triggers without loading unnecessary skills.

## When to Use

Use this skill when:

- A request could match several skills.
- The user asks which skill should be used.
- Domain-specific and generic skills both seem applicable.
- A task needs a domain skill followed by a final verification gate.
- Skill boundaries are unclear or conflicting.

Do not use this skill for ordinary conversation that does not need skill selection.

## Selection Principles

1. Prefer the most specific skill over the most general one.
2. Prefer project-specific convention skills over generic domain skills when project paths, profiles, or local conventions matter.
3. Use generic domain skills for concepts, standards, and portable workflows.
4. Use execution skills only when the user actually wants execution or verification.
5. Use `verification-gate-expert` after execution skills when completion needs evidence-based judgment.
6. Do not treat a diagnosis skill as a completion skill.
7. Do not load more skills than the task needs.
8. When uncertain, present the top candidates and explain the boundary instead of forcing a single answer.

## Conflict Arbitration

Apply these rules in order:

1. **Specificity**: narrow project/convention skill beats broad domain skill.
2. **Intent**: analysis request beats write/execute skill; implementation request beats pure analysis skill.
3. **Lifecycle**: diagnosis before remediation; verification after execution.
4. **Evidence**: any completion claim routes through `verification-gate-expert`.
5. **Safety**: destructive or long-running skills require explicit user intent.

## Routing Workflow

1. Extract the task intent, object, environment, and desired outcome.
2. Search `references/trigger-matrix.md` for matching rows.
3. Select one primary skill.
4. Select zero or more follow-up skills.
5. Determine whether `verification-gate-expert` is required.
6. State why competing skills were not selected.
7. Return the routing result using the Output Contract.

## Output Contract

```yaml
task_type: ""
primary_skill: ""
secondary_skills: []
rationale: ""
alternatives: []
requires_gate: false
confidence: high
unverified: []
```

Field semantics:

- `task_type`: short label such as `build-failure`, `boot-verification`, `kernel-panic`.
- `primary_skill`: the first skill to load.
- `secondary_skills`: skills to load after the primary skill.
- `rationale`: concise reason for the selection.
- `alternatives`: plausible skills not selected and why.
- `requires_gate`: whether `verification-gate-expert` should run before claiming completion.
- `confidence`: `high`, `medium`, or `low`.
- `unverified`: missing information that could change the routing decision.

## Relationship with Domain Skills

This skill does not replace domain skills. It only chooses and sequences them.

- Domain skill: performs analysis, diagnosis, implementation, or verification.
- `verification-gate-expert`: converts evidence into a final completion verdict.
- `skill-router`: decides which of them should be used.

## Golden Cases

Use `references/router-golden-cases.md` as the regression baseline. When the skill catalog changes, add or update golden cases before changing routing rules.

## Verification Gate Handoff

Pure routing does not require the gate. After routing, the selected domain skill's `Verification Gate Handoff` applies to execution and completion claims.
