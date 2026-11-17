# YOLOv8 改进实验管理

## 目标

在 UVInsDet 单类绝缘子检测任务上持续筛选，直到得到相对 YOLOv8n 基线稳定有效的 M1、M2、M3，并完成组合验证。

## 固定实验条件

- 数据：UVInsDet，398 训练，193 验证。
- 基线：YOLOv8n，100 epoch，640×640，batch 16，seed 0，AMP，AdamW。
- 主指标：mAP50-95、mAP50、Recall、Precision。
- 效率：Params、GFLOPs、RTX 2080 Ti 单图中位延迟。
- 每轮实验保存 `results.csv`、`args.yaml`、曲线、日志、`best.pt` 和 `last.pt`。

## 筛选规则

### 初筛

- 单模块 mAP50-95 至少比基线高 0.005，且 mAP50 不得下降超过 0.002；或
- mAP50 至少高 0.005，mAP50-95 不得下降超过 0.002。

### 稳定确认

- 候选至少使用 3 个随机种子。
- 三个种子的平均 mAP50-95 相对基线至少提高 0.003。
- 至少 2/3 个种子为正增益。
- 完整组合不得低于基线，Params ≤ 1.25×，延迟 ≤ 1.20×。

### 淘汰

- 单次初筛明显低于基线。
- 只提升 Precision 或只提升 Recall，但 mAP50-95 明显下降。
- 依赖测试集反复调参。
- CPU 或 GPU 延迟超出部署约束且无相应精度收益。

## 目录约定

- `实验登记.csv`：所有候选和状态。
- `实验规划.md`：当前候选队列和下一轮动作。
- `实验权重/<实验ID>/best.pt`：独立保存的最佳权重。
- `实验归档/<实验ID>/`：配置、指标、日志和说明。
- `docs/experiment-history.md`：按轮次汇总的改因和效果。

## 当前基线

- `EXP-BASE-001`
- mAP50：0.88141
- mAP50-95：0.66560
- Recall：0.80126
- 权重：`runs/uvinsdet-baseline-gpu/weights/best.pt`

## 实验原则

1. 一次只筛一个变量。
2. 单因素有效后才组合。
3. 损失函数筛选优先于复杂结构。
4. 新模块默认只作用于 P3/P4，不贯穿全部 Backbone。
5. 不在同一轮同时改变 Backbone、Neck 和 Head。
