# Week4 巡检点位与导航目标预览（终稿）

- 团队：组四
- 姓名：刘伊晨
- 项目：项目 4 · 基于小车的定点巡检与拍照
- 地图标识（`map_id`）：`map_parking_a`
- 参考系：`map`，位置单位为米，`yaw` 以度记录

## 1. 任务目标

本周完成三件事：第一，自绘停车区并根据设备方向生成一个巡检点；第二，分别检查点位文件的格式错误和与当前场地有关的越界错误；第三，把通过校验的点输出为可读回的目标位姿，并用图和角度复核车头朝向，供下周判断到达时使用。

坐标约定为：`map` 平面中 0° 指向 `+x`，逆时针为正。相机朝车头安装，因此车头方向应由停车点指向设备。

## 2. 任务 1：地图、朝向与点位配置

### 2.1 场地与点位设计

我选择了一个 6.0 m × 4.0 m 的矩形停车区：

| 项目 | 数值 |
| --- | --- |
| 停车区边界 | `xmin=0.0`，`xmax=6.0`，`ymin=0.0`，`ymax=4.0` |
| 停车点 `inspect_device_01` | `(1.2, 1.0)` m |
| 设备位置 | `(4.2, 2.6)` m |
| 方向向量 | `Δx=3.0` m，`Δy=1.6` m |

`Δx`、`Δy` 均非零，且 `|Δx| ≠ |Δy|`，符合任务书的选点要求。停车点位于停车区内，设备也位于图中标出的位置。

![带标注的停车区俯视图](images/site_top_view.svg)

图中标明了地图标识、原点、`+x`、`+y`、矩形停车区边界及尺寸、停车点、设备位置和车头方向箭头。

### 2.2 方向计算

设备坐标减停车点坐标得到方向向量：

```text
Δx = 4.2 - 1.2 = 3.0 m
Δy = 2.6 - 1.0 = 1.6 m
距离 = sqrt(Δx² + Δy²) = sqrt(3.0² + 1.6²) = 3.4 m
yaw = atan2(Δy, Δx) = atan2(1.6, 3.0)
    = 0.489957326 rad
    = 28.072487°
```

`atan2(Δy, Δx)` 同时利用两个分量的符号判断象限。本题 `Δx`、`Δy` 均为正，方向位于第一象限，箭头指向右上方，与图中结果一致。完整计算记录见 `results/direction_calculation.md`。

### 2.3 配置文件

两个配置文件放在以地图标识命名的同一目录 `map_parking_a/` 下。

`map_parking_a/site.yaml`：

```yaml
map_id: map_parking_a
bounds:
  xmin: 0.0
  xmax: 6.0
  ymin: 0.0
  ymax: 4.0
device:
  x: 4.2
  y: 2.6
```

`map_parking_a/waypoints.yaml`：

```yaml
frame: map
points:
- name: inspect_device_01
  x: 1.2
  y: 1.0
  yaw: 28.072487
```

生成代码为 `code/generate_waypoints.py`。它用 Python 3 的 `math.atan2` 计算朝向，生成上述两份配置、方向计算记录和俯视图。

## 3. 任务 2：检查格式和停车范围

### 3.1 校验方法

校验程序为 `code/validate_waypoints.py`。它使用 `yaml.safe_load` 读取同一场地目录下的 `site.yaml` 与 `waypoints.yaml`，逐项检查：

1. 两份文件存在，顶层均为映射，YAML 能被 `safe_load` 读取；
2. `map_id` 为非空字符串，并与所在目录名一致；
3. `bounds` 含 `xmin`、`xmax`、`ymin`、`ymax`，均为有限数值，且 `xmin < xmax`、`ymin < ymax`；
4. `device` 含有限数值的 `x`、`y`；
5. `frame` 为 `map`，`points` 为只含一个点的列表；
6. 点位含必填字段 `name`、`x`、`y`、`yaw`，`name` 非空，`x`、`y`、`yaw` 为有限数值；
7. 停车范围从 `site.yaml` 的 `bounds` 读取，点位坐标按闭区间判断，即 `xmin ≤ x ≤ xmax`、`ymin ≤ y ≤ ymax`。

有限数值用 `math.isfinite` 判断，并排除布尔值冒充坐标的情况。全部通过时程序退出码为 0，任一项失败时为 1。

### 3.2 原配置与两份错误副本的对比

| 配置 | 人为改动 | 程序判断 | 错误类型与修正办法 |
| --- | --- | --- | --- |
| 原配置 `map_parking_a/` | 无 | 全部 PASS，退出码 0 | 格式与停车范围均合法，保留为合法原件 |
| 错误副本 1 `error_cases/missing_yaw/map_parking_a/` | 删除 `yaw` 字段 | `FAIL 点位含必填字段 yaw`，退出码 1 | 格式错误；坐标仍在区内。补回 `yaw: 28.072487` |
| 错误副本 2 `error_cases/out_of_bounds/map_parking_a/` | 把 `x` 改为 `6.8` | `FAIL 点位 x 在闭区间 [0.0, 6.0] 内：x=6.8`，退出码 1 | 与当前场地有关的越界错误；字段格式完整。把 `x` 改回 `[0.0, 6.0]` 内，并按新位置重新计算 `yaw` |

这组对比说明：字段缺失与坐标越界是两类不同的错误。前者与具体场地无关，后者必须结合当前场地的 `bounds` 才能判断。逐项输出见 `results/validation_record.md`。

## 4. 任务 3：输出并反查目标位姿

### 4.1 目标文件

对通过校验的点，`code/export_goal_preview.py` 输出 `results/goal_preview.json`。顶层字段为 `name`、`frame_id`、`position`、`orientation`；位置含 `x`、`y`、`z`，其中 `z=0`；姿态含 `x`、`y`、`z`、`w`。

纯偏航角为 `θ = 28.072487° = 0.489957326 rad`（按配置中保留 6 位小数的 `yaw` 换算时有极小舍入）。纯偏航四元数按 `(x, y, z, w)` 写作 `(0, 0, sin(θ/2), cos(θ/2))`，因此：

```json
{
  "name": "inspect_device_01",
  "frame_id": "map",
  "position": {
    "x": 1.2,
    "y": 1.0,
    "z": 0.0
  },
  "orientation": {
    "x": 0.0,
    "y": 0.0,
    "z": 0.24253562557940764,
    "w": 0.9701425000095633
  }
}
```

### 4.2 读回与方向对照

程序从磁盘重新读回 JSON，用 `2 × atan2(z, w)` 还原纯偏航，再转成度，并把角差按整圈折算到 `[-180°, 180°)` 后与设备方向比较。容差取 `0.01°`。

| 检查项 | 结果 |
| --- | --- |
| 四元数模长 | `1.000000000` |
| 设备方向 `atan2(1.6, 3.0)` | `28.072487°` |
| 正确目标读回方向 | `28.072487°` |
| 正确目标角差 | `0.000000°`，PASS |
| 错误副本读回方向 | `68.072487°` |
| 错误副本角差 | `+40.000000°`，已检出偏向 |

错误副本保存在 `results/goal_preview_wrong_yaw.json`：它的位置与正确目标相同、仍在停车区内，但朝向人为增加了 40°。复核能够发现这一偏向，说明只检查位置合法并不足够，还必须检查朝向。最终保留 `results/goal_preview.json` 作为正确目标。

![目标位姿读回与方向对照图](images/goal_readback.svg)

绿色实线为正确车头方向，与停车点指向设备的方向重合；红色虚线为错误副本方向，明显偏离设备。详细读回记录见 `results/readback_record.md`。

## 5. 一处调整及复测结果

调整内容：把 `waypoints.yaml` 中的 `yaw` 从粗略的 `28°` 改为保留 6 位小数的 `28.072487°`。

调整理由：`28°` 虽然看起来简洁，但与 `atan2(1.6, 3.0)` 的真实结果相差约 `0.072487°`，会给下周的到达与朝向判断留下系统偏差。保留足够小数位可以让配置、目标四元数和读回角度互相一致。

| 阶段 | `yaw` | 四元数 `(z, w)` | 读回角差 |
| --- | --- | --- | --- |
| 调整前 | `28.000000°` | `(0.241922, 0.970296)` | `-0.072487°` |
| 调整后 | `28.072487°` | `(0.242536, 0.970143)` | `0.000000°`（显示到 6 位小数） |

复测时重新运行生成、校验和导出程序：原配置校验全部 PASS，正确目标读回角差在 `0.01°` 容差内，错误副本的 `+40°` 偏向仍能被检出。

## 6. 运行方法

环境需要 Python 3，以及 PyYAML 和 Matplotlib：

```bash
pip install pyyaml matplotlib
```

在 `Week4/` 目录下，一键复现全部结果：

```bash
python3 code/run_all.py
```

也可以分步运行：

```bash
python3 code/generate_waypoints.py
python3 code/validate_waypoints.py map_parking_a
python3 code/validate_waypoints.py error_cases/missing_yaw/map_parking_a
python3 code/validate_waypoints.py error_cases/out_of_bounds/map_parking_a
python3 code/export_goal_preview.py
```

预期结果：原配置校验退出码为 0；两份错误副本各有一项 FAIL、退出码为 1；目标读回中正确目标 PASS，错误副本被检出 `+40°` 偏向。

## 7. 文件清单

```text
week4/
├── README.md
├── 组四_刘伊晨_week4_draft.md
├── 组四_刘伊晨_week4_final.md
├── map_parking_a/
│   ├── site.yaml
│   └── waypoints.yaml
├── code/
│   ├── generate_waypoints.py
│   ├── validate_waypoints.py
│   ├── export_goal_preview.py
│   └── run_all.py
├── images/
│   ├── site_top_view.png
│   ├── site_top_view.svg
│   ├── goal_readback.png
│   └── goal_readback.svg
├── results/
│   ├── direction_calculation.md
│   ├── validation_record.md
│   ├── goal_preview.json
│   ├── goal_preview_wrong_yaw.json
│   └── readback_record.md
└── error_cases/
    ├── missing_yaw/map_parking_a/
    │   ├── site.yaml
    │   └── waypoints.yaml
    └── out_of_bounds/map_parking_a/
        ├── site.yaml
        └── waypoints.yaml
```

## 8. 结论

本周得到一个位于停车区内、朝向设备的巡检点 `inspect_device_01 (1.2, 1.0, 28.072487°)`。校验程序能分别识别必填字段缺失和坐标越界，目标位姿读回后与设备方向一致，位置合法但朝向错误的副本也能被检出。下周使用同一目标前，仍需按任务书重新实测停车点与设备位置，不能直接把本周的自绘坐标当作实车坐标。
