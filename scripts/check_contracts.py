#!/usr/bin/env python3
"""检查全部 SKILL.md 的 Output Contract 字段完整性与 verdict 合法性。

用法:
    python3 scripts/check_contracts.py [skills_root]

检查项:
1. 每个 SKILL.md 含 ## Output Contract 段落。
2. 标准领域 skill 的 yaml block 含 8 个必需字段，且 verdict 在该 skill 声明的领域 verdict 集合内。
3. 例外: verification-gate-expert 使用共享契约（三态），skill-router 使用路由契约 schema。
4. 每个 SKILL.md 含非空 ## Verification Gate Handoff 段落。

全部合规退出码 0，否则 1。
"""
import re
import sys
from pathlib import Path

REQUIRED = ["summary", "findings", "evidence", "confidence",
            "blockers", "next_actions", "verdict", "unverified"]
ROUTER_REQUIRED = ["task_type", "primary_skill", "secondary_skills",
                   "rationale", "alternatives", "requires_gate", "confidence", "unverified"]
UNIFIED = {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"}
EXEMPT = {"verification-gate-expert", "skill-router"}


def yaml_block(section):
    m = re.search(r"```yaml\s*\n(.*?)\n```", section, re.S)
    return m.group(1) if m else None


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    skills = sorted(root.glob("*/SKILL.md"))
    failed = 0
    checked = 0
    for path in skills:
        name = path.parent.name
        text = path.read_text(encoding="utf-8")
        errors = []

        m = re.search(r"^## Output Contract\s*\n(.*?)(?=\n## |\Z)", text, re.S | re.M)
        if not m:
            errors.append("missing ## Output Contract section")
        else:
            section = m.group(1)
            block = yaml_block(section)
            if name == "verification-gate-expert":
                for v in UNIFIED:
                    if f"`{v}`" not in section:
                        errors.append(f"missing unified verdict {v}")
            elif name == "skill-router":
                if not block:
                    errors.append("router yaml block missing")
                else:
                    for f in ROUTER_REQUIRED:
                        if not re.search(rf"^{f}:", block, re.M):
                            errors.append(f"router field missing: {f}")
            else:
                if not block:
                    errors.append("yaml block missing")
                else:
                    for f in REQUIRED:
                        if not re.search(rf"^{f}:", block, re.M):
                            errors.append(f"field missing: {f}")
                    vm = re.search(r"^verdict:\s*(\S+)", block, re.M)
                    verdict = vm.group(1) if vm else ""
                    # verdict 可能以列表 (- `X`: ...) 或散文 (Use `X` ...) 形式声明
                    domain = set(re.findall(r"`([A-Z][A-Z_]+)`", section))
                    allowed = domain | UNIFIED
                    if verdict and verdict not in allowed:
                        errors.append(f"verdict {verdict!r} not declared in domain/unified set")

        gm = re.search(r"^## Verification Gate Handoff\s*\n(.*?)(?=\n## |\Z)", text, re.S | re.M)
        if not gm:
            errors.append("missing ## Verification Gate Handoff section")
        elif not gm.group(1).strip():
            errors.append("empty ## Verification Gate Handoff section")

        checked += 1
        if errors:
            failed += 1
            print(f"  FAIL {name}: {'; '.join(errors)}")

    print(f"contracts: {checked - failed}/{checked} skills PASS, {failed} FAIL")
    return 1 if failed or not checked else 0


if __name__ == "__main__":
    sys.exit(main())
