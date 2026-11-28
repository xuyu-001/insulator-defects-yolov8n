# 绝缘子表面缺陷 · YOLOv8n M2@960

相同图像上，闪络痕迹往往比破损区域细得多。这个实验保留 YOLOv8n 的结构，把检测输入扩大到 960 像素，配合 MixUp 和 CutMix，分别检查两类缺陷的定位效果。

**模型输出**　Damage / flashover　·　**数据版本**　insulator12 v1　·　**测试重复**　3 个种子

## 哪个改动改善了小缺陷定位

M2 是两种训练增强的组合。MixUp 把两张图及其标签混合，CutMix 把另一张图的局部区域拼入当前图，两者触发概率各为 0.1。第二项改动是把训练和推理边长从 640 提到 960，让细小的闪络痕迹在特征图上覆盖更多位置。[训练入口](train.py#L11)

| 训练设置 | 输入边长 | Batch | 测试 mAP50–95，3 个种子均值 |
|---|---:|---:|---:|
| 原始 YOLOv8n 配方 | 640 | 192 | 0.43468 |
| 加入 M2 | 640 | 192 | 0.42871 |
| M2 配合更大输入 | 960 | 64 | 0.48313 |

在 640 输入下，单加 M2 后均值下降了 0.60 个百分点。采用 960 输入和 batch 64 后，三个种子的得分都高于各自的 M2@640，平均高 **5.44 个百分点**。输入尺度与 batch 同时改变，实验支持的是这组设置的联合效果。

## 先看一次检测

仓库附 seed 0 训练权重。命令从照片读取图像，输出预测框和置信度。将 `photo.jpg` 换成自己的图片。

```bash
python -m pip install -r requirements.txt
yolo predict model=weights/defect-m2-seed0.pt source=photo.jpg imgsz=960 device=cpu save_txt=True save_conf=True
```

## 实验设计

insulator12 v1 含 1,280 张训练图、160 张验证图和 160 张测试图。测试集有 110 个破损框、262 个闪络框。原图为 640×640；放大改变了目标在特征图上的尺度，采集分辨率仍为 640。训练使用 AdamW、初始学习率 0.002、batch 64、60 轮，MixUp 和 CutMix 的概率各为 0.1。[数据来源与原作者署名 · CC BY 4.0](https://universe.roboflow.com/afshin-eg77l/insulator12/dataset/1)

| 测试指标 | 三次均值 | 样本标准差 |
|---|---:|---:|
| Precision | 0.88231 | 0.03818 |
| Recall | 0.86100 | 0.00066 |
| F1 | 0.87125 | 0.01905 |
| mAP50 | 0.90311 | 0.01406 |
| mAP50–95 | 0.48313 | 0.01015 |

在更严格的 mAP50–95 下，破损 AP 为 0.56665，闪络 AP 为 0.39960。若目标是提高闪络定位质量，可以先把尺寸很小的框单独统计。表中均值覆盖 seed 0、1、2，单个权重的成绩见逐种子记录。[测试明细](results/test.json)

## 准备数据并复跑

下载 YOLO 格式数据，保留官方划分。将图像和标签按 `images/{train,val,test}` 和 `labels/{train,val,test}` 整理，把 `data.example.yaml` 的 `path` 改为数据目录的绝对路径。训练入口复刻归档配方，历史训练使用定制 Ultralytics 环境，重新训练的数值会随框架和设备浮动。

```bash
python train.py --data data.example.yaml --seed 0 --device 0
yolo val model=weights/defect-m2-seed0.pt data=data.example.yaml split=test imgsz=960 device=cpu
```

将 `--seed` 分别改为 1、2 可补齐三次训练。第二条默认复核随附权重，也可换成新训练的 `best.pt`。[Ultralytics](https://github.com/ultralytics/ultralytics)

---

**分享缘起**　代码编写、实验运行和结果整理主要由 AI 完成。出于个人兴趣把过程留下来，也希望小目标实验的取舍能给相近选题留一点线索。
