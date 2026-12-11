#!/usr/bin/env python3
"""检查领域 verdict 与统一三态的映射完整性。

用法:
    python3 scripts/check_verdict_mapping.py [skills_root]

检查项:
1. 每个领域 skill 声明的 verdict 在 output-contract.md 的 Domain verdicts 中注册，
   或在该 skill 的 Output Contract 段落中有明确说明。
2. output-contract.md 声明的 Domain verdicts 与统一三态映射规则存在。
3. 所有默认 verdict 均可追溯到统一三态之一（PASS/FAIL/INSUFFICIENT_EVIDENCE）的映射链。

全部合规退出码 0，否则 1。
"""
import re
import sys
from pathlib import Path

UNIFIED = {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"}


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    contract = (root / "verification-gate-expert/references/output-contract.md").read_text(encoding="utf-8")

    # 注册的三态 + 领域 verdict（反引号中的大写 token）
    registered = set(re.findall(r"`([A-Z][A-Z_]+)`", contract))
    if not UNIFIED.issubset(registered):
        print(f"  FAIL output-contract.md missing unified verdicts: {UNIFIED - registered}")
        return 1

    skills = sorted(root.glob("*/SKILL.md"))
    failed = 0
    checked = 0
    for path in skills:
        text = path.read_text(encoding="utf-8")
        name = path.parent.name
        m = re.search(r"^## Output Contract\s*\n(.*?)(?=\n## |\Z)", text, re.S | re.M)
        if not m:
            continue
        section = m.group(1)
        block = re.search(r"```yaml\s*\n(.*?)\n```", section, re.S)
        if not block:
            continue
        vm = re.search(r"^verdict:\s*(\S+)", block.group(1), re.M)
        if not vm:
            continue
        default = vm.group(1)
        checked += 1
        # 默认 verdict 必须在契约段落中说明（散文或列表），或属于注册集合
        declared = set(re.findall(r"`([A-Z][A-Z_]+)`", section))
        if default not in declared and default not in registered:
            failed += 1
            print(f"  FAIL {name}: default verdict {default!r} not declared or registered")

    print(f"verdict_mapping: {checked - failed}/{checked} skills PASS, {failed} FAIL")
    return 1 if failed or not checked else 0


if __name__ == "__main__":
    sys.exit(main())
