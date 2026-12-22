# Week4 巡检点位与导航目标预览

- 团队：组四
- 姓名：刘伊晨
- 学号：2025040033
- 项目：项目 4 · 基于小车的定点巡检与拍照

本仓库包含 Week4 的输入配置、代码、结果和报告：自绘停车区、巡检点朝向计算、YAML 格式与停车范围校验，以及目标位姿 JSON 的导出与读回复核。

## 报告

- [终稿](组四_刘伊晨2025040033_week4_final.md)
- [草稿](组四_刘伊晨2025040033_week4_draft.md)

## 运行方法

环境需要 Python 3，以及 PyYAML 和 Matplotlib：

```bash
pip install pyyaml matplotlib
python3 code/run_all.py
```

预期结果：原配置校验全部 PASS；缺失 `yaw` 和坐标越界两份错误副本分别被检出；正确目标读回角差为 `0.000000°`，朝向偏 `+40°` 的错误副本被检出。

## 主要文件

- `map_parking_a/site.yaml`、`map_parking_a/waypoints.yaml`：场地与巡检点配置
- `code/`：生成、校验、导出和一键复现代码
- `images/`：停车区俯视图与目标位姿读回对照图
- `results/`：方向计算、逐项检查记录、目标位姿 JSON 和读回记录
- `error_cases/`：必填字段缺失与坐标越界两份错误副本
