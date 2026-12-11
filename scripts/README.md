# Skills 治理验证脚本

本目录（`~/.codebuddy/skills/scripts/`）存放用户级 skills 的回归验证脚本。供 AI 在修改 skill 后自检，也可供人工运行。

所有脚本只读，不修改任何 skill 文件；检查失败时退出码为 `1`，通过为 `0`。

## 何时运行

| 变更类型 | 应运行的脚本 |
|---|---|
| 修改任意 `SKILL.md` 或 `references/` | `run_golden_cases.py`（全量，推荐） |
| 修改 `trigger-matrix.md` 或 `router-golden-cases.md` | `check_routing.py` |
| 新增 skill 或修改 Output Contract / verdict | `check_contracts.py`、`check_verdict_mapping.py` |
| 增删改 references/ 或 assets/ 引用 | `check_references.py` |
| 提交前最终确认 | `run_golden_cases.py` |

不确定该跑哪个时，直接跑 `run_golden_cases.py`。

## 通用用法

```bash
# 从任意目录运行（默认扫描脚本上级的 skills 目录）
python3 ~/.codebuddy/skills/scripts/run_golden_cases.py

# 显式指定另一个 skills 目录（如 clone 副本 / 测试副本）
python3 ~/.codebuddy/skills/scripts/run_golden_cases.py /tmp/skills-clone-test
```

每个脚本都支持可选的 `skills_root` 参数，默认值为脚本所在目录的父目录。单项脚本用法相同：

```bash
python3 ~/.codebuddy/skills/scripts/check_routing.py [skills_root]
python3 ~/.codebuddy/skills/scripts/check_contracts.py [skills_root]
python3 ~/.codebuddy/skills/scripts/check_verdict_mapping.py [skills_root]
python3 ~/.codebuddy/skills/scripts/check_references.py [skills_root]
```

## 脚本清单

### `run_golden_cases.py` — 统一入口

依次运行下面四项检查，逐项打印结果，末尾输出 `verdict: PASS` 或 `FAIL`。任一子检查失败，总退出码为 `1`。

```text
=== SUMMARY ===
  routing: PASS
  contracts: PASS
  verdict_mapping: PASS
  references: PASS
verdict: PASS
```

### `check_routing.py` — 路由 golden cases

用 `skill-router/references/trigger-matrix.md` 的关键词规则，匹配 `router-golden-cases.md` 中每条 `Request`，验证预测的 primary skill 与用例期望一致。关键词大小写不敏感，按矩阵行序（特异性从高到低）取首个命中。

当前基线：8/8 PASS。

### `check_contracts.py` — 输出契约完整性

遍历所有 `*/SKILL.md`，检查 `## Output Contract` 与 `## Verification Gate Handoff` 段落存在且非空，并校验标准领域 skill 的 yaml block 含 8 个必需字段、默认 verdict 已声明。两类例外：`verification-gate-expert`（共享契约三态）、`skill-router`（路由契约 schema）。

当前基线：38/38 PASS。

### `check_verdict_mapping.py` — verdict 映射链

检查 `output-contract.md` 注册了统一三态，并校验每个默认 verdict 在本 skill 契约段落中声明或在共享契约中注册。无 yaml block 的 skill 跳过。

当前基线：36/36 PASS（2 个例外 skill 跳过）。

### `check_references.py` — 引用完整性

解析所有 SKILL.md 中 `references/xxx.md` 与 `<skill>/references/xxx.md`（跨 skill）形式的引用，验证目标文件存在。断链时逐条打印 `BROKEN`。

当前基线：169 处引用，0 断链。

## 与 verification-gate-expert 的协作

脚本只做**结构与规则一致性**验证，不重新执行 LLM 得出语义 verdict。因此：

- 脚本 `verdict: PASS` 只说明结构合规，不等于任务验收通过；
- 任务最终完成判定仍需 `verification-gate-expert` 结合实际构建、启动、日志等证据；
- 脚本 FAIL 时，不得声称“已完成”，应先修复结构问题。

## 维护约定

修改 skills 时，按以下规则同步，否则对应检查会失败：

- **新增 skill**：必须具备 `version` / `verified_on` / `knowledge_version` / `source_scope` / `risk_profile`、`## Output Contract`、`## Verification Gate Handoff`。
- **修改触发矩阵**：同步更新 `router-golden-cases.md`，保持关键词与预期 primary 一致。
- **修改 verdict**：在 `## Output Contract` 段落中以列表或散文形式声明该 verdict。
- **增删改 references/**：确保 SKILL.md 中的引用路径与目标文件一致。
