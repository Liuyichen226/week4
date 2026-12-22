# 逐项检查记录

校验程序使用 `yaml.safe_load` 读取同一场地目录下的 `site.yaml` 与 `waypoints.yaml`；停车范围从 `site.yaml` 的 `bounds` 读取，点位按闭区间判断。原配置应通过，两份错误副本应分别被检出。

## 原配置（合法原件）

- 检查目录：`map_parking_a`
- 退出码：0（预期 0）
- 判断：格式与停车范围均合法，保留供任务 3 和下周使用。

```text
检查目录：map_parking_a
PASS  文件存在：map_parking_a/site.yaml
PASS  顶层为映射：site.yaml
PASS  YAML 可由 safe_load 读取：site.yaml
PASS  文件存在：map_parking_a/waypoints.yaml
PASS  顶层为映射：waypoints.yaml
PASS  YAML 可由 safe_load 读取：waypoints.yaml
PASS  site.yaml 的 map_id 为非空字符串：'map_parking_a'
PASS  map_id 与所在目录名一致：'map_parking_a' == 'map_parking_a'
PASS  site.yaml 含 bounds 映射
PASS  bounds.xmin 存在且为有限数值：0.0
PASS  bounds.xmax 存在且为有限数值：6.0
PASS  bounds.ymin 存在且为有限数值：0.0
PASS  bounds.ymax 存在且为有限数值：4.0
PASS  边界顺序 xmin < xmax：0.0 < 6.0
PASS  边界顺序 ymin < ymax：0.0 < 4.0
PASS  site.yaml 含 device 映射
PASS  device.x 存在且为有限数值：4.2
PASS  device.y 存在且为有限数值：2.6
PASS  waypoints.yaml 的 frame 为 'map'：'map'
PASS  points 为只含一个点的列表
PASS  points[0] 为映射
PASS  点位含必填字段 name
PASS  点位含必填字段 x
PASS  点位含必填字段 y
PASS  点位含必填字段 yaw
PASS  点位 name 为非空字符串：'inspect_device_01'
PASS  点位 x 为有限数值：1.2
PASS  点位 y 为有限数值：1.0
PASS  点位 yaw 为有限数值：28.072487
PASS  点位 x 在闭区间 [0.0, 6.0] 内：x=1.2
PASS  点位 y 在闭区间 [0.0, 4.0] 内：y=1.0
结论：PASS（格式与停车范围均合法）
```

## 错误副本 1：必填字段缺失

- 检查目录：`error_cases/missing_yaw/map_parking_a`
- 退出码：1（预期 1）
- 判断：具体错误：points[0] 缺少 yaw，属于格式错误；坐标本身仍在停车区内。修正办法：补回以度记录的 yaw: 28.072487。

```text
检查目录：error_cases/missing_yaw/map_parking_a
PASS  文件存在：error_cases/missing_yaw/map_parking_a/site.yaml
PASS  顶层为映射：site.yaml
PASS  YAML 可由 safe_load 读取：site.yaml
PASS  文件存在：error_cases/missing_yaw/map_parking_a/waypoints.yaml
PASS  顶层为映射：waypoints.yaml
PASS  YAML 可由 safe_load 读取：waypoints.yaml
PASS  site.yaml 的 map_id 为非空字符串：'map_parking_a'
PASS  map_id 与所在目录名一致：'map_parking_a' == 'map_parking_a'
PASS  site.yaml 含 bounds 映射
PASS  bounds.xmin 存在且为有限数值：0.0
PASS  bounds.xmax 存在且为有限数值：6.0
PASS  bounds.ymin 存在且为有限数值：0.0
PASS  bounds.ymax 存在且为有限数值：4.0
PASS  边界顺序 xmin < xmax：0.0 < 6.0
PASS  边界顺序 ymin < ymax：0.0 < 4.0
PASS  site.yaml 含 device 映射
PASS  device.x 存在且为有限数值：4.2
PASS  device.y 存在且为有限数值：2.6
PASS  waypoints.yaml 的 frame 为 'map'：'map'
PASS  points 为只含一个点的列表
PASS  points[0] 为映射
PASS  点位含必填字段 name
PASS  点位含必填字段 x
PASS  点位含必填字段 y
FAIL  点位含必填字段 yaw
PASS  点位 name 为非空字符串：'inspect_device_01'
PASS  点位 x 为有限数值：1.2
PASS  点位 y 为有限数值：1.0
PASS  点位 x 在闭区间 [0.0, 6.0] 内：x=1.2
PASS  点位 y 在闭区间 [0.0, 4.0] 内：y=1.0
结论：FAIL（见上方 FAIL 项）
```

## 错误副本 2：坐标越界

- 检查目录：`error_cases/out_of_bounds/map_parking_a`
- 退出码：1（预期 1）
- 判断：具体错误：x=6.8 超过 site.yaml 中 xmax=6.0，属于与当前场地有关的越界错误；字段格式本身完整。修正办法：把 x 改回闭区间 [0.0, 6.0] 内，例如恢复原值 x=1.2，并按新位置重新计算 yaw。

```text
检查目录：error_cases/out_of_bounds/map_parking_a
PASS  文件存在：error_cases/out_of_bounds/map_parking_a/site.yaml
PASS  顶层为映射：site.yaml
PASS  YAML 可由 safe_load 读取：site.yaml
PASS  文件存在：error_cases/out_of_bounds/map_parking_a/waypoints.yaml
PASS  顶层为映射：waypoints.yaml
PASS  YAML 可由 safe_load 读取：waypoints.yaml
PASS  site.yaml 的 map_id 为非空字符串：'map_parking_a'
PASS  map_id 与所在目录名一致：'map_parking_a' == 'map_parking_a'
PASS  site.yaml 含 bounds 映射
PASS  bounds.xmin 存在且为有限数值：0.0
PASS  bounds.xmax 存在且为有限数值：6.0
PASS  bounds.ymin 存在且为有限数值：0.0
PASS  bounds.ymax 存在且为有限数值：4.0
PASS  边界顺序 xmin < xmax：0.0 < 6.0
PASS  边界顺序 ymin < ymax：0.0 < 4.0
PASS  site.yaml 含 device 映射
PASS  device.x 存在且为有限数值：4.2
PASS  device.y 存在且为有限数值：2.6
PASS  waypoints.yaml 的 frame 为 'map'：'map'
PASS  points 为只含一个点的列表
PASS  points[0] 为映射
PASS  点位含必填字段 name
PASS  点位含必填字段 x
PASS  点位含必填字段 y
PASS  点位含必填字段 yaw
PASS  点位 name 为非空字符串：'inspect_device_01'
PASS  点位 x 为有限数值：6.8
PASS  点位 y 为有限数值：1.0
PASS  点位 yaw 为有限数值：28.072487
FAIL  点位 x 在闭区间 [0.0, 6.0] 内：x=6.8
PASS  点位 y 在闭区间 [0.0, 4.0] 内：y=1.0
结论：FAIL（见上方 FAIL 项）
```
