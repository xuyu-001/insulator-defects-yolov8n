# M3 替换为 WIoU v3 的实现说明

更新时间：2026-11-13

## 替换原因

最新同批次实验中，Focal-EIoU 的 mAP50 为 0.87080，mAP50-95 为 0.66311，分别低于原生 YOLOv8n 的 0.88141 和 0.66560。Recall 只提高 0.00602，同时 Precision 下降 0.03846。该结果不支持继续把 Focal-EIoU 作为 M3。

新 M3 采用 Wise-IoU v3。它使用动态非单调聚焦机制，根据当前批次普通框、低质量异常框和高质量框的相对损失分配梯度增益。与 Focal-EIoU 的静态聚焦方式相比，WIoU v3 对训练过程中锚框质量的分布变化更敏感。

## 实现范围

- 训练参数新增 `--box-iou wiou_v3`。
- 网络结构、检测头、DFL 和分类损失均不改变。
- 推理参数量、GFLOPs 和部署图均不改变。
- 距离注意力项停止梯度，避免注意力图自身产生有害梯度。
- 聚焦因子由当前前景框的平均 IoU 损失归一化。
- WIoU 参数采用论文消融中的 alpha=1.9、delta=3.0。

## 代码位置

- 损失实现：`修改附件/ultralytics-yolov8/ultralytics/utils/loss.py`
- 训练参数：`修改附件/ultralytics-yolov8/scripts/train_aerial_small.py`
- 自动筛选：`修改附件/ultralytics-yolov8/scripts/run_round10_wiou.py`
- 单元测试：`修改附件/ultralytics-yolov8/tests/test_aerial_small_object.py`

## 验证

已执行：

- Python 编译检查。
- M3 与 Full 配置前向和损失反传。
- WIoU v3 损失有限性与非负性检查。
- 参数梯度有限性检查。
- `git diff --check`。

## 训练与筛选

```bash
cd /root/autodl-tmp/uvinsdet
bash train_m3_wiou.sh
```

脚本先运行 seed 0。若 mAP50-95 增益达到 0.005 且 mAP50 下降不超过 0.002，或 mAP50 增益达到 0.005 且 mAP50-95 下降不超过 0.002，才自动运行 seed 1 和 seed 2。三种子平均增益至少为 0.003，且至少两个种子高于原生，才确认 M3。

## 学术依据

Tong, Z., Chen, Y., Xu, Z., & Yu, R. Wise-IoU: Bounding Box Regression Loss with Dynamic Focusing Mechanism. arXiv:2301.10051. https://arxiv.org/abs/2301.10051

文献扫描中 WIoU 还出现于 CDDCR-YOLOv8、DFW-YOLO 及多种航拍小目标检测方案。该依据支持将 WIoU v3 作为下一候选，不构成其在本数据集必然提升的结论。
