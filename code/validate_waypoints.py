#!/usr/bin/env python3
"""任务 2：校验点位文件的格式，以及点位是否位于停车边界内。

用法：
    python3 code/validate_waypoints.py map_parking_a
    python3 code/validate_waypoints.py error_cases/missing_yaw/map_parking_a
    python3 code/validate_waypoints.py error_cases/out_of_bounds/map_parking_a

退出码：全部通过为 0；任一项失败为 1。
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import yaml

REQUIRED_POINT_FIELDS = ("name", "x", "y", "yaw")


def is_finite_number(value: object) -> bool:
    """只接受 int/float（bool 不算坐标），且数值必须有限。"""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


class Checker:
    def __init__(self) -> None:
        self.results: list[tuple[bool, str]] = []

    def check(self, ok: bool, message: str) -> bool:
        self.results.append((ok, message))
        print(f"{'PASS' if ok else 'FAIL'}  {message}")
        return ok

    @property
    def passed(self) -> bool:
        return all(ok for ok, _ in self.results)


def load_yaml(path: Path, checker: Checker) -> dict | None:
    if not checker.check(path.is_file(), f"文件存在：{path}"):
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        checker.check(False, f"YAML 可由 safe_load 读取：{path.name}（{exc}）")
        return None
    if not checker.check(isinstance(data, dict), f"顶层为映射：{path.name}"):
        return None
    checker.check(True, f"YAML 可由 safe_load 读取：{path.name}")
    return data


def validate(site_dir: Path) -> bool:
    checker = Checker()
    print(f"\n检查目录：{site_dir}")
    site = load_yaml(site_dir / "site.yaml", checker)
    waypoints = load_yaml(site_dir / "waypoints.yaml", checker)
    if site is None or waypoints is None:
        print("结论：FAIL（基础文件或 YAML 结构不合法）")
        return False

    # ---- site.yaml：地图标识、边界、设备位置 ----
    map_id = site.get("map_id")
    checker.check(
        isinstance(map_id, str) and bool(map_id.strip()),
        f"site.yaml 的 map_id 为非空字符串：{map_id!r}",
    )
    checker.check(
        map_id == site_dir.name,
        f"map_id 与所在目录名一致：{map_id!r} == {site_dir.name!r}",
    )

    bounds = site.get("bounds")
    bounds_ok = isinstance(bounds, dict)
    checker.check(bounds_ok, "site.yaml 含 bounds 映射")
    if bounds_ok:
        for field in ("xmin", "xmax", "ymin", "ymax"):
            checker.check(
                field in bounds and is_finite_number(bounds.get(field)),
                f"bounds.{field} 存在且为有限数值：{bounds.get(field)!r}",
            )
        if all(is_finite_number(bounds.get(f)) for f in ("xmin", "xmax", "ymin", "ymax")):
            checker.check(bounds["xmin"] < bounds["xmax"],
                          f"边界顺序 xmin < xmax：{bounds['xmin']} < {bounds['xmax']}")
            checker.check(bounds["ymin"] < bounds["ymax"],
                          f"边界顺序 ymin < ymax：{bounds['ymin']} < {bounds['ymax']}")

    device = site.get("device")
    checker.check(isinstance(device, dict), "site.yaml 含 device 映射")
    if isinstance(device, dict):
        for field in ("x", "y"):
            checker.check(
                field in device and is_finite_number(device.get(field)),
                f"device.{field} 存在且为有限数值：{device.get(field)!r}",
            )

    # ---- waypoints.yaml：参考系、单点列表、必填字段 ----
    checker.check(
        waypoints.get("frame") == "map",
        f"waypoints.yaml 的 frame 为 'map'：{waypoints.get('frame')!r}",
    )
    points = waypoints.get("points")
    points_ok = isinstance(points, list) and len(points) == 1
    checker.check(points_ok, "points 为只含一个点的列表")
    if not points_ok:
        print("结论：FAIL（points 结构不合法）")
        return False

    point = points[0]
    if not checker.check(isinstance(point, dict), "points[0] 为映射"):
        print("结论：FAIL（点位结构不合法）")
        return False

    for field in REQUIRED_POINT_FIELDS:
        checker.check(field in point, f"点位含必填字段 {field}")

    if "name" in point:
        checker.check(
            isinstance(point["name"], str) and bool(point["name"].strip()),
            f"点位 name 为非空字符串：{point['name']!r}",
        )
    for field in ("x", "y", "yaw"):
        if field in point:
            checker.check(
                is_finite_number(point[field]),
                f"点位 {field} 为有限数值：{point[field]!r}",
            )

    # ---- 位置范围：从 site.yaml 读取边界，闭区间判断 ----
    if (
        isinstance(bounds, dict)
        and all(is_finite_number(bounds.get(f)) for f in ("xmin", "xmax", "ymin", "ymax"))
        and is_finite_number(point.get("x"))
        and is_finite_number(point.get("y"))
    ):
        x, y = float(point["x"]), float(point["y"])
        checker.check(
            bounds["xmin"] <= x <= bounds["xmax"],
            f"点位 x 在闭区间 [{bounds['xmin']}, {bounds['xmax']}] 内：x={x}",
        )
        checker.check(
            bounds["ymin"] <= y <= bounds["ymax"],
            f"点位 y 在闭区间 [{bounds['ymin']}, {bounds['ymax']}] 内：y={y}",
        )
    else:
        checker.check(False, "点位范围检查可执行（边界与 x、y 均须为有限数值）")

    print(f"结论：{'PASS（格式与停车范围均合法）' if checker.passed else 'FAIL（见上方 FAIL 项）'}")
    return checker.passed


def main() -> int:
    parser = argparse.ArgumentParser(description="校验同一场地目录下的 site.yaml 与 waypoints.yaml")
    parser.add_argument("site_dir", type=Path, help="以 map_id 命名的场地目录")
    args = parser.parse_args()
    return 0 if validate(args.site_dir) else 1


if __name__ == "__main__":
    raise SystemExit(main())
