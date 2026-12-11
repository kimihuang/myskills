# Golden Cases

Phase 1.5 closed-loop validation for the three upgraded core skills.

- Date: 2026-12-11
- Scope: skill behavior contract and handoff only
- No real build or QEMU boot was performed in this phase
- Temporary inputs and outputs: `/tmp/skill-golden-cases/`

## Contract Fields Checked

All domain outputs were checked for these shared fields:

```text
summary
findings
evidence
confidence
blockers
next_actions
verdict
unverified
```

## Case Results

| Case | Skill | Input | Expected verdict | Actual verdict | Result |
|---|---|---|---|---|---|
| C1 | `bitbake-failure-diagnosis` | `bitbake-provider-missing.log` | `DIAGNOSIS_CONFIRMED` | `DIAGNOSIS_CONFIRMED` | PASS |
| C2 | `qemu-boot-verification` | `qemu-pass.log` + dry-run + cleanup | `PASS` | `PASS` | PASS |
| C3 | `qemu-boot-verification` | `qemu-fail.log` | `FAIL` | `FAIL` | PASS |
| C4 | `verification-gate-expert` | C2 output | `PASS` | `PASS` | PASS |
| C5 | `verification-gate-expert` | C3 output | `FAIL` | `FAIL` | PASS |
| C6 | `verification-gate-expert` | `gate-insufficient-input.md` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | PASS |

## Case Details

### C1: BitBake provider missing

- Input: `/tmp/skill-golden-cases/bitbake-provider-missing.log`
- Output: `/tmp/skill-golden-cases/bitbake-output.md`
- Expected findings:
  - provider `virtual/kernel` has no buildable candidate;
  - evidence points to `Nothing PROVIDES 'virtual/kernel'` and `COMPATIBLE_MACHINE` skip;
  - next action checks `PREFERRED_PROVIDER_virtual/kernel` and kernel recipe compatibility.
- Actual: matched expectations.
- Gate mapping check: `DIAGNOSIS_CONFIRMED` without remediation evidence maps to `INSUFFICIENT_EVIDENCE`, documented in the output.
- Result: PASS.

### C2: QEMU boot PASS

- Inputs:
  - `/tmp/skill-golden-cases/qemu-pass.log` copied from real log `/tmp/qemu-verify2.log`
  - `/tmp/skill-golden-cases/qemu-pass-dryrun.txt`
  - `/tmp/skill-golden-cases/qemu-pass-cleanup.txt`
- Output: `/tmp/skill-golden-cases/qemu-pass-output.md`
- Expected:
  - `login_count: 1`
  - `mount_count >= 1`
  - `error_count: 0`
  - `cleanup: stopped`
  - `verdict: PASS`
- Actual:
  - `login_count: 1`
  - `mount_count: 2`
  - `error_count: 0`
  - `cleanup: stopped`
  - `verdict: PASS`
- Result: PASS.

### C3: QEMU boot FAIL

- Input: `/tmp/skill-golden-cases/qemu-fail.log`
- Output: `/tmp/skill-golden-cases/qemu-fail-output.md`
- Expected:
  - detect `Kernel panic`;
  - detect `WARNING: CPU`;
  - `verdict: FAIL`.
- Actual:
  - detected `Kernel panic` and `WARNING: CPU`;
  - `error_count: 2`;
  - `verdict: FAIL`.
- Result: PASS.

### C4: Gate consolidation PASS

- Input: `/tmp/skill-golden-cases/qemu-pass-output.md`
- Output: `/tmp/skill-golden-cases/gate-pass-report.md`
- Expected: final verdict `PASS` with all acceptance criteria evidenced.
- Actual: `PASS`; 5 passed, 0 failed, 0 insufficient.
- Result: PASS.

### C5: Gate consolidation FAIL

- Input: `/tmp/skill-golden-cases/qemu-fail-output.md`
- Output: `/tmp/skill-golden-cases/gate-fail-report.md`
- Expected: final verdict `FAIL`; unresolved kernel panic listed as blocker.
- Actual: `FAIL`; 2 failed, 2 insufficient, blockers listed.
- Result: PASS.

### C6: Gate insufficient evidence

- Input: `/tmp/skill-golden-cases/gate-insufficient-input.md`
- Output: `/tmp/skill-golden-cases/gate-insufficient-report.md`
- Expected: final verdict `INSUFFICIENT_EVIDENCE`; no guessed PASS.
- Actual: `INSUFFICIENT_EVIDENCE`; 8 insufficient items listed.
- Result: PASS.

## Closed-Loop Verdict

```text
失败诊断 → QEMU 验证 → 验证门禁 → 统一报告 : PASS
```

The three upgraded skills produced contract-compatible output, and the verification gate correctly distinguished `PASS`, `FAIL`, and `INSUFFICIENT_EVIDENCE`.

## Issues Found

No contract-breaking defect was found in the three target skills.

Non-blocking observations:

- The QEMU FAIL case intentionally lacks dry-run and cleanup evidence; the gate correctly reported these as `INSUFFICIENT_EVIDENCE` while keeping the final verdict `FAIL`.
- The BitBake case stops at diagnosis because no remediation evidence was supplied; the documented mapping correctly produces `INSUFFICIENT_EVIDENCE` at the gate.

## Follow-up Candidates

1. Add a scripted checker that parses YAML summary blocks from domain outputs and asserts required fields.
2. Add a golden case for a diagnosis-confirmed plus successful remediation chain.
3. Extend the same golden-case pattern to `yocto-expert` and `quantum-yocto-project-expert`.
