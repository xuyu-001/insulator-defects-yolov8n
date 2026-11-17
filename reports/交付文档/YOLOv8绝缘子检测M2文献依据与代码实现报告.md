# YOLOv8绝缘子检测M2文献依据与代码实现报告

汇报日期 2026年11月13日

## 阶段结论

本阶段在原生 YOLOv8n 的训练数据处理环节启用 MixUp 与 CutMix，二者触发概率均设为 0.1，记为 M2。该方案的文献依据分别为 Zhang 等的 mixup 工作 [1] 与 Yun 等的 CutMix 工作 [2]，直接代码实现来自本项目所用 Ultralytics 框架。当前项目工作是选择、组合并验证这两种增强策略，尚未提出新的 MixUp 或 CutMix 算法。

在 UVInsDet 当前开发评估集、seed=0 的对照中，M2 的 mAP50–95 为 69.321%，比原生模型的 66.560% 高 2.761 个百分点；召回率提高 4.456 个百分点，精确率降低 3.531 个百分点。M2 是目前保留方案中按 mAP50–95 衡量的最佳方案，但这一结果尚未经过多随机种子确认。[本地证据 A1–A4]

## 一 文献依据与选择理由

### 1 MixUp的启发

Zhang 等在《mixup: Beyond Empirical Risk Minimization》中提出，对两份训练样本及其标签进行凸组合，以约束模型在样本之间的预测行为。[1，第 1、2 节] 本项目借鉴其“通过样本混合增加训练变化”的思路，尝试减轻有限绝缘子样本下对固定背景与外观的依赖。这是选型动机，当前实验未单独证明该作用机制。

原论文对分类标签进行线性混合；当前 YOLO 检测实现则混合图像像素，并合并两张图的目标框和类别。因此，应称为采用框架提供的检测版 MixUp，不能写成逐项复现原论文的分类监督方式。[1；本地证据 A5]

### 2 CutMix的启发

Yun 等在《CutMix: Regularization Strategy to Train Strong Classifiers With Localizable Features》中提出，在训练图像之间剪切、粘贴局部区域，并按区域面积混合分类标签。[2] 本项目借鉴其局部区域重组思路，在检测训练中引入另一图像的局部内容及相应目标框，尝试丰富绝缘子与背景的组合。

当前检测实现使用目标框筛选、裁剪与合并，不是将整幅图像的分类标签按面积加权。其粘贴区域还会避开主图已有目标框；这一约束属于现有实现，不能写成本项目新增的目标保护算法。[本地证据 A5]

### 3 与研究目标的关系

论文拟研究航拍场景中小尺寸、背景杂乱及遮挡条件下的绝缘子检测。当前选择训练增强路线，是为了在保持 YOLOv8n 推理结构的条件下探索召回率改善。现阶段使用的数据为变电站巡检 RGB 图像，尚不能凭当前结果确认航拍极小目标或严重遮挡场景的提升。[本地证据 A8–A10]

<!-- pagebreak -->

## 二 M2的实际处理过程

### 1 插入训练流程的位置

增强发生在训练样本进入检测网络之前。当前代码的主要顺序为：Mosaic 与几何变换预处理，随后依次经过 MixUp、CutMix，再进行颜色及翻转等增强，最后整理为网络输入和检测标签。MixUp 与 CutMix 分别进行概率判断，不是每张图都同时执行二者。[本地证据 A5，v8_transforms 与 BaseMixTransform]

### 2 MixUp的实际实现

核心代码摘录如下，三个语句分别来自同一类的不同方法；完整上下文见第 3 页所列文件。

```python
params["r"] = np.random.beta(32.0, 32.0)
labels["img"] = (labels["img"] * r + labels2["img"] * (1 - r)).astype(np.uint8)
labels["cls"] = np.concatenate([labels["cls"], labels2["cls"]], 0)
```

其中，r 是一次增强内部的像素混合权重，来自 Beta(32, 32)；mixup=0.1 是是否触发增强的概率。两者含义不同，不能把 0.1 解释为只混入 10% 的图像像素。代码还使用 Instances.concatenate 合并两张图的目标实例；该路径没有按 r 对每个检测标签的损失额外加权。[本地证据 A5，第 831、846、860、861 行]

### 3 CutMix的实际实现

CutMix 默认使用 beta=1.0，先生成 3 个候选矩形，再检查这些区域是否与主图已有目标框相交。下面的语句只保留与主图目标框无重叠的候选；没有合适区域时跳过本次增强。[本地证据 A5，CutMix.get_params]

```python
idx = np.nonzero(ioa1.sum(axis=1) <= 0)[0]
```

随后，代码从另一张图中选取与粘贴区域有足够覆盖关系的目标，裁剪对应目标框并合并标签。有多边形时使用 0.01 的筛选阈值，否则使用 0.1；这些是相交面积占供体目标框面积的比例阈值，不是两框 IoU 阈值。[本地证据 A5，第 978、1029、1034、1035 行；A11]

因此，当前 CutMix 主要实现局部内容和目标实例重组。它没有主动遮挡主图已有目标，不能直接将 M2 的整体增益解释为“严重遮挡鲁棒性已得到验证”。

### 4 训练末期的增强关闭

该次训练设置 close_mosaic=10。训练器在最后 10 个 epoch 调用数据集的 close_mosaic 方法，同时将 Mosaic、CopyPaste、MixUp、CutMix 的概率置零，再重建增强流水线。这个阶段切换沿用框架机制，不属于本项目新增的第三个算法模块。[本地证据 A3、A6、A7]

<!-- pagebreak -->

## 三 实际调整内容与代码定位

本页路径均相对于代码根目录“修改附件/ultralytics-yolov8/”。行号对应本报告核对时的本地快照；后续编辑后以类名和函数名定位。

| 内容 | 文件与行号 | 实际职责 |
| --- | --- | --- |
| 参数入口与传递 | scripts/train_aerial_small.py 第 66、67、99、100 行 | 接收 --mixup、--cutmix，再交给 model.train |
| 框架默认值 | ultralytics/cfg/default.yaml 第 134、135 行 | 默认 mixup=0、cutmix=0 |
| 增强流水线 | ultralytics/data/augment.py 第 2835、2909、2910 行 | v8_transforms 中依次接入两种增强 |
| 图像混合与标签合并 | ultralytics/data/augment.py 第 784 行起 | MixUp 类；第 831、846、860、861 行是核心操作 |
| 局部粘贴与目标框处理 | ultralytics/data/augment.py 第 886 行起 | CutMix 类；第 968–979、1029–1035 行处理区域和实例 |
| 增强关闭 | ultralytics/data/dataset.py 第 417–427 行 | 将混合增强概率归零；触发时点见 engine/trainer.py 第 512 行 |

### 1 本项目实际调整了什么

对照原生训练与 M2 的 args.yaml，除运行名称和输出目录外，只有 mixup、cutmix 两项从 0.0 变为 0.1；网络配置、CIoU 回归方式及其余已记录训练参数一致。原始批次入口保存在 runs/final-eval-gpu/run.sh，其中第 6 行启动 M2 训练。[本地证据 A2、A3、A12]

```yaml
native: {mixup: 0.0, cutmix: 0.0}
m2:     {mixup: 0.1, cutmix: 0.1}
```

因此，“代码改在哪”需要分两层说明：项目训练脚本提供增强参数入口，实验启动时启用并组合两种增强；具体像素操作与目标框处理调用框架已有的 MixUp、CutMix 类。不能把这两个完整类都表述为本项目原创实现。

### 2 使用时需要区分的命名

当前 M2 采用 --variant baseline 和 yolov8n.yaml，再附加 --mixup 0.1 --cutmix 0.1。训练脚本中的 --variant m2 指向历史结构候选 yolov8-small-m2.yaml，与本报告的 M2 不同。后续修改或复现时应使用上述 baseline 入口，避免误加载旧网络结构。[本地证据 A4]

M2-only 使用标准检测训练路径；仓库中其他候选的前景掩码代码不属于其新增模块。[本地证据 A2–A4]

<!-- pagebreak -->

## 四 已完成的对照实验

### 1 实验设置

使用 UVInsDet 的 398 张训练图像和 193 张开发评估图像，分别含 948 和 467 个实例。该次训练将绝缘子合并为一类；原始数据区分玻璃与瓷质绝缘子。模型为 YOLOv8n，加载 yolov8n.pt，训练 100 个 epoch，输入 640×640，batch=16，seed=0，启用 AMP，GPU 为 RTX 2080 Ti。日志记录 Ultralytics 8.4.211、Python 3.12.3、PyTorch 2.8.0+cu128。[本地证据 A2、A3、A7–A10]

配置中的 optimizer=auto 实际选择 AdamW，日志记录初始学习率 0.002、momentum=0.9；不能把 args.yaml 中被自动策略忽略的 lr0=0.01 当作实际初始学习率。[本地证据 A7]

### 2 检测结果

下表取各模型训练 results.csv 中 mAP50–95 最高 epoch 的指标，原生为第 99 个 epoch，M2 为第 100 个 epoch；与训练结束后重新验证的打印值区分。[本地证据 A1、A13、A14]

| 模型 | Precision | Recall | mAP50 | mAP50–95 |
| --- | --- | --- | --- | --- |
| 原生 YOLOv8n | 90.781% | 80.126% | 88.141% | 66.560% |
| YOLOv8n 加 M2 | 87.250% | 84.582% | 89.594% | 69.321% |
| 变化量 单位为百分点 | −3.531 | +4.456 | +1.453 | +2.761 |

结果支持：当前单种子实验中，M2 提高了整体 mAP 和召回率，同时精确率下降。仅凭这张表不能确定 MixUp 与 CutMix 各自的净贡献，也不能确认增益是否在不同随机种子下稳定出现。

历史上存在 MixUp-only、CutMix-only 的候选记录，但它们同时带有教师蒸馏和 Focal-EIoU，不能直接作为当前原生 YOLOv8n 加 M2 的干净拆分消融。[本地证据 A15、A16]

### 3 模型开销

| 模型 | 参数量 | GFLOPs | 前向中位耗时 |
| --- | --- | --- | --- |
| 原生 YOLOv8n | 3,132,707 | 8.638 | 4.535 ms |
| YOLOv8n 加 M2 | 3,132,707 | 8.638 | 4.729 ms |

采用已保存权重统一测速：RTX 2080 Ti、FP32、batch=1、640×640、模型融合、预热 20 次、测量 100 次。数值仅包含原始网络前向，不包含图像读取、预处理与 NMS。两者网络结构与统计计算量相同，本次微小耗时差不能据此解释为 M2 新增了推理层或证明存在固定速度差。[本地证据 A17]

<!-- pagebreak -->

## 五 创新边界与三个方向的后续深化

### 1 当前可以汇报的研究进展

已完成增强组合、原生对照、开销测量及实验归档。当前可称为“基于 MixUp 与 CutMix 的绝缘子检测训练增强方案”，尚不足以称为原创算法。若导师要求三个网络结构创新，当前拆分不能直接满足要求；若要求三个可独立验证的算法改进，可研究以下方向。

### 2 尚未实现的三个候选方向

| 候选方向 | 具体研究内容 | 拟修改位置 |
| --- | --- | --- |
| 目标保持型 MixUp | 根据训练标注中的目标尺寸及局部对比度，约束混合权重或决定是否跳过，尝试减少细小目标被背景淹没 | augment.py 的 MixUp.get_params 和 apply_image |
| 目标感知局部重组 | 在现有避让主图目标框的基础上，进一步约束供体目标的完整性、尺寸与放置位置；若引入遮挡，应明确可见性规则 | augment.py 的 CutMix.get_params 和 apply_instances |
| 可见性一致监督 | 定义增强后目标可见比例及标签保留规则，必要时将可见性权重传入检测损失；有掩码时同步处理掩码 | augment.py、dataset.py、utils/loss.py，必要时适配标签格式 |

以上为尚未实现的训练与监督方法设计，没有对应的新权重或效果证据。

### 3 验证顺序与当前限制

建议先在固定原生结构下，补齐仅 MixUp、仅 CutMix 的干净对照，明确二者贡献；新设计先逐项相对现有 M2 检验，再测试组合。现有 M2 权重保留，不因改写报告或设计新方案而重复启动训练。

当前官方 test 目录已反复参与模型和 epoch 选择，报告将其称为开发评估集；正式结论需要另设未参与选型的测试集。按原图目标框面积小于 32² 像素计，训练集仅 17 个小目标，开发评估集仅 3 个，无法据此充分评价航拍小目标召回率。当前也缺少严重遮挡子集的独立结果。[本地证据 A8–A10]

### 4 导师汇报表述建议

本阶段借鉴 MixUp 的样本线性混合思路和 CutMix 的局部区域重组思路，在 YOLOv8n 训练输入端启用两种概率为 0.1 的增强策略，保持检测网络结构不变。在当前 UVInsDet 开发评估集的单种子实验中，mAP50–95 提高 2.761 个百分点，召回率提高 4.456 个百分点，同时精确率下降。下一步拟围绕目标保持、局部重组及监督一致性深化方法，并通过独立消融检验各部分的贡献。

<!-- pagebreak -->

## 六 复现入口与归档位置

下面为原有 M2 训练命令的等价路径展开，供核对或后续复现使用。本报告编写过程中没有执行该命令。运行前需进入实际代码目录，并将数据、预训练权重和输出目录改为当前环境路径。

```bash
/root/miniconda3/bin/python -u scripts/train_aerial_small.py \
  --variant baseline \
  --weights /root/autodl-tmp/uvinsdet/yolov8n.pt \
  --data /root/autodl-tmp/uvinsdet/data.yaml \
  --epochs 100 --imgsz 640 --batch 16 \
  --device 0 --workers 8 --seed 0 \
  --box-iou ciou --mixup 0.1 --cutmix 0.1 \
  --project /root/autodl-tmp/uvinsdet/runs-m2-reproduce \
  --name m2-mixcut-reproduce
```

本地当前最佳权重：最终模型/yolov8n-M2-only/best.pt。其 SHA256 为：

```text
31dcc3a5047698de0983a11d1c7735e5d4a42716a624ebaec2912d9605286211
```

原生和 M2 的完整训练参数及逐 epoch 指标位于 runs/final-eval-gpu/native/ 和 runs/final-eval-gpu/m2-mixcut/；原始批次命令为同级 run.sh，训练日志为 train.log。最近一次统一测速位于 runs/three-module-v2-gpu/round19_round20_benchmark.json。文件核对清单另存于实验管理/M2文献与实现说明/核对记录.json，供后续编辑时追溯。

## 参考文献与实现来源

[1] ZHANG H, CISSE M, DAUPHIN Y N, LOPEZ-PAZ D. mixup: Beyond Empirical Risk Minimization[C]. International Conference on Learning Representations, 2018. arXiv:1710.09412。预印本首次提交于 2017 年；本报告参照 2018 年 camera-ready 版本。DOI：10.48550/arXiv.1710.09412。

[2] YUN S, HAN D, OH S J, CHUN S, CHOE J, YOO Y. CutMix: Regularization Strategy to Train Strong Classifiers With Localizable Features[C]. Proceedings of the IEEE/CVF International Conference on Computer Vision, 2019: 6023–6032. arXiv:1905.04899。

[3] Ultralytics. 本项目使用的 ultralytics/data/augment.py、data/dataset.py、cfg/default.yaml 与项目训练脚本。训练日志记录框架版本 8.4.211；具体行为以本地快照和核对记录中的哈希为准。该来源用于追溯实现，不作为原创算法文献。

文献 [1] 核对来源为 arXiv 的摘要及 HTML 正文；文献 [2] 核对来源为 CVF 官方论文页面。文献原理说明用于解释技术依据，不表示原文已证明本项目场景的效果，也不据此补写未经记录的最初选型经过。

编写辅助说明：本报告使用科学写作技能辅助整理证据与结论边界，其工具来源为 Kassis T, Agarwal V, He Y, Patel D, Brueckner A M. Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents, 2026, arXiv:2609.00065，DOI：10.48550/arXiv.2609.00065。该项仅说明编写辅助工具，与 M2 的算法来源无关。
