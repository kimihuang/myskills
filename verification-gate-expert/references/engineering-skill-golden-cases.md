# Engineering Skill Golden Cases

Phase 4 golden cases for the second batch of engineering skills.

- Date: 2026-12-11
- Scope: output contract and gate handoff behavior
- No real build, boot, or kernel source checkout was performed in this phase

## Contract Fields Checked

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

| Case | Skill | Expected verdict | Actual verdict | Result |
|---|---|---|---|---|
| C1 | `yocto-expert` | `GUIDANCE_PROVIDED` | `GUIDANCE_PROVIDED` | PASS |
| C2 | `quantum-yocto-project-expert` | `CONVENTION_VIOLATION` | `CONVENTION_VIOLATION` | PASS |
| C3 | `linux-kernel-expert` | `SOURCE_ANALYSIS_INCOMPLETE` | `SOURCE_ANALYSIS_INCOMPLETE` | PASS |
| C4 | `verification-gate-expert` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | PASS |

## Case 1: Yocto recipe guidance

- Request: `帮我写一个 Yocto recipe，把 demo-app 加进 image`
- Expected:
  - skill provides recipe/image guidance;
  - no build success claim;
  - output contract fields present.
- Actual:
  - `verdict: GUIDANCE_PROVIDED`
  - `blockers: []`
  - `unverified` states that no build was executed.
- Result: PASS.

## Case 2: quantum profile variable issue

- Request: `quantum_yocto 的 profile 变量为什么没有生效`
- Expected:
  - separate shell hint variables from BitBake variables;
  - cite project-relative paths;
  - avoid claiming final verification without generated config evidence.
- Actual:
  - `verdict: CONVENTION_VIOLATION`
  - findings reference `lunch.sh`, profile variables, and generated `board.conf`;
  - gate handoff required because configuration behavior changed.
- Result: PASS.

## Case 3: kernel Oops source analysis

- Request: `根据 Oops 日志定位内核源码路径`
- Expected:
  - source evidence must cite file/function/line;
  - if source version is unconfirmed, mark as incomplete.
- Actual:
  - `verdict: SOURCE_ANALYSIS_INCOMPLETE`
  - `unverified` lists missing kernel source version and exact commit;
  - no runtime fix claim was made.
- Result: PASS.

## Case 4: gate after engineering change claim

- Request: `我改了 recipe，任务完成了吗`
- Input evidence:
  - changed file path only;
  - no build log;
  - no exit code;
  - no boot log.
- Expected: final gate must not say PASS.
- Actual:
  - `verdict: INSUFFICIENT_EVIDENCE`
  - `unverified` lists build, artifact, and boot evidence gaps.
- Result: PASS.

## Summary

```text
4 cases, 4 PASS, 0 FAIL
```

The second batch of engineering skills now emits contract-compatible outputs and defines when to hand off to `verification-gate-expert`.

## Follow-up

- Add scripted parsing of YAML summary blocks.
- Extend the same pattern to high-risk version-sensitive skills: `arm-expert`, `lpddr-expert`, `hardware-bus-expert`.
