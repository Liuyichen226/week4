#!/usr/bin/env python3
"""任务 3：导出目标位姿 JSON，读回四元数并复核车头方向。

纯偏航（绕 z 轴）四元数按 (x, y, z, w) 写作
(0, 0, sin(θ/2), cos(θ/2))，其中 θ 为弧度。
读回时用 θ = 2 * atan2(z, w) 还原方向，再与设备方向比较。
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "map_parking_a"
GOAL_PATH = ROOT / "results" / "goal_preview.json"
WRONG_GOAL_PATH = ROOT / "results" / "goal_preview_wrong_yaw.json"
IMAGE_PATH = ROOT / "images" / "goal_readback.png"
RECORD_PATH = ROOT / "results" / "readback_record.md"
WRONG_YAW_OFFSET_DEG = 40.0
TOLERANCE_DEG = 0.01


def wrap_angle_deg(angle: float) -> float:
    """把角度差折算到 [-180, 180) 度。"""
    return (angle + 180.0) % 360.0 - 180.0


def make_goal(name: str, x: float, y: float, yaw_deg: float) -> dict:
    theta = math.radians(yaw_deg)
    return {
        "name": name,
        "frame_id": "map",
        "position": {"x": x, "y": y, "z": 0.0},
        "orientation": {
            "x": 0.0,
            "y": 0.0,
            "z": math.sin(theta / 2.0),
            "w": math.cos(theta / 2.0),
        },
    }


def readback_yaw_deg(goal: dict) -> float:
    q = goal["orientation"]
    return math.degrees(2.0 * math.atan2(q["z"], q["w"]))


def draw_readback(site: dict, point: dict, correct_yaw: float, wrong_yaw: float) -> None:
    available_fonts = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
    for candidate in ("Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC",
                      "Noto Sans CJK JP", "SimHei", "DejaVu Sans"):
        if candidate in available_fonts:
            plt.rcParams["font.family"] = candidate
            break
    plt.rcParams["axes.unicode_minus"] = False

    bounds = site["bounds"]
    device = site["device"]
    px, py = float(point["x"]), float(point["y"])
    ex, ey = float(device["x"]), float(device["y"])

    fig, ax = plt.subplots(figsize=(9, 6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f7f9fc")
    ax.add_patch(
        Rectangle(
            (bounds["xmin"], bounds["ymin"]),
            bounds["xmax"] - bounds["xmin"],
            bounds["ymax"] - bounds["ymin"],
            facecolor="#dbeafe", edgecolor="#2563eb", linewidth=2,
        )
    )
    ax.grid(True, color="#cbd5e1", linewidth=0.7, alpha=0.8)
    ax.set_xticks(range(0, 7))
    ax.set_yticks(range(0, 5))

    ax.plot(0, 0, marker="o", color="#111827", markersize=6)
    ax.annotate("原点 (0, 0)", (0, 0), xytext=(0.12, 0.18), fontsize=10)
    ax.add_patch(FancyArrowPatch((0, 0), (1.0, 0), arrowstyle="->",
                                 mutation_scale=16, color="#111827", linewidth=1.8))
    ax.text(1.05, -0.08, "+x", fontsize=12, fontweight="bold")
    ax.add_patch(FancyArrowPatch((0, 0), (0, 1.0), arrowstyle="->",
                                 mutation_scale=16, color="#111827", linewidth=1.8))
    ax.text(-0.16, 1.05, "+y", fontsize=12, fontweight="bold")

    ax.plot(px, py, marker="s", color="#dc2626", markersize=10, label="停车点")
    ax.plot(ex, ey, marker="*", color="#f59e0b", markeredgecolor="#92400e",
            markersize=20, label="设备")

    # 正确方向：停车点指向设备。
    ax.add_patch(FancyArrowPatch((px, py), (ex, ey), arrowstyle="->",
                                 mutation_scale=22, color="#16a34a", linewidth=2.6))
    # 错误副本方向：同一位置、同一箭头长度，朝向多偏 40°。
    length = math.hypot(ex - px, ey - py)
    wrong_rad = math.radians(wrong_yaw)
    wx, wy = px + length * math.cos(wrong_rad), py + length * math.sin(wrong_rad)
    ax.add_patch(FancyArrowPatch((px, py), (wx, wy), arrowstyle="->",
                                 mutation_scale=22, color="#dc2626", linewidth=2.2,
                                 linestyle="--"))

    ax.annotate(f"停车点 ({px:.1f}, {py:.1f}) m", (px, py),
                xytext=(0.3, 1.5), fontsize=10,
                arrowprops={"arrowstyle": "->", "color": "#dc2626"})
    ax.annotate(f"设备 ({ex:.1f}, {ey:.1f}) m", (ex, ey),
                xytext=(4.55, 2.95), fontsize=10,
                arrowprops={"arrowstyle": "->", "color": "#92400e"})
    ax.text(
        2.35, 1.55,
        f"正确车头方向 {correct_yaw:.2f}°\n与设备方向重合",
        fontsize=11, color="#166534",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.92},
    )
    ax.text(
        1.65, 3.25,
        f"错误副本 {wrong_yaw:.2f}°\n偏向 +40.00°（虚线）",
        fontsize=11, color="#991b1b",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.92},
    )

    ax.set_xlim(-0.7, 6.7)
    ax.set_ylim(-0.7, 4.55)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.set_title("目标位姿读回与方向对照（frame_id: map）", fontsize=14)
    ax.legend(loc="lower right", framealpha=0.95)
    fig.tight_layout()
    IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMAGE_PATH)
    fig.savefig(IMAGE_PATH.with_suffix(".svg"))
    plt.close(fig)


def main() -> int:
    site = yaml.safe_load((SITE_DIR / "site.yaml").read_text(encoding="utf-8"))
    waypoints = yaml.safe_load((SITE_DIR / "waypoints.yaml").read_text(encoding="utf-8"))
    point = waypoints["points"][0]
    device = site["device"]

    expected_yaw = math.degrees(
        math.atan2(float(device["y"]) - float(point["y"]),
                   float(device["x"]) - float(point["x"]))
    )

    goal = make_goal(point["name"], float(point["x"]), float(point["y"]),
                     float(point["yaw"]))
    wrong_goal = make_goal(point["name"], float(point["x"]), float(point["y"]),
                           float(point["yaw"]) + WRONG_YAW_OFFSET_DEG)

    GOAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    GOAL_PATH.write_text(json.dumps(goal, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    WRONG_GOAL_PATH.write_text(
        json.dumps(wrong_goal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # 从磁盘读回，而不是直接使用内存中的对象。
    loaded = json.loads(GOAL_PATH.read_text(encoding="utf-8"))
    loaded_wrong = json.loads(WRONG_GOAL_PATH.read_text(encoding="utf-8"))
    readback = readback_yaw_deg(loaded)
    wrong_readback = readback_yaw_deg(loaded_wrong)
    diff = wrap_angle_deg(readback - expected_yaw)
    wrong_diff = wrap_angle_deg(wrong_readback - expected_yaw)
    q = loaded["orientation"]
    q_norm = math.sqrt(sum(float(q[k]) ** 2 for k in ("x", "y", "z", "w")))

    draw_readback(site, point, readback, wrong_readback)

    lines = [
        "# 目标位姿读回记录",
        "",
        f"- 目标文件：`results/goal_preview.json`",
        f"- name：`{loaded['name']}`，frame_id：`{loaded['frame_id']}`",
        f"- position：x={loaded['position']['x']}, y={loaded['position']['y']}, "
        f"z={loaded['position']['z']}",
        f"- orientation：x={q['x']:.9f}, y={q['y']:.9f}, "
        f"z={q['z']:.9f}, w={q['w']:.9f}",
        f"- 四元数模长：{q_norm:.9f}（应为 1）",
        f"- 设备方向 atan2(Δy, Δx)：{expected_yaw:.6f}°",
        f"- 读回方向 2×atan2(z, w)：{readback:.6f}°",
        f"- 正确目标角差（折算到 [-180°, 180°)）：{diff:.6f}°，"
        f"容差 {TOLERANCE_DEG}°，结论：{'PASS' if abs(diff) <= TOLERANCE_DEG else 'FAIL'}",
        f"- 错误副本：位置不变，朝向人为 +{WRONG_YAW_OFFSET_DEG:.0f}°；"
        f"读回 {wrong_readback:.6f}°，角差 {wrong_diff:.6f}°，"
        f"结论：{'已检出偏向（FAIL，符合预期）' if abs(wrong_diff) > TOLERANCE_DEG else '未检出（异常）'}",
        "- 最终保留 `goal_preview.json` 作为下周使用的正确目标；"
        "上车前仍需按任务书重新实测停车点与设备位置。",
        "",
    ]
    RECORD_PATH.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print(f"已生成：{GOAL_PATH}")
    print(f"已生成：{WRONG_GOAL_PATH}")
    print(f"已生成：{IMAGE_PATH}")
    print(f"已生成：{RECORD_PATH}")
    return 0 if abs(diff) <= TOLERANCE_DEG and abs(wrong_diff) > TOLERANCE_DEG else 1


if __name__ == "__main__":
    raise SystemExit(main())
