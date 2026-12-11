---
name: qemu-boot-verification
version: 1.1.0
verified_on: 2026-12-11
knowledge_version: qemu-aarch64-direct-kernel
risk_profile: runs-qemu; writes-temp-logs; kills-process-groups
description: "QEMU 启动验证工作流专家。提供从 dry-run 命令检查、后台启动、日志采集、登录提示检查、内核错误模式扫描到进程组清理的标准化流程，并区分 -kernel 直接加载与 U-Boot BIOS 引导链。当需要在 Yocto 工程中验证镜像可启动、检查内核 panic/Oops、采集启动日志或排查 QEMU 启动失败时使用。"
allowed-tools: Read, Write, Edit, Agent, Glob, Grep, Bash
user-invocable: true
---

# QEMU 启动验证工作流专家

该 skill 沉淀 QEMU 启动验证的可执行流程，确保验证过程不阻塞交互、结果可复现、清理完整。流程基于真实工程实践，适用于使用 `qemu-system-aarch64` 与 Yocto 构建产物的场景。

## 核心信念

**验证即证据。** 启动成功的判定必须基于日志中的登录提示与错误模式扫描结果，而不是命令退出码或主观判断。

## 适用范围与前置条件

- 已完成 `source build/envsetup.sh && lunch <board>`
- 已构建内核与镜像（如 `bitbake core-image-minimal`）
- 已知 `QEMU_BIN`、`YOCTO_BUILD`、`BOARD_IMAGE_DIR`、`MACHINE`、`YOCTO_IMAGE`、`KERNEL_IMAGETYPE` 等变量由 lunch 导出
- 本工程入口：`qemu_boot` 是 `build/lunch.sh` 导出的 shell 函数，实际调用 `scripts/qemu-boot.sh`

## 两种启动链（必须区分）

| 方式 | 命令 | 加载路径 | 验证重点 |
|---|---|---|---|
| 直接加载内核 | `qemu_boot` | `-kernel Image` + `-dtb` + rootfs，QEMU 直接跳到内核 | 内核启动、rootfs 挂载、登录提示 |
| U-Boot 引导 | `runqemu BIOS=<u-boot.bin> ...` | U-Boot 作为固件，通过 fw_cfg 加载内核后 `booti` | U-Boot 阶段、bootflow、固件到内核的交接 |

报告时必须写明使用了哪种方式。仅验证 `qemu_boot` 不能声称"U-Boot 引导链已验证"；U-Boot 侧应通过独立编译与部署成功来验证。

## QEMU 长任务协议

Treat every QEMU boot as a long-running task.

- Start QEMU as a detached process group and record the group PID in a qpid file.
- Write complete serial output to a stable log path.
- Keep the dry-run command output as the intended-kernel/rootfs/DTB evidence.
- Poll the log for login, mount, and error patterns; do not infer boot state from process liveness alone.
- Cleanup must target the recorded process group with `kill -TERM -"$QPID"`, then `kill -KILL -"$QPID"` only if needed.
- Record final PID state and whether temporary qpid files were removed.

## 标准流程

### 步骤 1：dry-run 检查命令拼装

```bash
source build/envsetup.sh
lunch <board>
qemu_boot --dry-run
```

检查输出：

- `MACHINE`：`virt,gic-version=2`（或 profile 指定的值）
- `KERNEL_IMG`：指向带时间戳的内核镜像文件
- `ROOTFS`：指向解压后的 ext4 文件
- `DTB`：指向工程自定义 DTB（如 `quantum_qemu.dtb`）
- `APPEND`：包含 `console=ttyAMA0` 与 `root=/dev/vda rw`

dry-run 不启动虚拟机，仅打印命令，退出码为 0 表示环境齐备。

### 步骤 2：后台启动并采集日志

`qemu-boot.sh` 使用 `exec` 启动 QEMU 且 `-nographic`，直接运行会阻塞终端。使用 `setsid` 后台启动：

```bash
cd <工程根>
source build/envsetup.sh
lunch <board> >/dev/null 2>&1
rm -f /tmp/qemu-verify.log /tmp/qemu-verify.qpid
(setsid bash -c 'echo $$ > /tmp/qemu-verify.qpid; "$SCRIPTS_DIR/qemu-boot.sh"' \
  > /tmp/qemu-verify.log 2>&1 < /dev/null &)
sleep 3
echo "QEMU_PID=$(cat /tmp/qemu-verify.qpid)"
```

要点：

- `setsid` 创建新会话，`$!` 稳定的进程组 ID 便于清理
- stdin 重定向到 `/dev/null`，避免读取交互输入
- qpid 文件记录 PID，供后续检查与清理

### 步骤 3：等待登录提示

```bash
sleep 20
grep -n 'login:' /tmp/qemu-verify.log | tail -5
```

判定标准：

- 出现 `<hostname> login:`（如 `quantum-qemuarm64 login:`）视为启动成功
- 若超时未出现，检查日志尾部与内核早期输出

### 步骤 4：扫描内核错误模式

```bash
grep -nE 'Kernel panic|Oops|WARNING: CPU' /tmp/qemu-verify.log | head -20
tail -20 /tmp/qemu-verify.log
```

必须通过的条件：

- `Kernel panic`：0 次
- `Oops`：0 次
- `WARNING: CPU`：0 次

出现任何一项都视为验证失败，需记录原文并进入内核排错流程。

### 步骤 5：清理 QEMU 进程

```bash
QPID=$(cat /tmp/qemu-verify.qpid 2>/dev/null)
if [ -n "$QPID" ]; then
    kill -TERM -"$QPID" 2>/dev/null || true
    sleep 2
    kill -KILL -"$QPID" 2>/dev/null || true
fi
sleep 1
if [ -n "$QPID" ] && ps -p "$QPID" >/dev/null 2>&1; then
    echo "QEMU still running"
else
    echo "QEMU stopped"
fi
rm -f /tmp/qemu-verify.qpid
```

必须按进程组清理（`kill -TERM -$QPID`），仅 kill 单个 PID 可能残留 QEMU 子进程。

### 步骤 6：汇总证据

```bash
echo "login_count=$(grep -c 'login:' /tmp/qemu-verify.log)"
echo "error_count=$(grep -cE 'Kernel panic|Oops|WARNING: CPU' /tmp/qemu-verify.log || true)"
```

保留日志到报告完成，便于复查。

## 常见启动日志说明

| 日志内容 | 判断 |
|---|---|
| `hwclock: can't open '/dev/misc/rtc': No such file or directory` | QEMU virt 平台无 RTC 设备，属常见提示，不影响启动 |
| `EXT4-fs (vda): re-mounted. Quota mode: disabled.` | rootfs 正常挂载 |
| `INIT: Entering runlevel: 5` | init 正常推进 |
| `Poky (Yocto Project Reference Distro) ... <hostname> /dev/ttyAMA0` | 登录提示前的正常 banner |
| `Kernel panic` / `Oops` / `WARNING: CPU` | 验证失败，需排错 |

## 失败排查路径

- 无串口输出：检查 `-nographic`、`console=ttyAMA0`、DTB 是否匹配
- 停在 U-Boot 提示符：检查 bootflow 与 `CONFIG_BOOTSTD_FULL`
- 内核 panic 且报 root 挂载失败：检查 `root=/dev/vda` 与 virtio-blk 设备
- DTB 相关错误：确认脚本显式使用工程 DTB，而非 QEMU 自动生成的 DTB

## 最终报告格式

报告必须包含：

1. 使用的启动方式（`qemu_boot` 直接加载内核，或 `runqemu BIOS=...` U-Boot 引导）
2. dry-run 结果（内核、rootfs、DTB、append 路径）
3. 登录提示原文（含 hostname）
4. 错误模式扫描计数（必须为 0）
5. 进程清理结果（QEMU stopped）
6. 日志保留路径
7. 未验证的部分（如 U-Boot 引导链未通过 `qemu_boot` 验证，需明确说明）

## Output Contract

Align all final outputs with `verification-gate-expert/references/output-contract.md`.

```yaml
summary: ""
findings: []
evidence: []
confidence: high
blockers: []
next_actions: []
verdict: FAIL
unverified: []
boot_mode: direct-kernel
login_count: 0
mount_count: 0
error_count: 0
cleanup: not-performed
log_path: ""
```

Rules:

- Set `verdict: PASS` only when login, mount, and zero blocking kernel errors are all evidenced.
- Set `verdict: FAIL` for `Kernel panic`, `Oops`, `WARNING: CPU`, missing rootfs mount, or incomplete cleanup.
- Set `verdict: INSUFFICIENT_EVIDENCE` when logs or dry-run evidence are missing.
- Keep `boot_mode` as `direct-kernel` or `uboot-bios` to avoid confusing the two boot chains.

## Verification Gate Handoff

After boot verification and process cleanup, invoke `verification-gate-expert` for the final completion judgment. Pass the dry-run output, boot log path, decisive log excerpts, error counts, PID state, and any unresolved warnings. Do not claim boot success from process start alone.
