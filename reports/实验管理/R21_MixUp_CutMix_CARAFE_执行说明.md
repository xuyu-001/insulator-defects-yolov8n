# R21：MixUp、CutMix 与 CARAFE

启动日期：2026-11-13。

## 本轮目的

按用户要求，将原 M2 中的 MixUp 与 CutMix 分别列为两项训练增强，再测试第三项 CARAFE 内容感知上采样。两项增强是否各自有效、CARAFE 是否优于纯 M2，均由实验决定，不能预设肯定提升，也不将两项增强描述成两个网络结构模块。

## 执行安排

历史参照沿用原生 YOLOv8n（AP50–95 66.560%）与纯 M2（69.321%）。不重训纯 M2，不覆盖其权重。

按顺序训练：

1. MixUp 0.1＋CutMix 0.1＋CARAFE。
2. 仅 MixUp 0.1。
3. 仅 CutMix 0.1。
4. 仅 CARAFE。

各组从原始 yolov8n.pt 初始化，沿用纯 M2 保存的训练参数；100 epoch，640 输入，batch 16，seed 0，patience 30，AMP，optimizer=auto，原生 CIoU。数据配置仅更换为内容相同的 data-clean.yaml。训练硬件 RTX 2080 Ti 11 GB。

本批次为单种子探索。若有提升，仍需后续多种子和独立评估确认。

## 第三项实现

只替换原 YOLOv8n 的 model.13：P4 向 P3 融合前的一处最近邻上采样。其余层数、编号、通道和检测头保持原结构，避免因插入层而错位加载预训练权重。

CARAFE 使用通道压缩、内容编码、pixel shuffle、softmax 和局部加权重组；重组核 5×5，编码核 3×3，压缩通道 64，scale 2，group 1。代码为项目使用 PyTorch unfold/einsum 重写，不是作者 CUDA 实现的原样复制。

论文：https://arxiv.org/abs/1905.02188

作者仓库：https://github.com/myownskyW7/CARAFE

实现参考：https://github.com/open-mmlab/mmcv/blob/main/mmcv/ops/carafe.py

基础代码快照：734ba850ccf71ed9250d5140b92ef7680dac2960。

新代码独立工作区：C:/Users/Administrator/.codex/worktrees/mixup-cutmix-carafe/ultralytics-yolov8；分支 experiment/mixup-cutmix-carafe。历史修改附件未覆盖。

## 验证与存档

- 本地及云端 smoke 已通过：直接空间求和与向量化实现逐值一致，最大误差为 0；反向梯度有限；整网前向与输出尺寸通过。
- 每组记录预训练匹配张量及逐值校验，记录新增参数和原始权重 SHA256。
- 云端目录：/root/autodl-tmp/uvinsdet-round21-carafe。
- 后台控制器：code/scripts/run_round21_carafe.py，状态 state.json，逐组日志 logs/，原始结果 runs/，独立权重 weights/。
- 控制器逐组更新 summary.json 和实验报告.md；全部完成后统一测原生、纯 M2 和四组新增模型的 FP32 batch=1 forward 延迟。
- SSH 传输启用 30 秒 keepalive；后台训练独立于交互连接。
- 每组保留 results.csv、args.yaml、best.pt、last.pt、图表和日志；不以重新随机训练覆盖失败结果。

数据边界：UVInsDet 是变电站 RGB 数据，开发评估图像 193 张；仅凭本批总 AP 不能证明航拍小目标或严重遮挡场景的改进。

当前状态以云端 state.json 为准；本说明不提前填写实验成绩。
