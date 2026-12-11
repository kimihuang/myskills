# Router Golden Cases

Date: 2026-12-11

Each case was routed using `SKILL.md` rules and `references/trigger-matrix.md`.

## Case 1

- Request: `bitbake 构建失败，do_compile 报错`
- Expected primary: `bitbake-failure-diagnosis`
- Expected follow-up: `verification-gate-expert` after remediation
- Actual primary: `bitbake-failure-diagnosis`
- Actual follow-up: `verification-gate-expert`
- Rationale: log-specific build failure takes precedence over generic Yocto guidance.
- Result: PASS

## Case 2

- Request: `Yocto recipe 怎么写`
- Expected primary: `yocto-expert`
- Expected follow-up: none or optional gate
- Actual primary: `yocto-expert`
- Actual follow-up: none
- Rationale: generic Yocto authoring question, no project-specific path or failure log.
- Result: PASS

## Case 3

- Request: `quantum_yocto 的 profile 变量为什么没有生效`
- Expected primary: `quantum-yocto-project-expert`
- Expected follow-up: `yocto-expert` if needed
- Actual primary: `quantum-yocto-project-expert`
- Actual follow-up: `yocto-expert`
- Rationale: project-specific `lunch` / profile conventions dominate.
- Result: PASS

## Case 4

- Request: `qemu_boot 启动后没有 login`
- Expected primary: `qemu-boot-verification`
- Expected follow-up: `verification-gate-expert`
- Actual primary: `qemu-boot-verification`
- Actual follow-up: `verification-gate-expert`
- Rationale: boot verification workflow owns login prompt checks.
- Result: PASS

## Case 5

- Request: `内核日志有 Oops`
- Expected primary: `linux-kernel-expert` or `buildroot-linux-stability-expert`
- Expected follow-up: `verification-gate-expert`
- Actual primary: `buildroot-linux-stability-expert`
- Actual follow-up: `verification-gate-expert`
- Rationale: kernel stability failure pattern; Buildroot stability skill is appropriate for an embedded Linux log unless kernel source-level analysis is requested.
- Result: PASS

## Case 6

- Request: `NPU 算子融合和 tiling 怎么做`
- Expected primary: `npu-compiler-expert`
- Expected follow-up: none
- Actual primary: `npu-compiler-expert`
- Actual follow-up: none
- Rationale: fusion and tiling are compiler-level concerns.
- Result: PASS

## Case 7

- Request: `这个依赖的 GPL 许可证会不会传染`
- Expected primary: `software-license-expert`
- Expected follow-up: optional gate for release decision
- Actual primary: `software-license-expert`
- Actual follow-up: none for a pure license question
- Rationale: license compatibility and copyleft analysis belong to license skill.
- Result: PASS

## Case 8

- Request: `任务做完了，判断是否真的验证通过`
- Expected primary: `verification-gate-expert`
- Expected follow-up: none
- Actual primary: `verification-gate-expert`
- Actual follow-up: none
- Rationale: explicit evidence-based completion judgment.
- Result: PASS

## Summary

```text
8 cases, 8 PASS, 0 FAIL
```

No routing conflict was found in the golden case set.
