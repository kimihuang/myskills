# Skill Trigger Matrix

Use this matrix to select skills. Rows are ordered roughly from high-specificity to general scenarios.

| Trigger keywords | Scenario | Primary skill | Follow-up | Do not prefer | Gate |
|---|---|---|---|---|---|
| `COMPATIBLE_MACHINE`, `do_fetch`, `do_compile`, `do_rootfs`, `ERROR: Nothing PROVIDES` | BitBake build failure | `bitbake-failure-diagnosis` | `verification-gate-expert` after remediation | `yocto-expert` as primary for log-specific failures | yes |
| `recipe`, `layer.conf`, `BBFILE_PRIORITY`, `IMAGE_INSTALL`, SDK | General Yocto concepts | `yocto-expert` | optional `verification-gate-expert` | `quantum-yocto-project-expert` unless project-specific | optional |
| `quantum_yocto`, `lunch`, `board.conf`, `profile`, `machine conf`, `local.conf.sample` | Project-specific convention | `quantum-yocto-project-expert` | `yocto-expert` if generic Yocto detail is also needed | generic `yocto-expert` alone | optional |
| `qemu_boot`, `login prompt`, `root=/dev/vda`, `virtio-blk`, `dry-run` | QEMU boot verification | `qemu-boot-verification` | `verification-gate-expert` | generic kernel skills unless kernel error is primary | yes |
| `Kernel panic`, `Oops`, `WARNING: CPU`, `hung task`, `sysrq` | Linux kernel failure | `linux-kernel-expert` or `buildroot-linux-stability-expert` | `verification-gate-expert` | `embedded-code-expert` | yes |
| `ANR`, `tombstone`, `watchdog`, `logcat`, `dropbox` | Android stability | `android-stability-expert` | `verification-gate-expert` | generic Linux kernel skill unless kernel source analysis is needed | yes |
| `read code`, `explain driver`, `device tree`, `ARM assembly` | Embedded code analysis | `embedded-code-expert` | none | `embedded-code-developer` unless implementation is requested | no |
| `write driver`, `implement HAL`, `RTOS task`, `Makefile`, `CMake` | Embedded implementation | `embedded-code-developer` | `verification-gate-expert` | `embedded-code-expert` alone | yes |
| `Zephyr`, `FreeRTOS`, `RT-Thread`, `call chain`, `RTOS architecture` | RTOS structure or source analysis | `rtos-expert` | optional `embedded-code-expert` | `embedded-code-developer` unless code writing is requested | optional |
| `U-Boot`, `ATF`, `BL1`, `BL2`, `UEFI`, `EDK2` | Bootloader / boot chain | `bootloader-expert` | `verification-gate-expert` if boot is executed | `linux-kernel-expert` for bootloader-only issues | optional |
| `ARM ARM`, `AArch64`, `register`, `Op0`, `CRn`, `CRm` | ARM architecture / registers | `arm-expert` | none | `hardware-bus-expert` unless the bus itself is the topic | no |
| `LPDDR5`, `JEDEC`, `PHY training`, `DFI`, `timing` | LPDDR protocol / PHY | `lpddr-expert` | none | `hardware-bus-expert` | no |
| `AMBA`, `AXI`, `CHI`, `NoC`, `CMN`, `CXL`, `NVLink` | Bus / interconnect | `hardware-bus-expert` | none | `arm-expert` unless CPU register details dominate | no |
| `NPU architecture`, `PE array`, `systolic`, `dataflow`, `Roofline` | NPU architecture | `npu-architecture-expert` | none | compiler/software skills | no |
| `operator fusion`, `tiling`, `MLIR`, `TVM`, `scheduling` | NPU compiler | `npu-compiler-expert` | none | `npu-architecture-expert` unless hardware architecture dominates | no |
| `runtime`, `driver`, `dma-buf`, `Linux NPU integration`, `ONNX Runtime` | NPU software stack | `npu-software-expert` | optional `verification-gate-expert` | `npu-compiler-expert` | optional |
| `precision`, `golden model`, `coverage`, `performance validation` | NPU verification | `npu-verification-expert` | `verification-gate-expert` | `npu-architecture-expert` | yes |
| `GPL`, `SBOM`, `SPDX`, `license compatibility`, `copyleft` | License / SBOM | `software-license-expert` | `verification-gate-expert` if release decision is needed | `tech-compliance-expert` unless export/data rules dominate | optional |
| `EAR`, `ECCN`, `ITAR`, `entity list`, `SEP`, `FRAND`, `data export` | Compliance / export / standards law | `tech-compliance-expert` | `verification-gate-expert` if a release decision is needed | `software-license-expert` | optional |
| `Gerrit`, `Jenkins`, `CI/CD`, `repo`, `build cluster`, `artifact repository` | SCM / build infrastructure | `scm-expert` | optional `verification-gate-expert` | `it-system-admin-expert` unless host health dominates | optional |
| `server health`, `disk`, `network`, `container`, `backup` | IT operations | `it-system-admin-expert` | optional `verification-gate-expert` | `scm-expert` | optional |
| `LAVA`, `LKFT`, `kernel test matrix`, `health check` | LKFT / LAVA | `linaro-lkft-expert` | `verification-gate-expert` | generic `yocto-expert` | yes |
| `task complete`, `verify result`, `evidence`, `PASS/FAIL`, `insufficient evidence`, `任务做完`, `判断是否`, `验证通过`, `验证结果` | Final completion gate | `verification-gate-expert` | none | domain skills unless evidence is still missing | yes |

## Notes

- If a kernel panic appears during QEMU boot, keep `qemu-boot-verification` as execution skill and add `linux-kernel-expert` only for root-cause analysis.
- If project-specific paths or conventions matter, always include `quantum-yocto-project-expert` before generic skills.
- If the user asks only for explanation, do not route to an execution skill unless verification is explicitly requested.
- If the user asks to implement or verify, append `verification-gate-expert` before declaring completion.
