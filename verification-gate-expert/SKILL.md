---
name: verification-gate-expert
version: 0.2.0
verified_on: 2026-12-11
knowledge_version: generic-engineering-v1
risk_profile: read-only-reporting
description: Evidence-based validation gate for engineering tasks. This skill should be used when a build, test, boot, deployment, QEMU run, kernel log analysis, or similar task needs evidence completeness checks, failure pattern scanning, scope verification, and a final PASS/FAIL/INSUFFICIENT_EVIDENCE conclusion before claiming completion.
---

# Verification Gate Expert

## Purpose

Apply a final evidence gate before declaring an engineering task complete. Convert scattered command output, logs, artifacts, and file changes into a structured verification verdict. Prevent unsupported success claims caused by relying on exit codes, assumptions, or partial checks.

## When to Use

Use this skill when any of the following conditions applies:

- A build, test, boot, deployment, flash, QEMU run, or kernel log analysis has just finished.
- A task reports success but evidence has not been summarized.
- A completion claim must be checked against acceptance criteria.
- Failure patterns need to be scanned before finalizing a report.
- Changed files, generated artifacts, temporary files, or protected files need confirmation.
- Multiple domain skills have contributed results and a final consolidated verdict is required.

Do not use this skill as a replacement for domain skills. Apply it after the relevant domain work has been performed.

## Core Principles

- Treat evidence as the only basis for a verdict.
- Do not treat a zero exit code as proof of success by itself.
- Do not infer missing evidence from expected behavior.
- Separate verified results, unverified items, and failures explicitly.
- Prefer `INSUFFICIENT_EVIDENCE` over optimistic assumptions.
- Report unresolved blockers instead of hiding them.
- Keep output concise, auditable, and reproducible.

## Verification Workflow

1. Restate the original task objective and acceptance criteria.
2. Identify the verification scope:
   - commands executed;
   - files changed;
   - artifacts produced;
   - logs collected;
   - processes started or stopped.
3. Collect evidence:
   - command exit codes;
   - relevant stdout and stderr;
   - log file paths and key lines;
   - generated artifacts and manifests;
   - file existence and timestamps;
   - process state and cleanup results.
4. Map each acceptance criterion to at least one evidence item.
5. Scan for failure patterns.
6. Check scope and cleanup.
7. Classify every criterion as `PASS`, `FAIL`, or `INSUFFICIENT_EVIDENCE`.
8. Produce the final report using `assets/verification-report.md`.
9. State unverified areas explicitly.

## Evidence Requirements

Collect evidence in the following categories when applicable:

- **Command evidence**: exact command, exit code, and meaningful output lines.
- **Build evidence**: task summary, target name, warnings, errors, and artifact paths.
- **Test evidence**: pass/fail counts, failed case names, and test log paths.
- **Boot evidence**: login prompt, mount messages, kernel command line, DTB path, and serial log path.
- **Artifact evidence**: file names, sizes, timestamps, manifests, and checksums when available.
- **Change evidence**: modified files, added files, deleted files, and protected file status.
- **Cleanup evidence**: stopped processes, removed temporary files, and released locks.

Reference evidence by path and line when possible. Avoid pasting large logs; include only decisive excerpts.

## Failure Pattern Scanning

Scan all collected logs and command output for applicable failure patterns:

- non-zero exit codes;
- `ERROR`, `FATAL`, `exception`, `traceback`;
- `Kernel panic`, `Oops`, `WARNING: CPU`;
- test failures or skipped critical tests;
- missing required artifacts;
- provider, dependency, permission, or checksum errors;
- repeated retry loops such as failing getty or watchdog restarts;
- processes still running after cleanup;
- temporary files or generated artifacts left in unintended locations;
- protected files modified without approval.

Record each finding with evidence. Do not silence known non-fatal warnings; classify them as benign only with a reason.

## Scope and Cleanup Checks

Verify the following when applicable:

- All expected files were modified or added.
- No unrelated files were modified.
- Protected files remain unchanged.
- Temporary verification files were removed.
- Background processes were stopped.
- Generated configuration was produced from the expected source.
- Final artifacts match the requested target or board.
- Documentation reflects actual behavior when behavior changed.

## Output Contract

Use the shared field names and semantics in `references/output-contract.md`.

Produce exactly three possible final verdicts:

- `PASS`: every acceptance criterion has sufficient evidence and no blocking failure pattern exists.
- `FAIL`: at least one acceptance criterion failed or a blocking failure pattern was found.
- `INSUFFICIENT_EVIDENCE`: one or more acceptance criteria cannot be confirmed from available evidence.

Rules:

- Never convert `INSUFFICIENT_EVIDENCE` to `PASS` without new evidence.
- List failed criteria before the final verdict.
- List unverified items even when the verdict is `PASS`.
- State the verification method and evidence paths.
- Keep the conclusion separate from interpretation.

## Relationship with Domain Skills

Use domain skills for specialized execution and diagnosis:

- build failures: use the appropriate build or compiler diagnosis skill;
- QEMU boot: use the QEMU boot verification skill;
- kernel logs: use the kernel or stability analysis skill;
- project conventions: use the project-specific convention skill.

After domain skills complete, apply this skill to consolidate evidence and issue the final verdict. If evidence is missing, request or perform the missing verification before concluding.

## Report Template Usage

Load `references/output-contract.md` before producing any verdict and keep field names identical across skills. Load `assets/verification-report.md` and fill every section. Keep empty sections only when explicitly marked as not applicable. Include the machine-readable summary block and the final verdict at the end of the report.

## Verification Gate Handoff

This skill IS the final gate. It does not hand off upward; it consumes domain-skill evidence and issues the unified PASS / FAIL / INSUFFICIENT_EVIDENCE verdict.
