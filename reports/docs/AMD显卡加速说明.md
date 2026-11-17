# RX 6750 GRE 的 DirectML 实测

2026 年 11 月 11 日，在本机 Windows 与 AMD Radeon RX 6750 GRE 10GB 上完成测试。驱动版本为 32.0.21045.1000。独立环境为项目内 `.venv-amd`，原 `.venv` 继续保留。

## 安装版本

- Python 3.12.14
- torch-directml 0.2.5.dev240914
- PyTorch 2.4.1 与 torchvision 0.19.1（DirectML 发布包要求的版本）
- Ultralytics 8.4.210
- NumPy 1.26.4、OpenCV 4.11.0.86

DirectML 发布包元数据来自 https://pypi.org/project/torch-directml/ ，本次下载的 Windows Python 3.12 wheel 已与 PyPI 提供的 SHA256 核对。其余依赖通过 uv 从官方 PyPI 发行源安装。微软使用说明：https://learn.microsoft.com/en-us/windows/ai/directml/gpu-pytorch-windows 。

## 实测结果

| 检查 | 结果 |
| --- | --- |
| 检测指定的 RX 6750 GRE 适配器 | 通过，设备为 `privateuseone:0` |
| GPU 张量矩阵运算与反向传播 | 通过 |
| YOLOv8n 单类别模型原始前向推理 | 通过，输出与 CPU 参考接近 |
| 完全在 DirectML 上计算 YOLOv8 检测损失 | 失败，`unique(return_counts=True)` 缺失 |
| GPU 网络加 CPU 检测损失的混合训练 | 通过，完成两次反向传播和 SGD 参数更新 |
| 普通 `YOLO.predict(device=dml_device)` 入口 | 失败，预热触发 `Cannot set version_counter for inference tensor` |
| 本项目 `predict_amd.py` 适配入口 | 通过，GPU 网络前向、CPU NMS 与结果图片输出 |
| AMD 环境依赖一致性检查 | 通过 |

原始报告为 `docs/amd-check.json`、`docs/amd-training-check.json`。测试使用随机权重、合成图片和合成框，未训练真实绝缘子模型，也没有获得科研准确率结果。

320×320、batch=1、FP32、单类别 YOLOv8n 的原始前向测试，5 次计时中位数为 CPU 18.611 ms，DirectML 5.484 ms，约 3.4 倍差异。CPU 使用 4 个线程；计时包含输出回传以等待 GPU 完成，不含图片预处理和 NMS。该结果仅说明此次条件下的前向差异，不能当作完整检测 FPS 或训练加速倍数。

混合训练测试为 batch=2、128×128、两次 SGD 更新。第一步 CPU 与混合路径损失分别为 29.3316345 和 29.3316402，首层梯度相对 L2 误差约 0.0000251，参数确实更新。损失计算沿用 Ultralytics 原公式，张量传至 CPU 时保留 autograd；没有更改安装包源码。

## 使用方法

在项目目录下的 PowerShell 中执行：

```powershell
# 显卡、原始前向和未适配损失的诊断；失败项会记入 JSON
.\.venv-amd\Scripts\python.exe .\scripts\check_amd.py

# 检查混合训练路径，失败时返回非零状态码
.\.venv-amd\Scripts\python.exe .\scripts\check_amd_training.py

# 使用自己已经训练好的 YOLOv8 检测权重进行单张图推理
.\.venv-amd\Scripts\python.exe .\scripts\predict_amd.py --model .\weights\best.pt --source .\test.jpg --output .\runs\amd\result.jpg --imgsz 640
```

最后一条命令需要自行提供真实的图片和本地模型文件；本次没有下载预训练权重。`predict_amd.py` 显式选择名称包含 6750 的适配器，不会静默改用另一张卡。仅支持普通矩形框检测，不支持分割、姿态、旋转框或批量视频。

`scripts/directml_support.py` 提供 `enable_cpu_loss(model)`，供后续自定义训练循环调用。当前已验证的是模型级训练步骤，尚未接入普通 `yolo train` 或 `YOLO.train()` 的完整数据加载、验证、日志和检查点流程。不能直接把 `device=0` 当作 AMD 设置；普通 CUDA 设备参数不会自动映射到 DirectML。

## 复现依赖

安装 uv 后，可以使用项目内的便携版本：

```powershell
.\.tools\uv.exe venv .venv-amd --python 3.12
.\.tools\uv.exe pip install --python .\.venv-amd\Scripts\python.exe -r .\requirements-amd-lock.txt --index-url https://pypi.org/simple
.\.tools\uv.exe pip check --python .\.venv-amd\Scripts\python.exe
```

只有不存在 `.venv-amd` 时才运行创建命令。联网需要时沿用自己的代理配置。不要将 AMD 锁定依赖覆盖到原来的 `.venv`。
