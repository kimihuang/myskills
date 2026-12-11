#!/usr/bin/env python3
"""检查 skills 仓库内 SKILL.md 对 references/ 与 assets/ 资源的引用完整性。

用法:
    python3 scripts/check_references.py [skills_root]

默认 skills_root 为本脚本所在目录的父目录。退出码 0 表示无断链，1 表示存在断链。
"""
import argparse
import re
import sys
from pathlib import Path

# 匹配 references/xxx.md、assets/xxx.md，可选 skill 前缀（跨 skill 引用）
REF_PATTERN = re.compile(
    r"(?:(?P<skill>[A-Za-z0-9][A-Za-z0-9_-]*)/)?"
    r"(?P<kind>references|assets)/(?P<file>[A-Za-z0-9_.-]+)"
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", nargs="?", default=None,
        help="skills 根目录（默认：脚本所在目录的父目录）",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent

    skill_files = sorted(root.glob("*/SKILL.md"))
    if not skill_files:
        print(f"ERROR: 在 {root} 下未找到 */SKILL.md", file=sys.stderr)
        return 1

    checked = 0
    broken = []
    for skill_md in skill_files:
        owner = skill_md.parent.name
        text = skill_md.read_text(encoding="utf-8")
        for match in REF_PATTERN.finditer(text):
            prefix = match.group("skill")
            kind = match.group("kind")
            filename = match.group("file")
            target_owner = prefix if prefix else owner
            target = root / target_owner / kind / filename
            checked += 1
            if not target.is_file():
                broken.append((owner, match.group(0), str(target)))

    print(f"skills: {len(skill_files)}  refs_checked: {checked}  broken: {len(broken)}")
    for owner, ref, target in broken:
        print(f"  BROKEN  {owner}: {ref}  ->  {target}")

    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
