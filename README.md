# insulator-defects-yolov8n（YOLOv8绝缘子缺陷检测）

巡检图里既有大片破损，也有细窄的闪络痕迹。这个实验保留 YOLOv8n 的三个检测尺度，把卷积预算集中到对缺陷边界更敏感的通道上。在相同 960 输入和训练配方下，训练结构的参数量减少 **30.87%**。两类缺陷对此有不同反应。

**数据**　insulator12 v1　·　**输出**　Damage / flashover　·　**部署权重**　seed 0，已合并双分支

## 一张 960 像素的图经过哪 11 处改动

P3、P4、P5 是逐级变粗的特征图。对 960×960 的输入，它们分别为 120×120、60×60 和 30×30。3×3 卷积能同时看一个位置和八个邻居，1×1 卷积只混合同一位置的通道。项目分两部分决定哪里可以少做空间计算。

| 改动位置 | 原运算 → 当前运算 | 设计取舍 |
|---|---|---|
| P4 → P5 下采样 1 处、P5 C2f 瓶颈 2 处、P5 框与分类塔共 4 处 | 7 个 3×3 → 1×1；原有步长保留 | 减轻粗尺度路径的空间卷积，每个新权重以原 3×3 核九个位置的权重和初始化 |
| P5 C2f 的入口与出口，共 2 处 | 普通 1×1 → 4 组 1×1 | 每个输出通道只连接本组的输入，保留预训练权重的对应分块 |
| P3、P4 的框回归塔入口，各 1 处 | 每层原有 64 个 3×3 输出 → 32 个 3×3 加 32 个 1×1 | 两条分支都读取完整输入，P3 读 64 通道，P4 读 128 通道。把有限的空间卷积留给更依赖邻域的输出 |

以 P3 的一个框回归通道为例。改之前它在每个位置都读取 3×3 邻域。训练前用固定抽取的 **96 张训练图**，同时计算原通道的响应和把核压成 1×1 后的响应。先求两者的绝对差，再用标注框内的平均差减去周边背景的平均差。背景取标注框宽高各扩大至两倍的邻域，并排除所有标注框覆盖的位置。分别在破损、闪络两类内求均值，再对两类等权平均。分数越高，说明压缩使该通道在目标上的响应改变得越多。每层保留得分最高的 32 个通道，其余 32 个改用点卷积。通道顺序在训练前确定，下一层权重同步换序。[P5 逐层替换](p5_lightconv.py) · [通道评分](spatial_calibration.py) · [双分支与换序](spatial_operator.py) · [实际通道编号](config/channels.json)

训练结构有 **2,169,542** 个参数，对照为 **3,138,246**。部署时把 1×1 系数填在 3×3 核中心，其余八个位置置零，同时按相同顺序拼接批归一化参数。仓库随附的合并权重有 **2,218,694** 个参数，可由标准 Ultralytics 加载。训练结构在 960 输入上的 Conv2d 乘加量为 8.538 GMAC/图，对照为 9.719。归档另一次 RTX 4090、FP16、batch 1 的配对测速从已解码图像计到 CPU 检测框，两者分别为 87.87 和 88.75 FPS。这次测量中，减少计算量没有换来更高吞吐。[部署合并](merge_box_branches.py)

## 同配方对照 · 哪类缺陷受益

两组都从同一份 COCO 初始化开始，以 960 输入、batch 16、相同增强和损失训练 100 轮。配方固定自先前的 trial-009，采用 Adam、初始学习率 0.00081481、EIoU 框损失、按类别频次加权的分类损失，同时对高分背景候选加权 0.01 的排序约束。MixUp / CutMix 概率为 0.294046 / 0.028005。三种子实验比较的是 11 处卷积合起来的效果。[精确配方](config/recipe.json) · [训练损失](training_loss.py)

在 160 张验证图上按自定义 **mAP50–100** 选检查点，再用 batch 1、FP16 复评。这个指标等权平均 0.50～1.00 共 11 档 IoU，最后一档要求边界坐标完全一致。常用的 mAP50–95 只取前 10 档。

| 结构 | seed 0 | seed 1 | seed 2 | 平均 mAP50–100 ± 样本标准差 | 平均 mAP50–95 |
|---|---:|---:|---:|---:|---:|
| 原卷积 | 0.44245 | 0.44482 | 0.45676 | 0.44801 ± 0.00767 | 0.49281 |
| LightConv960 | 0.45651 | 0.44969 | 0.44492 | 0.45038 ± 0.00583 | 0.49541 |

破损类的平均 AP50–100 为 **0.52159 → 0.53072**，闪络类为 **0.37443 → 0.37003**。整体均值高 0.24 个百分点，seed 2 则低 1.18 个百分点。最明确的变化是参数减少，现有结果也提示保留细长闪络边界是后续实验值得关注的问题。[六次验证与配对差](results/validation.json) · [IoU 1.00 的匹配规则](map100.py)

## 随附权重在测试集上的表现

insulator12 v1 的原始划分为 1,280 张训练、160 张验证、160 张测试。用**合并后的 seed 0 权重**在全部测试图上独立运行，测试集包含 110 个破损框和 262 个闪络框。CPU、FP32、batch 1、960×960 方形输入，关闭 TTA。这里是一份权重的测试成绩，上表则是两个结构各三次的验证成绩。[数据来源与署名 · CC BY 4.0](https://universe.roboflow.com/afshin-eg77l/insulator12/dataset/1)

| 评价对象 | Precision | Recall | mAP50 | mAP50–95 | mAP50–100 |
|---|---:|---:|---:|---:|---:|
| 两类，seed 0 | 0.90594 | 0.89712 | 0.92020 | 0.50021 | 0.45474 |

测试集上破损 AP50–95 为 **0.59248**，闪络为 **0.40794**。归档中另有旧版 M2@960 的三种子测试均值 0.48313，该版使用原 YOLOv8n 卷积、不同训练配方与权重，不能用来估计此处 11 项改动的贡献。[当前权重完整测试记录](results/test.json) · [文件校验值](weights.sha256)

## 推理、复评与训练

在仓库根目录安装依赖。一张图片即可运行检测。复评或训练时下载 insulator12 v1 的 YOLO 格式，按 `images/{train,val,test}` 和 `labels/{train,val,test}` 排列，把 `data.example.yaml` 的 `path` 改为数据根目录的绝对路径。

```bash
python -m pip install -r requirements.txt
yolo predict model=weights/lightconv960-seed0-merged.pt source=photo.jpg imgsz=960 device=cpu save_txt=True save_conf=True
python evaluate.py --data data.example.yaml --split test --device cpu
```

重新训练时准备官方 COCO 初始化权重 `yolov8n.pt`，训练入口会核对其 SHA-256。发布版针对固定配方提取了训练所需的结构和损失，通道清单已随附。若要从头核查通道排序，可用第一条命令得到 `channels.json`，与仓库内清单比较。本次以 CPU 重算 96 张训练图，P3、P4 各 32 个编号均与清单一致。训练完成后合并该次运行保存的最佳权重即可部署。

```bash
python spatial_calibration.py --data-root datasets/insulator12 --weights yolov8n.pt --out runs/ranking --images 96 --device cuda:0
python train.py --data data.example.yaml --weights yolov8n.pt --seed 0 --device 0
python merge_box_branches.py runs/lightconv/seed0/weights/best.pt runs/lightconv-seed0-merged.pt
```

训练种子依次取 0、1、2。完整的 100 轮对照取自原训练归档。公开入口另用小批数据跑通了训练、合并与评估，随附部署权重的测试指标用公开入口复核。[训练入口](train.py) · [评估入口](evaluate.py) · [Ultralytics](https://github.com/ultralytics/ultralytics)

---

**分享缘起**　这份小实验主要由 AI 完成代码编写、实验运行和结果整理。出于个人兴趣把通道选择的做法和两类缺陷各自的结果留下来，给做相近课程或毕业设计的人一个可复核的例子。

## 发布下载

当前整理版提供完整代码包、仓库内随附的模型与结果，以及 SHA256 校验文件。

- [GitHub Releases](https://github.com/xuyu-001/insulator-defects-yolov8n/releases)
- [自建 Git Releases](https://git.xuyu001.work/xuyu/insulator-defects-yolov8n/releases)

旧项目的发行版保存在以 `archive/` 开头的标签中；其代码和指标对应旧版本。
