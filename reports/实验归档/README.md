# 单次实验报告索引

R17 至 R20 新增 11 组实验，独立报告目录为 `round17-*` 至 `round20-*`。完整数值与对应路径见 [本轮汇总](../实验管理/三模块新方案R17至R20/结果汇总.csv)。全部 best.pt、last.pt 另存于同名 `实验权重` 目录。M2-only 保留，新增候选未超过 M2；旧索引中的“最终组合”等名称属于历史版本。

| Run | Change | mAP50 | mAP50-95 | Report | Weight |
| --- | --- | ---: | ---: | --- | --- |
| uvinsdet-baseline | YOLOv8n 官方基线 | 0.88141 | 0.6656 | [报告](uvinsdet-baseline/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\uvinsdet-baseline\best.pt` |
| distill-m-seed0 | M1：YOLOv8m 教师蒸馏 + Focal-EIoU | 0.87847 | 0.66954 | [报告](distill-m-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-m-seed0\best.pt` |
| distill-m-seed1 | M1：YOLOv8m 教师蒸馏 + Focal-EIoU | 0.88165 | 0.6747 | [报告](distill-m-seed1/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-m-seed1\best.pt` |
| distill-m-seed2 | M1：YOLOv8m 教师蒸馏 + Focal-EIoU | 0.8837 | 0.67005 | [报告](distill-m-seed2/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-m-seed2\best.pt` |
| teacher-m-seed0 | YOLOv8m 教师模型 | 0.86712 | 0.68419 | [报告](teacher-m-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\teacher-m-seed0\best.pt` |
| distill-focal-both-seed0 | 最终组合：M1 蒸馏 + M2 MixUp/CutMix + M3 Focal-EIoU | 0.89396 | 0.67985 | [报告](distill-focal-both-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-focal-both-seed0\best.pt` |
| distill-focal-both-seed1 | 最终组合：M1 蒸馏 + M2 MixUp/CutMix + M3 Focal-EIoU | 0.88316 | 0.67548 | [报告](distill-focal-both-seed1/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-focal-both-seed1\best.pt` |
| distill-focal-both-seed2 | 最终组合：M1 蒸馏 + M2 MixUp/CutMix + M3 Focal-EIoU | 0.903 | 0.68471 | [报告](distill-focal-both-seed2/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-focal-both-seed2\best.pt` |
| distill-focal-cut-seed0 | M2 候选：CutMix 0.1 | 0.87207 | 0.65998 | [报告](distill-focal-cut-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-focal-cut-seed0\best.pt` |
| distill-focal-mix-seed0 | M2 候选：MixUp 0.1 | 0.89826 | 0.6772 | [报告](distill-focal-mix-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\distill-focal-mix-seed0\best.pt` |
| round3-m1-seed0 | M1：ADown 保留细节下采样 | 0.85441 | 0.63842 | [报告](round3-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round3-m1-seed0\best.pt` |
| round3-m2-seed0 | M2：AlignedFusion 跨尺度对齐融合 | 0.86232 | 0.61853 | [报告](round3-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round3-m2-seed0\best.pt` |
| round3-m3-seed0 | M3：EIoU 回归损失 | 0.8604 | 0.64587 | [报告](round3-m3-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round3-m3-seed0\best.pt` |
| round4-m1-seed0 | M1：C2fCIB 紧凑倒残差特征提取 | 0.85916 | 0.64323 | [报告](round4-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round4-m1-seed0\best.pt` |
| round4-m2-seed0 | M2：C2fPSA 部分自注意力特征提取 | 0.85618 | 0.64561 | [报告](round4-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round4-m2-seed0\best.pt` |
| round4-m3-seed0 | M3：Focal-EIoU 回归损失 | 0.88632 | 0.67595 | [报告](round4-m3-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round4-m3-seed0\best.pt` |
| round4-m3-seed1 | M3：Focal-EIoU 回归损失 | 0.87662 | 0.67545 | [报告](round4-m3-seed1/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round4-m3-seed1\best.pt` |
| round4-m3-seed2 | M3：Focal-EIoU 回归损失 | 0.87625 | 0.66255 | [报告](round4-m3-seed2/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round4-m3-seed2\best.pt` |
| baseline-seed1 | 基线重复实验，用于估计随机种子波动 | 0.87666 | 0.65667 | [报告](baseline-seed1/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\baseline-seed1\best.pt` |
| baseline-seed2 | 基线重复实验，用于估计随机种子波动 | 0.88437 | 0.67148 | [报告](baseline-seed2/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\baseline-seed2\best.pt` |
| round5-m1-seed0 | M1：C2fDSC 深度可分离特征提取 | 0.86509 | 0.62861 | [报告](round5-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round5-m1-seed0\best.pt` |
| round5-m2-seed0 | M2：DySample 内容感知上采样 | 0.86586 | 0.64839 | [报告](round5-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round5-m2-seed0\best.pt` |
| round5-m3-seed0 | M3：Focal-EIoU 重复验证 | 0.87031 | 0.64495 | [报告](round5-m3-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round5-m3-seed0\best.pt` |
| round6-m1-seed0 | M1：ForegroundGuidedDetect 前景引导检测头 | 0.88161 | 0.66413 | [报告](round6-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round6-m1-seed0\best.pt` |
| round6-m2-seed0 | M2：C2fDSC + DySample 组合 | 0.84968 | 0.62591 | [报告](round6-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round6-m2-seed0\best.pt` |
| round6-m3-seed0 | M3：Focal-EIoU 重复验证 | 0.8899 | 0.66935 | [报告](round6-m3-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round6-m3-seed0\best.pt` |
| round6-m3-seed1 | M3：Focal-EIoU 重复验证 | 0.87489 | 0.6654 | [报告](round6-m3-seed1/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round6-m3-seed1\best.pt` |
| round6-m3-seed2 | M3：Focal-EIoU 重复验证 | 0.89087 | 0.66455 | [报告](round6-m3-seed2/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round6-m3-seed2\best.pt` |
| round7-m1-seed0 | M1：ForegroundGuidedDetect 叠加 Focal-EIoU | 0.86246 | 0.64398 | [报告](round7-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round7-m1-seed0\best.pt` |
| round7-m2-seed0 | M2：C2fDSC + DySample 叠加 Focal-EIoU | 0.85087 | 0.61464 | [报告](round7-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round7-m2-seed0\best.pt` |
| round8-m1-seed0 | M1：YOLOv8s 教师蒸馏到 YOLOv8n | 0.87528 | 0.66493 | [报告](round8-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round8-m1-seed0\best.pt` |
| round8-m2-seed0 | M2：SPPF 后接 C2PSA | 0.85497 | 0.60002 | [报告](round8-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round8-m2-seed0\best.pt` |
| teacher-seed0 | YOLOv8s 教师模型 | 0.86549 | 0.67574 | [报告](teacher-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\teacher-seed0\best.pt` |
| round9-m1-seed0 | M1：形状感知标签分配 | 0.88592 | 0.66126 | [报告](round9-m1-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round9-m1-seed0\best.pt` |
| round9-m2-seed0 | M2：P3 竖向条带特征提取 | 0.87468 | 0.64741 | [报告](round9-m2-seed0/实验报告.md) | `C:\Users\Administrator\Documents\ChatGPT\yolov8\实验权重\round9-m2-seed0\best.pt` |
