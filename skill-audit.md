# Skill 清单与现状审计

- 审计日期：2026-12-11
- 审计范围：`/home/lion/.codebuddy/skills/*/`
- 审计性质：只读审计
- 唯一写入文件：本文件 `skill-audit.md`
- 声明：本阶段未修改任何现有 skill，未创建新 skill，未运行 `package_skill.py`，未读取 `plan.md` / `plan.json`。

---

## 1. 数据来源与限制

数据来源：

1. 文件系统扫描：用户级 skills 目录下所有直接子目录；
2. 每个 skill 的 `SKILL.md` 元数据与正文关键词；
3. 当前上下文中可见的 skill 列表；
4. `skill-creator` 规范：必需 `SKILL.md`、YAML frontmatter、`name` / `description`、可选 `scripts/` / `references/` / `assets/` 资源组织。

限制：

- `SKILL.md` 文件大小由文件索引估算，用于判断体量，不作为精确指标。
- `SKILL.md` 行数来自目录级计数与 EOF 定位交叉验证。
- TODO 统计区分两类：
  - 严格残留：明确 `TODO:` / `TBD`；
  - 宽口径命中：`xxx` / `XXX` / `placeholder` / `FEAT_XXX` 等，多数是示例或占位说明，不一律视为错误。
- 本审计不读取 `plan.md` / `plan.json`。
- 对“上下文可见但用户目录下不存在”的 skill，本报告中不纳入用户级结构统计；本轮扫描未发现这类阻断项。

---

## 2. 总览统计

| 指标 | 数量 | 说明 |
|---|---:|---|
| 用户级 skill 目录 | 38 | `/home/lion/.codebuddy/skills/*/` |
| 含 `SKILL.md` | 37 | 基础结构合格 |
| 缺少 `SKILL.md` | 1 | `stability-analysis-expert` 为空目录 |
| 严格 TODO/TBD 残留 | 2 | `rtos-expert`、`embedded-code-expert`，后者为说明性 `@todo` |
| 宽口径占位符命中 | 11 | 多数为示例值 |
| 定义明确输出契约 | 1 | 仅 `verification-gate-expert` |
| 含 frontmatter `version:` | 35 | `translator`、`verification-gate-expert` 无 |
| 含 `verified_on` / `knowledge_version` | 0 | 版本新鲜度字段缺失 |
| 含显式资源目录 | 1 | 仅 `verification-gate-expert` 有 `assets/` |
| 非 hyphen-case 命名 | 1 | `arm_expert` 使用下划线 |

总体判断：

- 覆盖面广，但多数 skill 是“单文件大段知识”。
- 结构合规性较好，但工程化能力不足：输出契约、版本绑定、风险标签和触发路由普遍缺失。
- 大量 skill 超过 500 行，部分超过 1000 行，适合拆分为 `SKILL.md` + `references/`。
- `verification-gate-expert` 是当前唯一具备明确输出契约和 bundled template 的样板。

---

## 3. 全量 Skill 清单

说明：`资源` 列为 `scripts/references/assets` 文件数。

| Skill 目录 | SKILL.md | 行数 | 大小 | 资源 | TODO/占位 | 输出契约 | version | 风险/动作 |
|---|---|---:|---:|---|---|---|---|---|
| ai-workload-expert | 有 | 306 | 13.91 KB | — | — | — | 1.0.0 | — |
| android-stability-expert | 有 | 913 | 33.25 KB | — | XXX | — | 1.0.0 | 有 |
| arm_expert | 有 | 1295 | 56.92 KB | — | FEAT_XXX | — | 2.1.0 | 有 |
| bitbake-failure-diagnosis | 有 | 186 | 6.55 KB | — | — | — | 1.0.0 | 有 |
| bootloader-expert | 有 | 1049 | 38.91 KB | — | — | — | 1.0.0 | 有 |
| buildroot-linux-stability-expert | 有 | 1362 | 43.82 KB | — | xxx | — | 1.0.0 | 有 |
| cuda-expert | 有 | 744 | 25.12 KB | — | — | — | 1.1.0 | — |
| embedded-code-developer | 有 | 2098 | 60 KB | — | — | — | 1.0.0 | 有 |
| embedded-code-expert | 有 | 420 | 18.67 KB | — | @todo | — | 1.0.0 | 有 |
| focus-training-expert | 有 | 1078 | 37.8 KB | — | — | — | 1.1.0 | — |
| gdb-expert | 有 | 1410 | 38.4 KB | — | — | — | 1.0.0 | 有 |
| hardware-bus-expert | 有 | 393 | 18.46 KB | — | — | — | 1.0.0 | — |
| host-training-expert | 有 | 475 | 14.05 KB | — | — | — | 1.0.0 | — |
| it-system-admin-expert | 有 | 505 | 13.93 KB | — | — | — | 1.0.0 | 有 |
| linaro-lkft-expert | 有 | 601 | 20.28 KB | — | pass/fail 术语 | 弱 | 1.0.0 | 有 |
| linux-kernel-expert | 有 | 1008 | 43.45 KB | — | CONFIG_XXX | — | 1.0.0 | 有 |
| lpddr-expert | 有 | 1330 | 53.51 KB | — | Table XXX | 弱 | 1.1.0 | — |
| npu-architecture-expert | 有 | 314 | 56.92 KB | — | — | — | 1.0.0 | — |
| npu-compiler-expert | 有 | 304 | 12.58 KB | — | — | 弱 | 1.0.0 | — |
| npu-software-expert | 有 | 325 | 13.74 KB | — | — | — | 1.0.0 | — |
| npu-verification-expert | 有 | 360 | 17.16 KB | — | — | — | 1.0.0 | — |
| performance-profiling-expert | 有 | 704 | 24.04 KB | — | out/xxx | — | 1.0.0 | 有 |
| qemu-boot-verification | 有 | 157 | 5.65 KB | — | — | — | 1.0.0 | 有 |
| quantum-yocto-project-expert | 有 | 142 | 6.86 KB | — | — | — | 1.0.0 | 有 |
| rtos-expert | 有 | 1664 | 69.8 KB | — | 严格 TODO | — | 1.0.0 | — |
| scm-expert | 有 | 793 | 22.99 KB | — | xxxx | — | 1.0.0 | 有 |
| shanghai-grade3-chinese-expert | 有 | 343 | 10.55 KB | — | — | — | 1.0.0 | — |
| shanghai-grade3-english-expert | 有 | 387 | 11.99 KB | — | — | — | 1.0.0 | — |
| shanghai-primary-math-expert | 有 | 665 | 26.06 KB | — | — | — | 1.0.0 | — |
| software-license-expert | 有 | 301 | 14.72 KB | — | — | — | 1.0.0 | 有 |
| stability-analysis-expert | 无 | — | — | — | — | — | — | — |
| tech-compliance-expert | 有 | 273 | 12.01 KB | — | — | — | 1.0.0 | — |
| trace32-expert | 有 | 1234 | 34.38 KB | — | pass/fail 代码 | 弱 | 1.0.0 | 有 |
| translator | 有 | 153 | 7.42 KB | — | — | — | 无 | 有 |
| verification-gate-expert | 有 | 131 | 5.82 KB | 0/0/1 | — | 完整 | 无 | 有 |
| vim-expert | 有 | 1460 | 44.51 KB | — | — | — | 1.0.0 | 有 |
| web-development-expert | 有 | 1970 | 55.56 KB | — | placeholder 属性 | — | 1.0.0 | 有 |
| yocto-expert | 有 | 534 | 14.36 KB | — | md5=xxx | — | 1.0.0 | 有 |

---

## 4. 首批重点 Skill 详细审计

### 4.1 verification-gate-expert

状态：结构最好，适合作为后续 skill 的样板。

优点：

- 明确 `Purpose` / `When to Use` / `Workflow` / `Evidence Requirements` / `Output Contract`。
- 唯一定义 `PASS` / `FAIL` / `INSUFFICIENT_EVIDENCE` 的 skill。
- 唯一使用 `assets/` 资源目录。
- 明确区分已验证、未验证、失败。

问题：

- 无 `version:` / `verified_on` / `knowledge_version`。
- 无 `allowed-tools` / `user-invocable`。
- 尚未被其他 skill 显式引用为最终门禁。
- 报告模板还没有机器可读摘要字段。

建议：

- 作为 Phase 1 输出契约样板；
- 增加版本与风险标签；
- 在 Yocto/QEMU 类 skill 末尾增加调用约定。

### 4.2 qemu-boot-verification

状态：流程完整，证据意识强，但仍是单文件大段知识。

优点：

- dry-run、后台启动、日志采集、错误扫描、清理流程完整。
- 明确区分直接加载内核与 U-Boot 引导链。
- 强调登录提示和错误模式，而非只看退出码。

问题：

- 无明确输出契约。
- 硬编码 `/tmp/qemu-verify.log`、`/tmp/qemu-verify.qpid`、`quantum_qemu.dtb` 等工程细节。
- 无版本新鲜度字段，只写 `version: 1.0.0`。
- 无风险标签，例如“会启动 QEMU”“会清理进程”。
- 与 `verification-gate-expert`、`quantum-yocto-project-expert` 有交叉边界。

建议：

- 保留现有流程；
- 把通用部分与工程特定部分拆分；
- 增加输出契约和最终 verdict；
- 增加风险标签与清理检查。

### 4.3 bitbake-failure-diagnosis

状态：诊断流程扎实，适合优先接入统一输出契约。

优点：

- 明确“日志优先，证据先行”。
- 有完整诊断顺序：失败任务 → 日志 → 过滤 → 分支 → 变量展开 → 重跑。
- 体量较小，改造成本低。

问题：

- 无输出契约。
- 无 `verified_on` / Yocto 版本绑定。
- 无风险标签，未说明哪些修复建议需要用户确认。
- 与 `yocto-expert` 在“构建问题排查”上重叠。

建议：

- 作为 Phase 1 输出契约的首批试点；
- 增加“诊断结论 + 证据 + 修复动作 + 风险级别”；
- 增加 Yocto/OE 版本绑定。

### 4.4 yocto-expert

状态：覆盖全面，但体量偏大、风格不完全符合 skill-creator 规范。

优点：

- Yocto 知识体系完整：BitBake、layer、recipe、image、SDK、调试。
- 描述质量较好，触发条件明确。

问题：

- 534 行，内容可拆分为 `references/`。
- 正文使用“你是一位资深...”第二人称风格，不符合 skill-creator 推荐的 imperative/infinitive form。
- 无输出契约。
- 无 Yocto 版本新鲜度绑定。
- 与 `bitbake-failure-diagnosis`、`quantum-yocto-project-expert` 边界需进一步明确。

建议：

- 保留核心工作流在 SKILL.md；
- 将大段概念表、命令速查移到 `references/`；
- 增加输出契约与版本绑定；
- 明确“通用 Yocto 问题用本 skill，工程特定约定用 project-expert”。

### 4.5 quantum-yocto-project-expert

状态：工程约定清晰，但需绑定项目版本并复核最新变化。

优点：

- 明确工程根目录和配置分层。
- 职责边界清楚：profile、machine conf、生成配置、local.conf。
- 强调“先读实际文件验证，避免凭记忆断言”。

问题：

- 硬编码工程绝对路径；作为项目专用 skill 可接受，但需绑定项目 commit / manifest 版本。
- 无输出契约。
- 无风险标签。
- 近期 `lunch.sh` 增加了 profile 变量自动扫描、unset 与 warning 机制；该 skill 中的 profile 变量生命周期描述需复核是否已覆盖。

建议：

- 增加 `project_root`、`verified_commit`、`verified_on`；
- 更新 profile 变量生命周期约定；
- 与 `yocto-expert` 的边界保持清晰。

---

## 5. 触发重叠矩阵

| 重叠主题 | 相关 skills | 当前风险 | 建议边界 |
|---|---|---|---|
| Yocto 构建与失败诊断 | `yocto-expert`、`bitbake-failure-diagnosis`、`quantum-yocto-project-expert` | 同一问题可能被多个 skill 解释，结论不一致 | 通用概念用 `yocto-expert`；失败日志诊断用 `bitbake-failure-diagnosis`；工程特定约定用 `quantum-yocto-project-expert` |
| QEMU 启动验证 | `qemu-boot-verification`、`verification-gate-expert` | 都涉及证据和报告 | `qemu-boot-verification` 执行验证；`verification-gate-expert` 做最终完成判定 |
| 嵌入式/Linux 稳定性 | `linux-kernel-expert`、`buildroot-linux-stability-expert`、`android-stability-expert`、`stability-analysis-expert` | 边界不清，且 `stability-analysis-expert` 为空目录 | Android 用 Android skill；Buildroot 用 Buildroot skill；AArch64 内核源码分析用 `linux-kernel-expert`；空目录待清理或填充 |
| 嵌入式代码 | `embedded-code-expert`、`embedded-code-developer`、`rtos-expert`、`bootloader-expert` | 分析与编写、RTOS、Bootloader 场景重叠 | 分析用 `embedded-code-expert`；编写用 `developer`；RTOS 用 `rtos-expert`；启动链用 `bootloader-expert` |
| NPU 全栈 | `npu-architecture-expert`、`npu-compiler-expert`、`npu-software-expert`、`npu-verification-expert`、`ai-workload-expert` | 用户可能不知道选哪层 | 需要 `skill-router` 按问题层级路由 |
| 许可证与合规 | `software-license-expert`、`tech-compliance-expert` | 开源许可证与出口/数据合规相邻 | 许可证/SBOM 用前者；出口管制/SEP/数据跨境用后者 |
| CI/运维 | `scm-expert`、`it-system-admin-expert`、`linaro-lkft-expert` | 构建集群与测试基础设施有交叉 | Gerrit/Jenkins/仓库用 SCM；服务器健康用 IT admin；LAVA/LKFT 用 Linaro skill |
| 教育类 | `shanghai-grade3-chinese-expert`、`shanghai-grade3-english-expert`、`shanghai-primary-math-expert` | 重叠较低 | 保持独立，按学科触发 |

---

## 6. 问题分类清单

### P0：结构破损

- `stability-analysis-expert`：空目录，无 `SKILL.md`。
- 建议：确认是否废弃；若保留，需补充完整 skill。

### P1：输出契约缺失

- 37/38 个 skill 无明确输出契约。
- 仅 `verification-gate-expert` 定义了 `PASS/FAIL/INSUFFICIENT_EVIDENCE`。
- 影响：skill 之间无法可靠接力。

### P2：版本与知识新鲜度不足

- 35 个 skill 只有 `version: 1.0.0` 类字段。
- 无 `verified_on`、`knowledge_version`、`source_scope`。
- 高风险领域：Yocto、Linux kernel、ARM、LPDDR、硬件总线、QEMU。

### P3：资源组织单一

- 37/38 个 skill 无 `references/`、`assets/`、`scripts/`。
- 大量 SKILL.md 超过 500 或 1000 行。
- 影响：上下文占用大，维护困难。

### P4：触发边界不清

- Yocto/Build/QEMU/稳定性/嵌入式代码/NPU 系列存在多 skill 交叉。
- 需要 `skill-router` 或触发矩阵。

### P5：命名规范

- `arm_expert` 使用下划线，不符合 hyphen-case。
- 其他 37 个符合规范。

### P6：模板残留

- 严格 TODO/TBD 很少；`rtos-expert` 有真实 TODO 注释。
- 大量 `XXX`、`xxx`、`placeholder` 是示例或技术占位，不应直接判错。
- 建议：只在 package 验证或人工复核时处理真正残留。

### P7：风险标签缺失

- 多数 skill 未标明是否只读、是否修改配置、是否运行构建、是否启动 QEMU、是否破坏性操作。
- 影响：自动执行与确认策略难以精确控制。

---

## 7. 优先级评分与建议执行顺序

评分规则：每项 0-3 分，满分 15。

- 高频使用
- 高风险
- 版本敏感
- 可自动化
- 证据缺口

| Skill | 高频 | 高风险 | 版本敏感 | 可自动化 | 证据缺口 | 总分 | 建议 |
|---|---:|---:|---:|---:|---:|---:|---|
| bitbake-failure-diagnosis | 3 | 3 | 3 | 3 | 2 | 14 | 首批接入输出契约 |
| qemu-boot-verification | 3 | 3 | 2 | 3 | 3 | 14 | 首批接入输出契约与门禁 |
| verification-gate-expert | 3 | 2 | 1 | 3 | 3 | 12 | 作为样板补齐版本/风险标签 |
| yocto-expert | 3 | 2 | 3 | 2 | 2 | 12 | 拆分 references + 输出契约 |
| quantum-yocto-project-expert | 3 | 2 | 3 | 2 | 2 | 12 | 绑定项目版本并复核新约定 |
| linux-kernel-expert | 2 | 3 | 3 | 2 | 2 | 12 | 增加版本绑定与资源拆分 |
| arm_expert | 2 | 2 | 3 | 3 | 2 | 12 | 修命名并绑定 ARM 规范版本 |
| lpddr-expert | 1 | 3 | 3 | 2 | 2 | 11 | 绑定 JEDEC 标准版本 |
| linaro-lkft-expert | 1 | 2 | 3 | 3 | 2 | 11 | 增加自动化路由 |
| software-license-expert | 2 | 3 | 2 | 2 | 2 | 11 | 增加 SBOM 输出契约 |
| npu-verification-expert | 2 | 2 | 2 | 3 | 3 | 12 | 接入验证门禁 |
| stability-analysis-expert | 0 | 0 | 0 | 0 | 0 | 0 | 空目录，待清理或补齐 |

建议执行顺序：

1. 清理或补齐 `stability-analysis-expert`。
2. 以 `verification-gate-expert` 为样板，固化统一输出契约。
3. 改造 `bitbake-failure-diagnosis` 与 `qemu-boot-verification`。
4. 改造 `yocto-expert` 与 `quantum-yocto-project-expert`。
5. 建立 `skill-router` 和触发矩阵。
6. 给版本敏感 skill 增加 `verified_on` / `knowledge_version` / `source_scope`。
7. 对大体量 skill 分批拆 `references/`。

---

## 8. 建议的最小后续动作

如果只做下一阶段，建议范围为：

```text
verification-gate-expert
bitbake-failure-diagnosis
qemu-boot-verification
```

目标：

```text
统一输出契约 + 验证门禁接入 + 长任务证据摘要
```

这三个 skill 改造完成后，即可形成最小闭环：

```text
失败诊断 → QEMU 验证 → 验证门禁 → 统一报告
```

---

## 9. 只读约束确认

本审计未执行以下操作：

- 未修改任何现有 `SKILL.md`；
- 未新增任何 skill；
- 未运行 `package_skill.py`；
- 未写入 `/home/lion/workdir/sourcecode/quantum_yocto`；
- 未读取 `plan.md` / `plan.json`；
- 唯一写入文件为 `/home/lion/.codebuddy/skills/skill-audit.md`。

---

## 10. Phase 3 状态更新（2026-12-11）

本阶段已按审计报告执行目录治理和版本绑定，未改变 skills 的核心行为。

### 已完成

- 删除空目录 `stability-analysis-expert/`。
  - 原因：无 `SKILL.md`，且稳定性路由已由 `skill-router`、`linux-kernel-expert`、`buildroot-linux-stability-expert`、`android-stability-expert` 覆盖。
- 重命名 `arm_expert/` → `arm-expert/`。
  - `SKILL.md` 中 `name: arm_expert` 已改为 `name: arm-expert`。
  - 新目录已通过 `package_skill.py` 验证后再删除旧目录。
- 为以下 skills 增加 `verified_on`、`knowledge_version`、`source_scope`：
  - `yocto-expert`
  - `quantum-yocto-project-expert`
  - `linux-kernel-expert`
  - `arm-expert`
  - `lpddr-expert`
  - `hardware-bus-expert`

### 当前总数

- 用户级 skill 目录仍为 38 个：
  - 删除 1 个空目录 `stability-analysis-expert`；
  - 新增 1 个规范目录 `arm-expert`。

### 仍需后续处理

- 大体量 skill 拆分 `references/`；
- 更多 skill 接入统一输出契约；
- `skill-router` 路由表需将 `arm_expert` 更新为 `arm-expert`。

---

## 11. Phase 5a 状态更新（2026-12-11）

Pilot 对象：`rtos-expert`。

### 已完成

- 原始 `SKILL.md` 已备份到：
  ```text
  /tmp/phase5-backup/rtos-expert/SKILL.md
  ```
- `SKILL.md` 从 1663 行缩减到 115 行，只保留：
  - frontmatter；
  - 输出语言规范；
  - 核心能力摘要；
  - 源码分析总流程；
  - References 路由；
  - 分析输出要求；
  - 使用场景；
  - 注意事项；
  - Output Contract；
  - Verification Gate Handoff。
- 新增 9 个 references：
  - `call-chain-analysis.md`
  - `zephyr.md`
  - `freertos.md`
  - `rt-thread.md`
  - `cross-rtos-comparison.md`
  - `architecture.md`
  - `output-templates.md`
  - `commenting-conventions.md`
  - `debugging.md`
- 章节覆盖检查通过，原主要章节均能映射到 SKILL.md 或 references。
- `package_skill.py` 验证通过，产物：
  ```text
  /tmp/rtos-expert.zip
  ```

### 结论

Pilot 拆分方式有效，可继续 Phase 5b 批量拆分其他大体量 skills。

---

## 12. Phase 5b 状态更新（2026-12-11）

已完成 4 个大 skill 的批量拆分：

- `embedded-code-developer`
- `buildroot-linux-stability-expert`
- `lpddr-expert`
- `arm-expert`

每个 skill：

- 原始 `SKILL.md` 已备份到 `/tmp/phase5-backup/<skill>/SKILL.md`；
- 已生成 `references/`；
- `SKILL.md` 只保留入口、路由、输出契约和门禁交接；
- 详细内容按主题迁移到 references；
- 均通过 `package_skill.py` 验证并生成 `/tmp/<skill>.zip`。

新增 reference 概览：

- `embedded-code-developer`：driver / hal / rtos / build systems / coding standards / common components。
- `buildroot-linux-stability-expert`：boot / panic / deadlock / memory corruption / driver crash / OOM leak / interrupt power / FS watchdog RT / debug tooling / root-cause methodology。
- `lpddr-expert`：JEDEC protocol / controller / PHY training / timing validation / driver integration。
- `arm-expert`：register extraction / XML sources / validation / AArch64 exception / memory model。

结论：Phase 5b 拆分完成，后续可进入 Phase 5c 或统一 CHANGELOG。

---

## 13. Phase 5c 状态更新（2026-12-11）

Phase 5c 分两波完成。第一波拆分 `vim-expert`、`gdb-expert`、`trace32-expert`、`web-development-expert`。第二波（本轮）拆分以下 4 个 skill：

- `focus-training-expert`
- `linux-kernel-expert`
- `bootloader-expert`
- `android-stability-expert`

每个 skill：

- 原始 `SKILL.md` 已备份到 `/tmp/phase5-backup/<skill>/SKILL.md`；
- 已生成 `references/`；
- `SKILL.md` 只保留 frontmatter、输出语言规范、核心原则、路由、Output Contract 和 Verification Gate Handoff；
- 详细内容按主题迁移到 references；
- 原文章节标题覆盖检查 100% 通过；
- 均通过 `package_skill.py` 验证并生成 `/tmp/<skill>.zip`。

新增 reference 概览：

- `focus-training-expert`：memory training / attention training / reading training / materials / training plans。
- `linux-kernel-expert`：debug tracing / design templates / process scheduler / memory management / VFS / networking / block layer / interrupts & locking / drivers & device tree / ARM64 architecture。
- `bootloader-expert`：boot flows / ATF / secure boot / U-Boot / UEFI-EDK2 / debug diagnostics。
- `android-stability-expert`：ANR / native crash / watchdog / LMK memory / Binder / bootloop / SELinux / Dropbox / debug toolkit。

门禁与输出契约：

- `linux-kernel-expert` 原有 Output Contract 与 Verification Gate Handoff 逐字保留；
- `bootloader-expert`、`android-stability-expert`、`focus-training-expert` 新增 Output Contract 与 Gate Handoff；
- 领域 verdict 分别为 `SOURCE_ANALYSIS_*`、`DIAGNOSIS_*` / `INSUFFICIENT_EVIDENCE`、`TRAINING_PLAN_PROVIDED` / `GUIDANCE_PROVIDED` / `INSUFFICIENT_EVIDENCE`。

结论：Phase 5c 两波共 8 个大 skill 完成 `SKILL.md` + `references/` 改造；连同 Phase 5a/5b，累计 13 个大 skill 完成拆分。后续可进入 Phase 6（统一 CHANGELOG 与发布包）。

---

## 14. Phase 6 状态更新（2026-12-11）

目标：把 Phase 1～5 的改动固化为 git 持久化变更记录，取代 `/tmp` 临时 zip 产物。

### 已完成

- 新增 `.gitignore`：忽略 `dist/`、`*.zip`、`__pycache__/`、`*.pyc`、`.DS_Store`。
- 新增 `CHANGELOG.md`：按 Phase 倒序记录 Phase 1～6 全部变更。
- 修复 `quantum-yocto-project-expert`：移除硬编码绝对路径 `/home/lion/workdir/sourcecode/quantum_yocto`，改为环境无关的“工程根目录由当前环境决定”。
- 全量 `package_skill.py` 验证：38/38 PASS。
- 提交 `21ac611`，推送至 `git@github.com:kimihuang/myskills.git` 的 `main` 分支。

结论：skills 已真正持久化到 GitHub；新服务器可通过 `git clone <url> ~/.codebuddy/skills` 复用。

---

## 15. Phase 7 状态更新（2026-12-11）

目标：验证跨服务器持久化的真实可用性，并固化引用完整性检查。

### 已完成

- **克隆实测**：从 GitHub clone 到 `/tmp/skills-clone-test`，模拟新服务器环境。
  - 38 个 skill 目录、38 个 `SKILL.md`、98 个 references 文件全部到位；
  - `CHANGELOG.md` / `.gitignore` 存在；
  - 提交版本 `21ac611` 与本地一致。
- **克隆副本全量验证**：`package_skill.py` 38/38 PASS，0 失败。
- **关键内容抽检**：`skill-router` 入口、Output Contract、android references、quantum 硬编码路径清除，全部通过。
- **引用完整性脚本**：新增 `scripts/check_references.py`，支持跨 skill 引用（`verification-gate-expert/references/...`）与本地 `references/` / `assets/` 检查，断链时退出码为 1。
  - 本地仓库：150 处引用，0 断链；
  - 克隆副本：150 处引用，0 断链；
  - 负向自检（故意删除一个 reference）：检出 3 处断链并返回 1，脚本有效。
- **误报澄清**：初版 grep 将 `verification-gate-expert/references/output-contract.md` 误判为 17 处断链；修正跨 skill 路径后确认 `real_broken=0`。

### 剩余缺口（供后续 Phase 决策）

- Output Contract 覆盖 19/38，Verification Gate Handoff 覆盖 17/38。
- `verified_on` 覆盖 14/38。
- golden cases（路由 8 条 + 工程契约 4 条）仍为 markdown 记录，未自动化为可执行回归脚本。

结论：Phase 7 全部完成，跨服务器持久化可用性已通过实际 clone 验证。后续可进入 Phase 8（输出契约与元数据补齐）或 Phase 9（golden cases 自动化）。

---

## 16. Phase 8 状态更新（2026-12-11）

目标：把输出契约、验证门禁与版本元数据推广到全部 38 个 skill。

### 已完成（按 Wave）

- **Wave A（8 个技术分析类）**：ai-workload / cuda / hardware-bus / performance-profiling / npu-architecture / npu-compiler / npu-software / npu-verification。
- **Wave B（6 个工程运维与工具类）**：embedded-code-expert / it-system-admin / linaro-lkft / scm / host-training / translator。
- **Wave C（5 个教育合规类）**：grade3-chinese / grade3-english / primary-math / software-license / tech-compliance。
- **Wave D（2 个门禁体系自身）**：skill-router、verification-gate-expert 仅补 Gate Handoff。
- **Wave E（6 个仅补元数据）**：buildroot-linux-stability / embedded-code-developer / gdb / trace32 / vim / web-development。

采用配置驱动脚本 `/tmp/phase8_apply.py`（临时，不入库）批量应用，幂等且只追加缺失段落。

### 字段覆盖（补齐前 → 补齐后）

| 字段 | 补齐前 | 补齐后 |
|---|---:|---:|
| Output Contract | 19/38 | **38/38** |
| Verification Gate Handoff | 17/38 | **38/38** |
| `verified_on` | 14/38 | **38/38** |
| `knowledge_version` | 14/38 | **38/38** |
| `version` | 37/38 | **38/38** |

### 验证

- `check_references.py`：169 处引用，0 断链。
- `package_skill.py`：38/38 PASS。
- 抽检 ai-workload / translator / skill-router 的 frontmatter 与契约段落，格式正确；`git diff` 为 607 insertions / 26 deletions，删除部分均为 frontmatter 字段重建，未改动正文。

### 剩余缺口

- golden cases（路由 8 条 + 工程契约 4 条）仍为 markdown 记录，未自动化为可执行回归脚本。

结论：Phase 8 全部完成，输出契约与版本元数据已达 100% 覆盖。后续可进入 Phase 9（golden cases 自动化）。

---

## 17. Phase 9 状态更新（2026-12-11）

目标：把 golden cases 从 markdown 记录转化为可执行、可重复的回归脚本。

### 已完成

- 新增 4 个脚本（位于 `scripts/`）：
  - `check_routing.py`：解析触发矩阵 + router golden cases，用关键词匹配回归 8 条路由用例。
  - `check_contracts.py`：校验 38 个 skill 的输出契约字段与 verdict 合法性，处理两类例外 schema。
  - `check_verdict_mapping.py`：校验领域 verdict 声明与统一三态映射链。
  - `run_golden_cases.py`：统一入口，依次运行四项检查并汇总 verdict。
- 修复触发矩阵：为最终门禁行补充中文触发词，使 Case 8 纯中文请求可被脚本匹配。
- 修正 `check_contracts.py` 的 verdict 解析：同时支持列表式（`- \`X\`：...`）与散文式（`Use \`X\` ...`）声明。

### 验证结果

| 检查 | 结果 |
|---|---|
| routing | 8/8 PASS |
| contracts | 38/38 PASS |
| verdict_mapping | 36/36 PASS |
| references | 169 引用 0 断链 |
| 统一入口 verdict | PASS |

负向自检（临时副本 `/tmp/phase9-negative`，已删除）：

- 篡改路由 expected → routing FAIL，退出 1。
- 删除契约字段 → contracts FAIL，退出 1。
- 删除 reference 文件 → references FAIL，退出 1。
- 篡改默认 verdict → verdict_mapping FAIL，退出 1。
- 统一入口在篡改副本上总 verdict FAIL，退出 1；真实仓库保持 PASS。

### 边界说明

- 脚本验证结构、路由规则与嵌套引用的一致性，不替代 LLM 语义判断（不重新执行 skill 得出 verdict）。
- 路由回归基于关键词匹配的触发矩阵近似实现；矩阵调整需同步 golden cases。

### 提交状态

按用户明确要求，Phase 9 变更未提交、未推送到 GitHub，保留在工作区供审阅。

结论：Phase 9 完成，Roadmap（Phase 1～9）全部收尾。golden cases 已自动化为可重复回归门禁。
