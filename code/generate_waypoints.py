#!/usr/bin/env python3
"""任务 1：计算巡检点朝向，生成配置，并绘制带标注的俯视图。

坐标约定：map 平面中 0° 指向 +x，逆时针为正；位置单位为米。
相机朝车头安装，因此车头方向应由停车点指向设备。
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import yaml

# 本周自选场地与点位。Δx=3.0、Δy=1.6，二者均非零且绝对值不相等。
MAP_ID = "map_parking_a"
BOUNDS = {"xmin": 0.0, "xmax": 6.0, "ymin": 0.0, "ymax": 4.0}
PARKING_POINT = {"name": "inspect_device_01", "x": 1.2, "y": 1.0}
DEVICE = {"x": 4.2, "y": 2.6}

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / MAP_ID
IMAGE_PATH = ROOT / "images" / "site_top_view.png"
CALC_PATH = ROOT / "results" / "direction_calculation.md"


def calculate_yaw() -> tuple[float, float, float, float]:
    """返回 Δx、Δy、yaw（弧度）、yaw（度）。"""
    dx = DEVICE["x"] - PARKING_POINT["x"]
    dy = DEVICE["y"] - PARKING_POINT["y"]
    yaw_rad = math.atan2(dy, dx)
    return dx, dy, yaw_rad, math.degrees(yaw_rad)


def write_configs(yaw_deg: float) -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)

    site = {"map_id": MAP_ID, "bounds": BOUNDS, "device": DEVICE}
    waypoints = {
        "frame": "map",
        "points": [
            {
                "name": PARKING_POINT["name"],
                "x": PARKING_POINT["x"],
                "y": PARKING_POINT["y"],
                # 保留 6 位小数，避免把 28.072487° 粗略写成 28° 带来的系统偏差。
                "yaw": round(yaw_deg, 6),
            }
        ],
    }

    (SITE_DIR / "site.yaml").write_text(
        yaml.safe_dump(site, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    (SITE_DIR / "waypoints.yaml").write_text(
        yaml.safe_dump(waypoints, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )


def write_calculation(dx: float, dy: float, yaw_rad: float, yaw_deg: float) -> None:
    distance = math.hypot(dx, dy)
    CALC_PATH.parent.mkdir(parents=True, exist_ok=True)
    CALC_PATH.write_text(
        "# 方向计算过程\n\n"
        f"- 停车点：({PARKING_POINT['x']:.1f}, {PARKING_POINT['y']:.1f}) m\n"
        f"- 设备位置：({DEVICE['x']:.1f}, {DEVICE['y']:.1f}) m\n"
        f"- Δx = {DEVICE['x']:.1f} - {PARKING_POINT['x']:.1f} = {dx:.1f} m\n"
        f"- Δy = {DEVICE['y']:.1f} - {PARKING_POINT['y']:.1f} = {dy:.1f} m\n"
        f"- 两点距离 = sqrt(Δx² + Δy²) = {distance:.1f} m\n"
        f"- yaw = atan2(Δy, Δx) = atan2({dy:.1f}, {dx:.1f}) "
        f"= {yaw_rad:.9f} rad = {yaw_deg:.6f}°\n"
        "- Δx、Δy 均非零，且 |Δx| ≠ |Δy|，符合任务书选点要求。\n"
        "- 0° 指向 +x、逆时针为正；Δx、Δy 均为正，方向位于第一象限，"
        "与图中箭头指向右上方一致。\n",
        encoding="utf-8",
    )


def draw_top_view(yaw_deg: float) -> None:
    available_fonts = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
    for candidate in ("Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC",
                      "Noto Sans CJK JP", "SimHei", "DejaVu Sans"):
        if candidate in available_fonts:
            plt.rcParams["font.family"] = candidate
            break
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(9, 6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f7f9fc")

    # 停车区边界
    width = BOUNDS["xmax"] - BOUNDS["xmin"]
    height = BOUNDS["ymax"] - BOUNDS["ymin"]
    ax.add_patch(
        Rectangle(
            (BOUNDS["xmin"], BOUNDS["ymin"]),
            width,
            height,
            facecolor="#dbeafe",
            edgecolor="#2563eb",
            linewidth=2,
        )
    )

    # 网格与尺寸标注
    ax.set_xticks(range(0, 7))
    ax.set_yticks(range(0, 5))
    ax.grid(True, color="#cbd5e1", linewidth=0.7, alpha=0.8)
    ax.annotate(
        "", xy=(6.0, -0.38), xytext=(0.0, -0.38),
        arrowprops={"arrowstyle": "<->", "color": "#334155"},
    )
    ax.text(3.0, -0.62, "停车区宽度 6.0 m", ha="center", va="top", fontsize=10)
    ax.annotate(
        "", xy=(-0.38, 4.0), xytext=(-0.38, 0.0),
        arrowprops={"arrowstyle": "<->", "color": "#334155"},
    )
    ax.text(-0.58, 2.0, "停车区高度 4.0 m", ha="center", va="center",
            rotation=90, fontsize=10)

    # 原点与坐标轴方向
    ax.plot(0, 0, marker="o", color="#111827", markersize=6)
    ax.annotate("原点 (0, 0)", (0, 0), xytext=(0.12, 0.18), fontsize=10)
    ax.add_patch(FancyArrowPatch((0, 0), (1.0, 0), arrowstyle="->",
                                 mutation_scale=16, color="#111827", linewidth=1.8))
    ax.text(1.05, -0.08, "+x", fontsize=12, fontweight="bold")
    ax.add_patch(FancyArrowPatch((0, 0), (0, 1.0), arrowstyle="->",
                                 mutation_scale=16, color="#111827", linewidth=1.8))
    ax.text(-0.16, 1.05, "+y", fontsize=12, fontweight="bold")

    # 停车点、设备与车头方向
    px, py = PARKING_POINT["x"], PARKING_POINT["y"]
    ex, ey = DEVICE["x"], DEVICE["y"]
    ax.plot(px, py, marker="s", color="#dc2626", markersize=10, label="停车点")
    ax.plot(ex, ey, marker="*", color="#f59e0b", markeredgecolor="#92400e",
            markersize=20, label="设备")
    ax.add_patch(
        FancyArrowPatch(
            (px, py), (ex, ey), arrowstyle="->", mutation_scale=22,
            color="#dc2626", linewidth=2.4,
        )
    )
    ax.annotate(
        f"停车点 {PARKING_POINT['name']}\n({px:.1f}, {py:.1f}) m",
        (px, py), xytext=(0.35, 1.55), fontsize=10,
        arrowprops={"arrowstyle": "->", "color": "#dc2626"},
    )
    ax.annotate(
        f"设备\n({ex:.1f}, {ey:.1f}) m",
        (ex, ey), xytext=(4.55, 3.05), fontsize=10,
        arrowprops={"arrowstyle": "->", "color": "#92400e"},
    )
    ax.text(
        2.55, 2.02,
        f"车头方向 yaw = {yaw_deg:.2f}°\nΔx = 3.0 m，Δy = 1.6 m",
        fontsize=11, color="#991b1b",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.9},
    )
    ax.text(
        3.0, 3.72,
        f"矩形停车区：x ∈ [0.0, 6.0] m，y ∈ [0.0, 4.0] m",
        ha="center", fontsize=10, color="#1d4ed8",
    )

    ax.set_xlim(-0.9, 6.7)
    ax.set_ylim(-0.9, 4.55)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x / m")
    ax.set_ylabel("y / m")
    ax.set_title(f"巡检点位俯视图（map_id: {MAP_ID}，frame: map）", fontsize=14)
    ax.legend(loc="lower right", framealpha=0.95)
    fig.tight_layout()
    IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMAGE_PATH)
    fig.savefig(IMAGE_PATH.with_suffix(".svg"))
    plt.close(fig)


def main() -> None:
    dx, dy, yaw_rad, yaw_deg = calculate_yaw()
    write_configs(yaw_deg)
    write_calculation(dx, dy, yaw_rad, yaw_deg)
    draw_top_view(yaw_deg)
    print(f"Δx={dx:.1f} m, Δy={dy:.1f} m")
    print(f"yaw=atan2({dy:.1f}, {dx:.1f})={yaw_rad:.9f} rad = {yaw_deg:.6f}°")
    print(f"已生成：{SITE_DIR / 'site.yaml'}")
    print(f"已生成：{SITE_DIR / 'waypoints.yaml'}")
    print(f"已生成：{IMAGE_PATH}")
    print(f"已生成：{CALC_PATH}")


if __name__ == "__main__":
    main()
