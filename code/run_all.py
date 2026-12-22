#!/usr/bin/env python3
"""一键复现 Week4 全部结果：生成配置、校验三组配置、导出并读回目标。

在 Week4 目录下运行：python3 code/run_all.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = ROOT / "results" / "validation_record.md"

CASES = [
    ("原配置（合法原件）", "map_parking_a", 0,
     "格式与停车范围均合法，保留供任务 3 和下周使用。"),
    ("错误副本 1：必填字段缺失", "error_cases/missing_yaw/map_parking_a", 1,
     "具体错误：points[0] 缺少 yaw，属于格式错误；坐标本身仍在停车区内。"
     "修正办法：补回以度记录的 yaw: 28.072487。"),
    ("错误副本 2：坐标越界", "error_cases/out_of_bounds/map_parking_a", 1,
     "具体错误：x=6.8 超过 site.yaml 中 xmax=6.0，属于与当前场地有关的越界错误；"
     "字段格式本身完整。修正办法：把 x 改回闭区间 [0.0, 6.0] 内，"
     "例如恢复原值 x=1.2，并按新位置重新计算 yaw。"),
]


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    print("$", " ".join(args))
    result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result


def main() -> int:
    generate = run([sys.executable, "code/generate_waypoints.py"])
    if generate.returncode != 0:
        return generate.returncode

    sections = [
        "# 逐项检查记录",
        "",
        "校验程序使用 `yaml.safe_load` 读取同一场地目录下的 `site.yaml` 与 "
        "`waypoints.yaml`；停车范围从 `site.yaml` 的 `bounds` 读取，"
        "点位按闭区间判断。原配置应通过，两份错误副本应分别被检出。",
        "",
    ]
    ok = True
    for title, site_dir, expected_code, explanation in CASES:
        result = run([sys.executable, "code/validate_waypoints.py", site_dir])
        matched = result.returncode == expected_code
        ok = ok and matched
        sections.extend([
            f"## {title}",
            "",
            f"- 检查目录：`{site_dir}`",
            f"- 退出码：{result.returncode}（预期 {expected_code}）",
            f"- 判断：{explanation}",
            "",
            "```text",
            result.stdout.strip(),
            "```",
            "",
        ])

    RECORD_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECORD_PATH.write_text("\n".join(sections), encoding="utf-8")
    print(f"已生成：{RECORD_PATH}")

    export = run([sys.executable, "code/export_goal_preview.py"])
    ok = ok and export.returncode == 0
    print("全部复现完成：", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
