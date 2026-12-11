#!/usr/bin/env python3
"""统一 golden cases 回归入口：依次运行全部检查脚本并汇总结果。

用法:
    python3 scripts/run_golden_cases.py [skills_root]

运行:
1. check_routing.py      - 路由 golden cases (8)
2. check_contracts.py    - 输出契约字段 (38)
3. check_verdict_mapping.py - verdict 映射 (36)
4. check_references.py   - 引用完整性

任一子检查失败则总退出码 1，全部通过为 0。输出 YAML 摘要供 verification-gate-expert 消费。
"""
import subprocess
import sys
from pathlib import Path

CHECKS = [
    ("routing", "check_routing.py"),
    ("contracts", "check_contracts.py"),
    ("verdict_mapping", "check_verdict_mapping.py"),
    ("references", "check_references.py"),
]


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    scripts = root / "scripts"
    results = {}
    for name, script in CHECKS:
        proc = subprocess.run(
            [sys.executable, str(scripts / script), str(root)],
            capture_output=True, text=True,
        )
        results[name] = proc.returncode == 0
        print(f"=== {name} (exit={proc.returncode}) ===")
        print(proc.stdout.rstrip())
        if proc.stderr.strip():
            print(proc.stderr.rstrip(), file=sys.stderr)

    all_ok = all(results.values())
    print("=== SUMMARY ===")
    for name, ok in results.items():
        print(f"  {name}: {'PASS' if ok else 'FAIL'}")
    print("verdict: " + ("PASS" if all_ok else "FAIL"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
