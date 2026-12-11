---
name: bitbake-failure-diagnosis
version: 1.1.0
verified_on: 2026-12-11
knowledge_version: yocto-6.1-diagnosis
risk_profile: read-only-diagnosis
description: "BitBake 构建失败诊断流程专家。面向 Yocto/OpenEmbedded 工程，提供 do_fetch、do_configure、do_compile、do_deploy 等任务失败时的系统化排查顺序、日志定位与过滤方法、变量展开检查、强制重跑与 sstate 语义。当 bitbake 构建报错、任务失败、fetcher 异常、源码缺失、编译错误或配置不生效时使用。"
allowed-tools: Read, Write, Edit, Agent, Glob, Grep, Bash
user-invocable: true
---

# BitBake 构建失败诊断流程专家

该 skill 沉淀 BitBake 任务失败时的可执行排查顺序。所有案例来自真实工程实践，排查时先取得日志证据，再给出根因判断，禁止在未读日志前断言原因。

## 核心信念

**日志优先，证据先行。** 任何失败结论必须能指向具体的日志行或变量展开值；"可能是..."不能作为最终报告。

## 诊断总流程

```text
1. 确认失败任务与 recipe
   ↓
2. 定位该任务的 log.do_<task>.<pid>
   ↓
3. 过滤噪声，提取真实错误行
   ↓
4. 对照失败类型分支处理
   ↓
5. 变量展开验证（bitbake -e）
   ↓
6. 单点强制重跑验证修复
   ↓
7. 全量重建确认
```

## 长任务日志协议

Treat every full BitBake build as a long-running task.

- Save complete stdout and stderr to a stable log path before analysis.
- Record the exact command and exit code.
- Extract `ERROR:`, `Tasks Summary`, and failed task log paths from the saved log.
- Do not rely only on the terminal tail; compiler output can hide the real error.
- When a build must run in the background, preserve the PID, log path, and cleanup command in the final evidence.

## 步骤 1：确认失败任务

从构建输出中提取：

- 失败的 recipe 名与版本（如 `u-boot-mybsp-1_2025.01-r0`）
- 失败的 task（如 `do_compile`）
- BitBake 打印的 logfile 路径

保留构建输出到文件以便回溯：

```bash
bitbake <target> > /tmp/bitbake-build.log 2>&1; echo "exit=$?"
grep -nE 'ERROR:|Tasks Summary' /tmp/bitbake-build.log | tail -20
```

## 步骤 2：定位任务日志

日志目录固定为：

```text
out/<board>/yocto/tmp/work/<machine>-<distro>-linux/<recipe>/<pv>/temp/log.do_<task>.<pid>
```

若不确定路径，用全局搜索：

```bash
find out -path '*/temp/log.do_<task>.*' -type f | sort
```

## 步骤 3：过滤噪声提取真实错误

BitBake 日志中编译器命令行极长，会淹没错误行。必须先过滤：

```bash
grep -nE 'error:|Error [0-9]|undefined reference|fatal error|No rule to make|No such file' \
  <logfile> | grep -vE 'gcc|ld|objcopy|cc1' | head -40
```

查看失败上下文：

```bash
tail -60 <logfile>
```

对于 fetch 失败，直接搜索 git/wget 命令与 fatal：

```bash
grep -nE 'fatal:|Fetcher failure|Fetch command|does not appear' <logfile>
```

## 步骤 4：按失败类型分支处理

### do_fetch 失败

典型错误与根因：

| 错误 | 根因 | 处理 |
|---|---|---|
| `does not appear to be a git repository` | `SRC_URI` 指向的目录不是独立 git 仓库（缺 `.git`） | 在源码目录执行 `git init && git add -A . && git commit`，并更新 recipe 的 `SRCREV` |
| `Could not resolve host` / 网络 404 | fetcher 回退到 MIRRORS 尝试网络 | 确认本地 `protocol=file` URI 正确；本地源失败后 BitBake 会尝试远端镜像 |
| `SRCREV` 不匹配 | 仓库 HEAD 与 recipe 固定提交不一致 | 更新 `SRCREV` 为新 HEAD 或切回包含该提交的分支 |

诊断要点：

- 日志中的 `Fetch command [...]` 给出实际执行的 git 命令，直接复制可复现
- `git://<path>;protocol=file` 要求绝对路径；相对路径会在 `TOPDIR` 下解析
- 强制重跑 fetch 会 taint hash，输出 `task do_fetch is tainted from a forced run`，属预期

### do_configure 失败

- 检查 `${B}/.config` 是否生成：`UBOOT_MACHINE` 是否来自 machine conf
- `do_configure:append()` 中的 `sed`/`cp` 假设路径必须存在，否则先 `install -d`
- 被 `.gitignore` 忽略的预生成文件不会进入 git clone，需在 configure 阶段从源树补齐

真实案例：U-Boot `efi_miniapp_tcg2_arm64.h` 缺失。该文件被 U-Boot `.gitignore` 忽略，未进入新 git 仓库，clone 到 `${S}` 后缺失，导致 `do_compile` 报 `fatal error: efi_miniapp_tcg2_arm64.h: No such file or directory`。修复方式是在 `do_configure:append()` 中：

```bitbake
install -d ${S}/lib/efi_selftest
cp ${UBOOT_SRC}/lib/efi_selftest/efi_miniapp_tcg2_*.h ${S}/lib/efi_selftest/
```

判断原则：若错误指向"源码树中明明存在、但构建目录中没有"的文件，优先怀疑 git 忽略规则导致 clone 缺失。

### do_compile 失败

按错误关键词分支：

| 关键词 | 常见根因 |
|---|---|
| `undefined reference to ENGINE_*` | OpenSSL 4.x 移除 ENGINE API；需在 recipe 禁用 `CONFIG_TOOLS_LIBCRYPTO` 与 `CONFIG_TOOLS_KWBIMAGE` |
| `fatal error: <header>: No such file or directory` | 头文件未生成/未被跟踪/未加入 `SRC_URI` |
| `No rule to make target` | Makefile 依赖文件缺失、out-of-tree 路径配置错误 |

### do_deploy / image 失败

- 检查 `UBOOT_MACHINE` / `KERNEL_DEVICETREE` 是否由 machine conf 正确提供
- 检查 deploy 软链接是否指向新 machine 目录（`BOARD_IMAGE_DIR`）

## 步骤 5：变量展开验证

```bash
bitbake -e <recipe> 2>/dev/null | grep -E '^(SRC_URI|SRCREV|S|B|UBOOT_MACHINE|KERNEL_DEVICETREE|EXTERNALSRC)='
```

检查要点：

- `SRC_URI` 是否使用了期望的协议与路径
- `SRCREV` 是否为预期提交
- `S`（源码）与 `B`（构建）是否分离且位于 tmp 内
- 迁移后旧变量（如 `EXTERNALSRC`）应消失；若仍存在，说明旧配置未清理

## 步骤 6：单点强制重跑

```bash
bitbake -c <task> -f <recipe>
```

用途：验证单个任务修复，避免每次全量构建。

注意事项：

- `-f` 会 taint task hash，BitBake 会提示强制运行，属正常
- 改了 `do_configure:append()` 后，必须 `-c configure -f` 重跑 configure，再执行常规构建；否则后续任务可能复用旧 stamp

## 步骤 7：全量重建确认

```bash
bitbake -c cleansstate <recipe>
bitbake <recipe>
bitbake <image-target>
```

`cleansstate` 清除共享状态但保留源码；`cleanall` 连同源码与下载一并清除。切换 `SRCREV` 或 machine 后应执行 `cleansstate`。

## 构建 warning 的处理原则

- 不是所有 warning 都需要修复，但必须逐条说明
- 区分"本次变更引入"与"既有良性警告"
- 既有案例：`linux-mybsp-yocto` 的 `oe-workdir` / `oe-logs` SRC_URI 条目在本地源码树不存在，属良性提示，不影响构建与启动

## 最终报告格式

报告必须包含：

1. 失败任务与 recipe
2. 日志路径与关键错误行（引用原文）
3. 根因判断（区分直接原因与配置层原因）
4. 修复动作与对应文件
5. 验证结果：单点重跑 + 全量构建 + 启动验证（如适用）
6. 未解决的问题或残留 warning，逐条说明

禁止把"推测"写成"结论"；未经日志验证的原因必须标注为待确认。

## Output Contract

Align all final outputs with `verification-gate-expert/references/output-contract.md`.

```yaml
summary: ""
findings: []
evidence: []
confidence: high
blockers: []
next_actions: []
verdict: DIAGNOSIS_UNCONFIRMED
unverified: []
```

Use `DIAGNOSIS_CONFIRMED` only when a concrete log line, task log path, or variable expansion supports the root cause. Use `DIAGNOSIS_UNCONFIRMED` when only a hypothesis exists.

Map to the final gate:

- `DIAGNOSIS_CONFIRMED` plus successful remediation evidence → `PASS`
- `DIAGNOSIS_CONFIRMED` without remediation evidence → `INSUFFICIENT_EVIDENCE`
- `DIAGNOSIS_UNCONFIRMED` → `INSUFFICIENT_EVIDENCE`
- unresolved blocking failure → `FAIL`

## Verification Gate Handoff

After diagnosis and any approved remediation, invoke `verification-gate-expert` for the final completion judgment. Pass the saved build log path, failed task log path, variable expansion output, remediation result, and remaining warnings. Do not claim task completion from diagnosis alone.
