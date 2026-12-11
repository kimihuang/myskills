# Changelog

本文件记录 `~/.codebuddy/skills` 用户级 skill 治理的变更历史。格式参考 Keep a Changelog，按阶段倒序排列。

所有条目日期为 2026-12-11，除非另有说明。

---

## [Phase 9] - 2026-12-11

### Added

- `scripts/check_routing.py`：用触发矩阵关键词回归 8 条路由 golden cases。
- `scripts/check_contracts.py`：校验 38 个 skill 的输出契约字段与 verdict 合法性（含 `verification-gate-expert` / `skill-router` 两类例外）。
- `scripts/check_verdict_mapping.py`：校验领域 verdict 声明与统一三态映射链。
- `scripts/run_golden_cases.py`：统一回归入口，汇总四项检查并输出 YAML 摘要。

### Changed

- `skill-router/references/trigger-matrix.md`：为最终门禁行补充中文触发词（`任务做完`、`判断是否`、`验证通过`、`验证结果`），使纯中文请求可被脚本匹配。

### 验证

- 统一入口：routing 8/8、contracts 38/38、verdict_mapping 36/36、references 169 引用 0 断链，总 verdict `PASS`。
- 负向自检（临时副本）：篡改路由 expected → FAIL；删契约字段 → FAIL；删 reference → FAIL；篡改 verdict → FAIL；统一入口正确传递 FAIL。
- 真实仓库回归保持 `PASS`。

### 说明

- 本阶段为 Roadmap 收尾（Phase 1～9 完成）。
- 按用户要求，Phase 9 变更**未提交、未推送**，保留在工作区供审阅。

---

## [Phase 8] - 2026-12-11

### Added

- 为 19 个 skill 补齐 Output Contract，定义领域专属中间 verdict 及与统一三态的映射。
- 为 21 个 skill 补齐 Verification Gate Handoff（含 `skill-router` 与 `verification-gate-expert` 的门禁体系自身说明）。
- 为 24 个 skill 补齐 `verified_on`，为 25 个 skill 补齐 `knowledge_version` / `source_scope` / `risk_profile`。

### Changed

- 全量统一版本元数据：38/38 skill 现均含 `version`、`verified_on`、`knowledge_version`、`source_scope`、`risk_profile`。
- `translator` 从无版本元数据补齐为 `1.1.0`。
- 涉及阶段：
  - Wave A（8）：技术分析类（AI workload / CUDA / bus / profiling / NPU×4）。
  - Wave B（6）：工程运维与工具类（embedded-code-expert / IT admin / LKFT / SCM / host / translator）。
  - Wave C（5）：教育合规类（语文 / 英语 / 数学 / license / compliance）。
  - Wave D（2）：门禁体系自身（skill-router / verification-gate-expert），仅补 Gate Handoff。
  - Wave E（6）：大文件拆分后的剩余 skill，仅补元数据。

### 验证

- 字段覆盖：Output Contract 38/38、Gate Handoff 38/38、`verified_on` 38/38、`knowledge_version` 38/38、`version` 38/38。
- `check_references.py`：169 处引用 0 断链。
- `package_skill.py`：38/38 PASS。

---

## [Phase 7] - 2026-12-11

### Added

- `scripts/check_references.py`：引用完整性检查脚本，支持跨 skill 引用与负向自检。

### 验证

- 从 GitHub clone 到临时目录，模拟新服务器环境，38/38 skill 验证通过。
- 本地与克隆副本均 150 处引用 0 断链。

---

## [Phase 6] - 2026-12-11

### Added

- `.gitignore`：忽略 `dist/`、`*.zip`、`__pycache__/`、`*.pyc`、`.DS_Store`，避免打包产物入库。
- `CHANGELOG.md`：本文件，作为跨服务器持久化的统一变更记录。

### Changed

- `quantum-yocto-project-expert`：移除 frontmatter 与正文中的硬编码绝对路径 `/home/lion/workdir/sourcecode/quantum_yocto`，改为环境无关的“工程根目录由当前环境决定”，避免跨服务器路径失效。

### 验证

- 38 个 skill 全量通过 `package_skill.py` 验证。
- 提交并推送至 GitHub 远端 `git@github.com:kimihuang/myskills.git`，完成持久化。

---

## [Phase 5c] - 2026-12-11

### Changed

大文件拆分第二波，共 8 个 skill 完成 `SKILL.md` + `references/` 改造：

- 第一波：`vim-expert`、`gdb-expert`、`trace32-expert`、`web-development-expert`。
- 第二波：`focus-training-expert`、`linux-kernel-expert`、`bootloader-expert`、`android-stability-expert`。

每个 skill：

- 原始 `SKILL.md` 备份至 `/tmp/phase5-backup/<skill>/SKILL.md`（临时回滚点，不入库）；
- `SKILL.md` 仅保留 frontmatter、输出语言规范、核心原则、路由、Output Contract、Verification Gate Handoff；
- 详细内容按主题迁移到 `references/`；
- 原文章节标题覆盖检查 100% 通过；
- 均通过 `package_skill.py` 验证。

新增 reference 概览：

- `focus-training-expert`：memory / attention / reading / materials / training plans。
- `linux-kernel-expert`：debug tracing / design templates / process scheduler / memory management / VFS / networking / block layer / interrupts & locking / drivers & device tree / ARM64 architecture。
- `bootloader-expert`：boot flows / ATF / secure boot / U-Boot / UEFI-EDK2 / debug diagnostics。
- `android-stability-expert`：ANR / native crash / watchdog / LMK memory / Binder / bootloop / SELinux / Dropbox / debug toolkit。

### Added

- `linux-kernel-expert`：新增 `vfs.md`、`networking.md`、`block-layer.md`。
- `bootloader-expert`：新增 `debug-diagnostics.md`。
- `android-stability-expert`：新增 `dropbox.md`、`debug-toolkit.md`。
- `linux-kernel-expert` 原有 Output Contract 与 Verification Gate Handoff 逐字保留；其余三个 skill 新增 Output Contract 与 Gate Handoff。

---

## [Phase 5b] - 2026-12-11

### Changed

拆分 4 个大 skill 到 `references/`：

- `embedded-code-developer`
- `buildroot-linux-stability-expert`
- `lpddr-expert`
- `arm-expert`

每个 skill 均备份原文、生成 `references/`、精简 `SKILL.md`、通过 `package_skill.py` 验证。

---

## [Phase 5a] - 2026-12-11

### Added

- `rtos-expert`：拆分 pilot。`SKILL.md` 从 1663 行缩减到 115 行，新增 9 个 references（zephyr、freertos、rt-thread、call-chain-analysis、output-templates、commenting-conventions、architecture、cross-rtos-comparison、debugging），版本升至 2.0.0。

### 验证

- 章节覆盖检查通过，`package_skill.py` 验证通过。确认“轻量入口 + references”拆分方式可行。

---

## [Phase 4] - 2026-12-11

### Added

- `verification-gate-expert/references/engineering-skill-golden-cases.md`：4 条工程类 skill 输出契约 golden cases，结果 4/4 PASS。

### Changed

为高频工程 skill 增加 Output Contract 与 Verification Gate Handoff：

- `yocto-expert`：verdict `GUIDANCE_PROVIDED` / `BUILD_ISSUE_DETECTED` / `INSUFFICIENT_EVIDENCE`。
- `quantum-yocto-project-expert`：verdict `CONVENTION_CONFIRMED` / `CONVENTION_VIOLATION` / `PROJECT_STATE_UNVERIFIED`。
- `linux-kernel-expert`：verdict `SOURCE_ANALYSIS_CONFIRMED` / `SOURCE_ANALYSIS_INCOMPLETE` / `INSUFFICIENT_EVIDENCE`。

---

## [Phase 3] - 2026-12-11

### Removed

- 删除空目录 `stability-analysis-expert/`（无 `SKILL.md`，稳定性路由已由其他 skill 覆盖）。

### Changed

- 重命名 `arm_expert/` → `arm-expert/`，`name: arm_expert` → `name: arm-expert`，符合 hyphen-case 规范。
- 为以下 skill 增加 `verified_on` / `knowledge_version` / `source_scope`：
  `yocto-expert`、`quantum-yocto-project-expert`、`linux-kernel-expert`、`arm-expert`、`lpddr-expert`、`hardware-bus-expert`。
- 修复 `skill-router/references/trigger-matrix.md` 中残留的 `arm_expert` 旧名。

---

## [Phase 2] - 2026-12-11

### Added

- `skill-router/SKILL.md`：skill 路由与冲突仲裁入口。
- `skill-router/references/trigger-matrix.md`：24 类场景的 skill 触发映射。
- `skill-router/references/router-golden-cases.md`：8 条路由回归用例，结果 8/8 PASS。

---

## [Phase 1] - 2026-12-11

### Added

- 统一输出契约样板：`verification-gate-expert/references/output-contract.md`，公共字段 `summary / findings / evidence / confidence / blockers / next_actions / verdict / unverified`。
- 最小闭环：`bitbake-failure-diagnosis`（失败诊断）→ `qemu-boot-verification`（QEMU 验证）→ `verification-gate-expert`（验证门禁）→ 统一报告。结果 PASS。

### Changed

为最小闭环中的 skill 接入统一输出契约和验证门禁交接。

---

## [初始状态] - 2026-12-09

- 提交 `6ac75fa add myskils`、`43ff637 add scm-expert skill`、`7b173d5 添加quantum-yocto的skills`。
- 38 个 skill 目录，均为单文件大段知识；仅 `verification-gate-expert` 有明确输出契约。
