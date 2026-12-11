#!/usr/bin/env python3
"""路由 golden cases 回归检查：用触发矩阵关键词验证 router-golden-cases.md。

用法:
    python3 scripts/check_routing.py [skills_root]

默认 skills_root 为脚本所在目录的父目录。全部 PASS 退出码 0，否则 1。
"""
import re
import sys
from pathlib import Path

BT = re.compile(r"`([^`]+)`")


def matrix_rows(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("Trigger keywords", "---"):
            continue
        keywords = BT.findall(cells[0])
        primary = BT.findall(cells[2])
        rows.append((keywords, primary))
    return rows


def golden_cases(path):
    text = path.read_text(encoding="utf-8")
    cases = []
    for block in re.split(r"\n## Case \d+\s*\n", text)[1:]:
        req = re.search(r"- Request: `([^`]+)`", block)
        exp = re.search(r"- Expected primary: (.+)", block)
        result = re.search(r"- Result: (PASS|FAIL)", block)
        if not (req and exp and result):
            continue
        cases.append({
            "request": req.group(1),
            "expected": BT.findall(exp.group(1)),
            "result": result.group(1),
        })
    return cases


def predict(request, rows):
    low = request.lower()
    for keywords, primary in rows:
        if any(kw.lower() in low for kw in keywords):
            return primary
    return []


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    rows = matrix_rows(root / "skill-router/references/trigger-matrix.md")
    cases = golden_cases(root / "skill-router/references/router-golden-cases.md")
    failed = 0
    for i, case in enumerate(cases, 1):
        predicted = predict(case["request"], rows)
        match = bool(set(predicted) & set(case["expected"]))
        ok = match and case["result"] == "PASS"
        if not ok:
            failed += 1
        status = "PASS" if ok else "FAIL"
        print(f"  Case {i}: {status}  request={case['request']!r} "
              f"expected={case['expected']} predicted={predicted}")
    print(f"routing: {len(cases) - failed}/{len(cases)} PASS, {failed} FAIL")
    return 1 if failed or not cases else 0


if __name__ == "__main__":
    sys.exit(main())
