# 训练与 IDE 启动说明

## 目录与数据位置

项目根目录：`C:\Users\Administrator\Documents\ChatGPT\yolov8`

- 数据集：`datasets/UVInsDet/data/`（图片在 `images/`，YOLO 标签在 `labels/`）
- 单类训练配置：`datasets/UVInsDet/data/data_insulator.yaml`（类别 `0=insulator`）
- YOLOv8 源码：`ultralytics/`（GitHub 克隆的完整仓库，后续改模块在这里改）
- 预训练权重：`weights/yolov8n.pt`
- 训练脚本：`scripts/train_baseline.py`
- 训练结果：`runs/uvinsdet-baseline/`

训练标签目录已整理为单类 `labels/`，二分类标签备份在 `labels_2class/`。本次基线使用单类，398 张训练图、193 张验证图全部载入，无损坏标签。

## Python 环境

项目有两个虚拟环境：

- `.venv`：CPU 版 PyTorch 2.15，可直接跑 Ultralytics 训练（当前推荐）。
- `.venv-amd`：DirectML 版 PyTorch 2.4，本机 RX 6750 GRE 已验证 GPU 前向推理和混合训练步骤，但普通 `YOLO.train()` 高层入口尚未适配，先不要用它跑常规训练。

在 IDE 里把 Python 解释器指向 `.venv\Scripts\python.exe`。

## 用 IDE 启动

### PyCharm

1. File → Open，选择项目根目录 `C:\Users\Administrator\Documents\ChatGPT\yolov8`。
2. Settings → Project → Python Interpreter → Add Interpreter → Existing，选择 `.venv\Scripts\python.exe`。
3. 打开 `scripts/train_baseline.py`，在文件里右键 Run，或右上角运行按钮。
4. 完整训练前把 `--epochs` 改成 `100`（默认就是 100），快速试跑用 `3`。

### VS Code

1. File → Open Folder，选择项目根目录。
2. 安装 Python 扩展。
3. 右下角或 Ctrl+Shift+P → Python: Select Interpreter，选择 `.venv` 里的解释器。
4. 打开 `scripts/train_baseline.py`，点击右上角 Run。

也可以在集成终端里直接运行：

```powershell
# 快速验证（约 4 分钟）
.\.venv\Scripts\python.exe .\scripts\train_baseline.py --epochs 3 --exist-ok

# 完整基线（约 2~2.5 小时，CPU）
.\.venv\Scripts\python.exe .\scripts\train_baseline.py --epochs 100
```

## 训练参数说明

`scripts/train_baseline.py` 支持的主要参数：

| 参数 | 默认值 | 含义 |
| --- | --- | --- |
| `--model` | `weights/yolov8n.pt` | 预训练权重 |
| `--data` | 单类 `data_insulator.yaml` | 数据集配置 |
| `--epochs` | 100 | 训练轮数 |
| `--imgsz` | 640 | 输入尺寸 |
| `--batch` | 8 | 批大小 |
| `--device` | cpu | 设备 |
| `--name` | uvinsdet-baseline | 结果目录名 |

完整基线建议先用 `yolov8n` 得到基础结果，再试 `yolov8s` 对比。

## 本次基线结果

3 个 epoch 的快速验证（非最终结果）：

- mAP50：0.641
- mAP50-95：0.370
- Precision：0.691，Recall：0.597
- CPU 推理：约 19.9 ms/图

产物在 `runs/uvinsdet-baseline/`：

- `weights/best.pt`、`weights/last.pt`：模型权重
- `results.png`：训练 loss 和指标曲线
- `BoxPR_curve.png`：PR 曲线
- `confusion_matrix.png`：混淆矩阵
- `val_batch*_pred.jpg`：验证集预测可视化
- `results.csv`：每轮指标

这是只训 3 轮的验证结果，用于确认流程和速度；论文里报告的基线要用完整 `--epochs` 训练后的结果，并固定随机种子和记录精确的训练参数。

## AutoDL 云端 GPU 完整基线结果

已在 AutoDL 实例（RTX 2080 Ti 11GB，PyTorch 2.8.0+cu128，Ultralytics 8.4.211）完成单类 `insulator` 的完整基线训练。

训练参数：`yolov8n.pt` 预训练权重，100 epoch，imgsz 640，batch 16，device 0，seed 0。

最终验证指标：

- Precision：0.897
- Recall：0.807
- mAP50：0.881
- mAP50-95：0.665
- 训练耗时：约 213 秒（3.5 分钟）
- GPU 推理：约 1.7 ms/图

结果目录：`runs/uvinsdet-baseline-gpu/`，含 `weights/best.pt`、`results.csv`、训练曲线和验证集预测图。这是正式的原始 YOLOv8 基线，后续改进模块的对比实验都以它为基准。

复现命令（在 AutoDL 实例 `/root/autodl-tmp/uvinsdet/` 下）：

```bash
python -c "from ultralytics import YOLO; m=YOLO('yolov8n.pt'); m.train(data='data.yaml', epochs=100, imgsz=640, batch=16, device=0, workers=8, project='runs', name='uvinsdet-baseline', seed=0)"
```

注意：训练完成后要及时把结果下载到本地，然后关机释放 AutoDL 实例，避免继续扣费。云端数据在 `/root/autodl-tmp/uvinsdet/`。
