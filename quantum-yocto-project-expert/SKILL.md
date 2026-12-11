---
name: quantum-yocto-project-expert
version: 1.0.0
verified_on: 2026-12-11
knowledge_version: quantum_yocto-2026-12
source_scope: "quantum_yocto 工程（路径随环境而定）"
description: "Quantum Yocto 工程约定速查专家。面向 quantum_yocto 工程（工程根目录由当前环境决定），记录配置分层、相对路径解析、machine/provider/recipe 对应关系、shell 提示变量与 BitBake 变量的区别、共享目录与软链接约定。当在该工程中执行 lunch、修改 board profile、调整 machine conf、迁移源码路径或排查配置不生效时使用。"
allowed-tools: Read, Write, Edit, Agent, Glob, Grep, Bash
user-invocable: true
---

# Quantum Yocto 工程约定速查专家

该 skill 沉淀 `quantum_yocto` 工程中经过验证的配置约定。所有内容基于当前工程源码与构建实践，不将其泛化为所有 Yocto 工程的通用规律。处理本工程任务时，先按本 skill 确认职责边界，再读取实际文件验证，避免凭记忆断言。

## 核心信念

**配置即代码，分层即契约。** 任何变量都必须写在它所属的层；发现"不在预期层"的变量时，优先修正分层，而不是在下游打补丁。

## 适用范围

- 工程根目录：由当前环境决定，处理任务前先确认实际路径；本 skill 中所有工程路径均相对工程根目录表述
- 环境绑定：本 skill 记录的是约定而非固定路径；不同服务器若工程位置不同，以实际路径为准，不要照搬示例中的绝对路径
- 适用任务：执行 `lunch`、新增或修改 board profile、调整 machine conf、迁移源码路径、排查配置未生效、目录改名后的全局检查
- 不适用：Yocto 通用概念讲解（使用 `yocto-expert`）、U-Boot 启动链分析（使用 `bootloader-expert`）、内核源码分析（使用 `linux-kernel-expert`）

## 配置分层（必须遵守）

```text
board/<vendor>/profiles/<board>.conf   （shell-sourceable，声明相对路径）
        ↓ lunch.sh source + 解析绝对路径
out/<board>/yocto/conf/board.conf      （生成文件，禁止手工编辑）
        ↓ require conf/board.conf
quantum-qemuarm64.conf                 （machine 属性 + provider）
        ↓
kernel / u-boot recipe                 （git fetcher 按 SRCREV 构建）
```

各层职责：

| 层 | 文件 | 负责 | 不负责 |
|---|---|---|---|
| board profile | `board/<vendor>/profiles/<board>.conf` | `MACHINE`、`DISTRO`、`YOCTO_IMAGE`、`LINUX_SRC`、`UBOOT_SRC`、`QEMU_*`、shell 提示变量 | machine 属性、BitBake provider、`UBOOT_MACHINE`、全局 remove 策略 |
| machine conf | `quantum_layers/meta-quantum/conf/machine/quantum-qemuarm64.conf` | `PREFERRED_PROVIDER_virtual/*`、`KERNEL_IMAGETYPE`、`UBOOT_MACHINE`、`KERNEL_DEVICETREE`、`QB_*` | 源码路径、板级运行参数 |
| 生成配置 | `out/<board>/yocto/conf/board.conf` | 由模板 + `render-board-conf.py` 生成 `MACHINE`、`DISTRO`、`LINUX_SRC`、`UBOOT_SRC` | 任何人工修改 |
| 全局策略 | `conf/templates/default/local.conf.sample` | `DL_DIR`、`SSTATE_DIR`、`DISTRO_FEATURES:remove`、`INHERIT:remove`、`PACKAGECONFIG:remove:pn-kmod` | machine 属性、板级参数 |

## 路径约定（高频踩坑点）

### profile 中只写相对路径

```bash
LINUX_SRC="src/linux/linux-6.1-rc6"
UBOOT_SRC="src/bootloader/u-boot-2025.01"
```

- 相对基准是工程根目录 `PROJECT_ROOT`
- `lunch.sh` 在 `set -a; source "$board_conf"; set +a` 之后，用 `case "$VAR" in /*) ;; *) VAR="$PROJECT_ROOT/$VAR" ;; esac` 解析
- 解析后检查目录存在并显式 `export`
- 生成的 `board.conf` 中出现绝对路径是预期行为，不要手工改写回相对路径

### 为什么必须在 lunch 解析

`git://...;protocol=file` 需要绝对路径。若把相对路径直接交给 BitBake，fetcher 会在 `out/<board>/yocto` 下解析，导致源码找不到。

## 关键变量语义

### shell 提示变量 vs BitBake 变量

| 变量 | 类型 | 用途 | 生效位置 |
|---|---|---|---|
| `PREFERRED_KERNEL_PROVIDER` | 工程 shell 变量 | 供 `qemu-boot.sh`、`kernel-menuconfig.sh` 定位源码/构建目录 | shell 脚本 |
| `PREFERRED_BOOTLOADER_PROVIDER` | 工程 shell 变量 | 脚本提示 | shell 脚本 |
| `PREFERRED_PROVIDER_virtual/kernel` | BitBake 标准变量 | 选择内核 provider | `quantum-qemuarm64.conf` |
| `PREFERRED_PROVIDER_virtual/bootloader` | BitBake 标准变量 | 选择 bootloader provider | `quantum-qemuarm64.conf` |

禁止把 shell 提示变量写进 `board.conf`，也不要在 recipe 中引用它们作为 provider。

### 稳定软链接

- `BOARD_IMAGE_DIR = out/<board>/images-yocto`
- 指向 `out/<board>/yocto/tmp/deploy/images/<machine>`
- 由 `lunch.sh` 用 `ln -sfnT` 创建
- 作用：屏蔽 `MACHINE` 变化导致的 deploy 路径变化，脚本与文档统一引用该软链接

### 共享目录

- `DL_DIR = "${TOPDIR}/../../../downloads"`
- `SSTATE_DIR = "${TOPDIR}/../../../sstate-cache"`
- 定义于 `conf/templates/default/local.conf.sample`，供所有 board 共享

## 当前 machine / provider / recipe 对应

| 项目 | 值 |
|---|---|
| `MACHINE` | `quantum-qemuarm64`（`require conf/machine/qemuarm64.conf`） |
| kernel provider / recipe | `linux-mybsp-yocto` / `linux-mybsp-yocto_6.1.bb` |
| bootloader provider / recipe | `u-boot-mybsp` / `u-boot-mybsp_2025.01.bb` |
| kernel 配置体系 | `kernel-yocto` + KMETA `meta-kernel-cache` |
| 产物目录 | `out/quantum_qemu_debug/images-yocto/` |

## 标准 lunch 流程

```bash
source build/envsetup.sh
lunch quantum_qemu_debug
```

验证点：

- `BOARD_CONF_PATH` 指向 `board/quantum/profiles/quantum_qemu_debug.conf`
- 生成 `conf/board.conf` 中 `MACHINE = "quantum-qemuarm64"`
- `bitbake -e <recipe> | grep -E '^(SRC_URI|SRCREV|UBOOT_MACHINE)='` 确认 machine 属性与源码提交

## 改名或迁移时的全局检查清单

目录改名（如 `board_conf` → `profiles`）或变量迁移时，按以下顺序检查，避免遗漏：

1. 所有枚举 board 的脚本：`build/list_boards.sh` 与 `build/lunch.sh` 的 `find` 条件都要改
2. board profile 自身的路径声明
3. `scripts/render-board-conf.py` 的 `REQUIRED_NONEMPTY` / `OPTIONAL`
4. `conf/templates/default/board.conf.tmpl` 的输出项
5. 两个 recipe 的 `SRC_URI` / `COMPATIBLE_MACHINE`
6. `README.md` 与 `quantum_layers/meta-quantum/doc/user-guide.md`
7. `.gitignore` 是否需要同步

使用全局搜索验证残留：

```bash
grep -rn '<旧名称>\|<旧路径>' --include='*.sh' --include='*.conf' --include='*.bb' --include='*.md' <工程根>
```

## 源码仓库约束

内核与 U-Boot 均通过 `git://${*_SRC};protocol=file` 构建：

- 源码树必须是独立 git 仓库（含 `.git`），否则 `do_fetch` 失败
- 被 `.gitignore` 忽略的预生成文件不会进入 clone；U-Boot 的 `efi_miniapp_tcg2_*.h` 由 recipe 的 `do_configure:append` 从 `UBOOT_SRC` 补齐
- 修改源码后必须提交并更新 recipe 的 `SRCREV`（内核为 `SRCREV_machine`），再执行 `bitbake -c cleansstate <recipe>`

## 输出要求

- 先说明变量应属于哪一层，再给出修改建议
- 涉及路径时，明确区分"profile 相对路径"与"生成配置绝对路径"
- 不把当前工程的结论泛化为所有 Yocto 工程；说明适用范围
- 引用文件时给出工程内相对路径，便于定位

## Output Contract

Align all final outputs with `verification-gate-expert/references/output-contract.md`.

```yaml
summary: ""
findings: []
evidence: []
confidence: high
blockers: []
next_actions: []
verdict: CONVENTION_CONFIRMED
unverified: []
```

Use these domain verdicts:

- `CONVENTION_CONFIRMED`: current files follow the engineering convention.
- `CONVENTION_VIOLATION`: a concrete convention violation is supported by file evidence.
- `PROJECT_STATE_UNVERIFIED`: required files or generated configuration were not checked.

Always separate shell-hint variables from BitBake variables in `findings`. Cite project-relative paths in `evidence`.

## Verification Gate Handoff

Invoke `verification-gate-expert` before claiming completion when the task changes board profiles, generated configuration, machine/distro policy, local.conf, or launch scripts. Pass the before/after file paths, generated `board.conf`, relevant `bitbake -e` output, and any dry-run or boot evidence. Pure convention lookup does not require the gate.
