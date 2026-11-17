# 紫外绝缘子数据集：UVInsDet

导师提到的“紫外绝缘子数据集、约 600 张图片”对应以下开源数据集。

## 基本身份

- 名称：UVInsDet
- 完整题名：UVInsDet: Visible-Spectrum RGB Images from a Narrow-Angle Ultraviolet Camera for Insulator Detection and Segmentation
- 作者：Alexandra Khalyasmaa, Pavel Matrenin, Irina Iumanova
- 托管：Zenodo
- 版本 DOI：10.5281/zenodo.18197601（版本 1.0.0）
- 概念 DOI：10.5281/zenodo.18197600
- Zenodo 页面：https://zenodo.org/records/18197601

## 数据规模与内容

- 图片数量：591 张（约 600 张）
- 标注实例：1,415 个
- 类别：两类，玻璃绝缘子、瓷绝缘子
- 图像来源：窄角紫外相机的 RGB 通道图像，拍摄于变电站诊断巡检中的高压绝缘子串
- 标注形式：
  - 主标注为 LabelMe 多边形实例分割掩码
  - 同时提供由脚本转换生成的 COCO 派生格式（含检测框 bbox）
- 数据划分：按目录结构分为训练集和测试集

## 许可

Creative Commons Attribution 4.0 International（CC BY 4.0）。使用、修改和再分发需按该许可保留署名。

## 与本课题的关系

该数据集同时提供 COCO 格式检测框标注，因此可以转换为 YOLO 格式，用于“绝缘子目标检测”。虽然主标注是分割掩码，但派生 COCO 标注中的 bbox 可直接作为检测任务的真值框。

需要注意：591 张图的规模偏小，做训练/验证/测试划分时应记录划分方式，并考虑数据增强；正式实验中应避免用同一张图同时出现在训练和测试集。

## 下载

Zenodo 记录页：https://zenodo.org/records/18197601

压缩包已解压到 `datasets/UVInsDet/`，原始目录结构如下：

```text
datasets/UVInsDet/
  data/
    images/
      train/          # 398 张
      test/           # 193 张
    annotations/
      labelme/        # 主标注（多边形分割）
      coco/           # instances_train.json / instances_test.json
    labels/           # 单类 YOLO 检测框（glass + porcelain 合并为 insulator）
    labels_2class/    # 二分类 YOLO 检测框（备份）
    data.yaml         # 二分类配置
    data_insulator.yaml
  metadata/
  tools/
```

## 已完成的格式转换

使用 `scripts/convert_uvinsdet.py` 把 COCO 检测框转换为 YOLO 格式，共 1415 个实例，坐标全部位于 [0,1] 范围，图片与标签文件名一一对应，无丢弃标注。转换报告见 `docs/uvinsdet-yolo-conversion.json`。

转换后的两个版本：

- `data/data_insulator.yaml`：单类，`0=insulator`，把两种材质合并为一个类别（当前训练主配置）。
- `data/data.yaml`：二分类配置，`0=glass`、`1=porcelain`；二分类标签在 `labels_2class/`，需要用二分类时先把 `labels_2class` 改回 `labels`。

两个配置都通过了 Ultralytics `check_det_dataset` 的格式校验。

## 需要和导师确认的两个数据特点

第一，类别严重不平衡。全量统计为 glass 1392 个实例、porcelain 仅 23 个实例（约 1.6%）。如果按两分类训练，porcelain 的正样本过少，很难学到稳定特征；若课题重点是“检测绝缘子本身”，建议采用单类 `insulator` 方案。

第二，目标尺寸以中大型为主。数据是窄角紫外相机（FOV 8×4°）拍摄，一个绝缘子串整体标为一个实例，bbox 绝对面积中位数约 15810 px²，按 COCO 常用阈值只有约 20/1415 个框属于小目标（小于 32×32 px²）。这与申报表中“航拍小目标”的叙述不完全一致，开题时要把“小目标”的说法改成更贴合数据的表述，例如复杂工业背景、遮挡、细长不规则目标，或另找航拍小目标数据补充。

第三，数据自带 train 398 / test 193 划分，本次沿用该划分，`data.yaml` 中把官方 test 作为验证集。负样本（无目标图）train 37 张、test 16 张。后续若要三划分（train/val/test），需要从官方 train 中再切出验证集，并固定随机种子保证可复现。
