# YOLOv8 三模块组合改进文献调研与适配分析

检索日期：2026-11-13

## 实施状态补充

本文保留为文献调研原始记录。用户随后明确要求保留已测 M2，因此当前实施中的 M2 专指 MixUp 0.1 + CutMix 0.1，不是下文早期建议中的 Neck 特征融合。R17 至 R20 已完成 11 组训练和统一测速，所有新增组合均低于既有 M2-only 的 mAP50-95 0.69321；新候选最佳为 0.67281。不能据文献中的提升推定本项目组合已有效。详见 `../交付文档/YOLOv8绝缘子检测三模块新方案R17至R20实验报告.md`。

## 调研问题

调研以下问题：在输电线路绝缘子、UAV 航拍小目标和复杂背景检测中，是否存在 YOLOv8 三模块组合改进，以及这些方案能否迁移到当前 UVInsDet 实验。

这是一个探索性范围综述，不是穷尽式系统综述。结论只用于技术路线判断，不作为元分析证据。

## 检索与验证

### Crossref

使用已有 8 组 Crossref 查询，时间范围为 2022-01-01 至 2026-11-13，每组请求 40 条，共获得 314 条去重记录。检索范围包括：

- YOLOv8 绝缘子检测
- 改进 YOLO 绝缘子缺陷检测
- 航拍绝缘子小目标
- 复杂背景与遮挡
- 可变形卷积与小目标
- 自适应特征融合
- NWD
- 轻量化小目标检测

### arXiv

2026-11-13 补充执行 3 组查询：

- `all:"YOLOv8" AND all:"small object detection"`：16 条
- `all:"YOLOv8" AND all:"insulator"`：3 条
- `all:"YOLOv8" AND all:"feature fusion" AND all:"small object"`：6 条

下载并检查了 DASSF、SOD-YOLOv8、LAM-YOLO、HierLight-YOLO、ScopeMamba-YOLO 的 PDF。APF-YOLOv8 的出版方 PDF 也已下载并检查。

### DOI 核验

以下 7 个 DOI 均通过 Handle API 核验，`responseCode=1`：

- 10.3390/app15116117
- 10.3390/en19102305
- 10.1007/s44196-024-00654-x
- 10.18287/2412-6179-co-1600
- 10.3390/electronics14050830
- 10.3390/e27060633
- 10.12688/f1000research.160650.2

部分 MDPI、Springer 和 Computer Optics 页面存在反爬或网络超时，因此这些论文的模块与结果主要从 Crossref 摘要核对。未把未读取到的全文消融表视为已验证。

## 代表性方案

### RML-YOLO

- 年份与来源：2025，Applied Sciences。
- 场景：UAV 航拍绝缘子缺陷，UID、SFID 和 VisDrone 2019。
- 组合：TSFF 跨层尺度融合、MSFENet 与额外小目标检测层、LMSHead 轻量共享检测头、RFCAConv 感受野注意力卷积。
- 报告结果：相对 YOLOv8n，在 UID、SFID、VisDrone 上 AP 分别提高 7.8、2.74 和 3.9 个百分点，参数减少约 50 万，模型文件减少 0.8 MB。
- 证据价值：这是与航拍绝缘子和轻量部署最接近的代表方案，但模块数实际超过三个，属于完整网络重构。

### YOLO-MLSL

- 年份与来源：2026，Energies。
- 场景：输电线路绝缘子小目标缺陷。
- 组合：C2f-LRFCA 长程卷积注意力、MEUM 多尺度增强上采样、ShapeIoU，外加 LAMP 剪枝。
- 报告结果：mAP50 为 85.4%，比 YOLOv8n 高 4.1 个百分点，同时保持较低参数量和计算量。
- 证据价值：模块层次与“特征提取、融合、定位”三部分非常接近导师要求，但当前只核对了出版摘要。

### CDDCR-YOLOv8

- 年份与来源：2024，International Journal of Computational Intelligence Systems。
- 场景：CPLID 与 IPLID 绝缘子缺陷。
- 组合：Coordinate Attention、C2f_DCN、Neck 中 RepGhost 和 WIoU。
- 报告结果：CPLID mAP50 97.5%，IPLID mAP50 90.6%，84 FPS。
- 证据价值：绝缘子场景明确，覆盖复杂背景和轻量实时性。CPLID 指标已接近饱和，不能直接外推到本数据。

### DFW-YOLO

- 年份与来源：2025，Computer Optics。
- 场景：UAV 航拍小尺寸绝缘子缺陷。
- 组合：PConv 轻量检测头 Detect_Efficient、Backbone 中 FocalModulation、WIoU v3。
- 报告结果：mAP50 为 86.8%，比 YOLOv8s 高 6.8 个百分点。
- 证据价值：这是最清晰的严格三模块组合之一。我们已单独实测 WIoU v3，在 UVInsDet 上下降 0.00441，因此不能照搬损失模块。

### MRB-YOLOv8

- 年份与来源：2025，Electronics。
- 场景：UAV 绝缘子自爆、破损和闪络。
- 组合：多光谱通道注意力、RFAConv、加权 BiFPN 与第四检测层。
- 报告结果：mAP50 提高 3.2 个百分点，mAP50-95 提高 3.6 个百分点。
- 证据价值：适合复杂背景和小目标，但额外检测层与 BiFPN 会带来明显计算代价。

### SOD-YOLOv8

- 年份与来源：2024，arXiv:2408.04786，预印本。
- 场景：VisDrone 交通小目标。
- 组合：GFPN 多路径融合、第四检测层、C2f-EMA、PIoU。
- 报告结果：YOLOv8s 从 mAP50 39.6%、mAP50-95 23.8% 提升到 45.1% 和 26.6%。
- 证据价值：逐模块消融较完整，但属于预印本，且主要是交通小目标。

### DASSF

- 年份与来源：2024，arXiv:2406.12285v2，预印本。
- 场景：VisDrone 2019 与 DIOR。
- 组合：DSSFF 动态尺度序列融合、x-small 检测头、DyHead。
- 报告结果：在 VisDrone 上 mAP50 从 30.4% 提升到 39.6%，mAP50-95 从 17.4% 提升到 23.5%；DIOR mAP50 从 81.4% 提升到 84.4%。
- 证据价值：公开 PDF 中的交叉消融最完整。三个模块两两组合继续提升，全组合最好，是真正的三模块协同案例。但目标是密集航拍小目标，和 UVInsDet 差异很大。

### HierLight-YOLO

- 年份与来源：2025，arXiv:2509.22365v1，预印本。
- 场景：VisDrone 2019。
- 组合：HEPAN 层级特征融合、IRDCB 倒残差深度卷积、LDown 轻量下采样、小目标检测头。
- 报告结果：VisDrone 验证集 AP50 从 43.0% 提高到 47.2%，参数和 GFLOPs 同时下降。
- 证据价值：模块级和参数开销记录较完整，但预印本且场景为密集无人机图像。

### ScopeMamba-YOLO

- 年份与来源：2026，arXiv:2609.10156v1，预印本。
- 场景：VisDrone-2019 与 AI-TOD。
- 组合：CGCM 全局上下文、SS-PAN、AMS 条带特征块、SA-DFL 检测头。
- 报告结果：VisDrone 上 ScopeMamba-S mAP50 为 50.8%，参数 3.57M，相对 YOLOv8s 提升 10.8 个百分点。
- 证据价值：有三随机种子对照和算子控制，但 Mamba 实现、CUDA 依赖和复位算策略复杂，当前不优先迁移。

### APF-YOLOv8

- 年份与来源：2025，F1000Research。
- 场景：MPID，自建合并绝缘子数据，4807 张图像、7850 个实例。
- 组合：Adaptive Path Fusion Neck 与 Adaptive Feature Alignment。
- 报告结果：mAP50 为 0.9241，mAP50-95 为 0.6801，Recall 为 0.8561；参数量 3.57M、12.779 GFLOPs、5.163 ms。
- 证据价值：这是严格同批可比的数据，但主要为两个 Neck 模块，不是三模块论文；相对 YOLOv8n 计算量增加约 56%，论文自报推理时间约慢 92%。

## 从文献得到的规律

### 真正常见的三模块结构

多数论文按网络阶段拆分，而不是连续堆三个注意力：

1. Backbone 或 C2f：C2f-LRFCA、C2f_DCN、RFAConv、FocalModulation。
2. Neck：TSFF、MEUM、DSSFF、BiFPN、HEPAN、APF、AFAM。
3. Head 与回归：小目标层、轻量共享头、动态头、ShapeIoU、PIoU、WIoU。

这比“蒸馏 + 增强 + 损失”更符合文献中的三模块组合。我们的 M1+M2 已经实测为负向交互，说明三个训练策略并不天然互补。

### 文献收益不等于可迁移收益

- RML、YOLO-MLSL、DFW 和 MRB 的数据对象以绝缘子或 UAV 小目标为主。
- DASSF、SOD-YOLOv8 和 HierLight-YOLO 的目标主要为密集小目标。
- UVInsDet 目标框中位尺寸约 148×103 像素，真正小于 32×32 的目标很少。
- 因此 P2、额外检测层和极小目标损失在公开航拍数据上有效，不代表在当前 UVInsDet 上会有效。我们此前单独增加 P2 和小目标头已经出现明显下降。

## 对当前课题的适配排序

| 路线 | 目标适配 | 当前数据适配 | 实现成本 | 风险 |
| --- | --- | --- | --- | --- |
| RML-lite：RFCAConv + TSFF/MEUM + 轻量共享头 | 高 | 中 | 中高 | 额外检测层可能负收益 |
| YOLO-MLSL-lite：C2f-LRFCA + MEUM + ShapeIoU | 高 | 中 | 中 | ShapeIoU 单项未过线 |
| DASSF：DSSFF + x-small head + DyHead | 很高，仅限真正小目标 | 低 | 高 | 与 UVInsDet 尺度不匹配 |
| DFW：PConv head + FocalModulation + WIoU v3 | 高 | 中 | 中 | WIoU v3 在本数据单独失败 |
| MRB：多光谱注意力 + RFAConv + BiFPN + 第四层 | 中高 | 中 | 中高 | 计算量增加，额外层风险 |
| APF-YOLOv8：APF + AFAM | 高 | 中 | 中 | 计算与延迟显著增加 |
| SOD-YOLOv8：ASF + P2 + Soft-NMS | 高 | 低 | 中 | 预印本；收益高度依赖 Soft-NMS |
| HierLight：HEPAN + IRDCB + LDown + small head | 高 | 低到中 | 高 | 原本针对密集小目标 |
| ScopeMamba：CGCM + SS-PAN + AMS + SA-DFL | 高 | 低 | 很高 | 最新预印本，Mamba 工程风险高 |

## 推荐的三模块方案

如果导师明确要求三个算法模块，同时仍以当前数据做主实验，最稳妥的不是照搬某个论文，而是采用文献中的“三段式”：

1. **M1 特征提取**：在 P3/P4 的 C2f 中引入 RFCAConv 或 C2f-LRFCA，只改高分辨率检测路径，不动 P5 和整个 Backbone。
2. **M2 多尺度融合**：用 TSFF/MEUM 风格的轻量通道选择与加权融合替换简单 Concat，不直接加入额外检测层。
3. **M3 检测头与回归**：采用轻量共享头或 P3/P4 双尺度头，并配套 ShapeIoU/PIoU。需要把检测头与对应损失作为一个整体模块评价。

这一组合比“M1 蒸馏 + M2 CopyPaste + M3 IoU”更接近 RML、YOLO-MLSL 和 DASSF 的实际结构，也更容易向导师解释三个模块分别解决粗细特征丢失、跨尺度错位和定位头容量问题。

如果继续使用 UVInsDet，优先做第一版中的 P3/P4 轻量改动，不先增加 P2。只有当实验数据替换为 UID、SFID、MPID、VisDrone 等真正包含大量小目标的数据后，才优先采用 DASSF、HierLight 或 ScopeMamba 的检测层重分配方案。

## 证据边界

- 当前为范围性文献调研，不是 PRISMA 系统综述。
- 不同论文的数据集、目标类别数、输入尺寸、训练轮数和骨干尺度不同，mAP 数值不能直接横向排名。
- 部分论文只核对了 DOI 和摘要，未取得完整消融表。
- 预印本结果只能作为候选思路，不能与同行评审结果同等对待。
- 文献中的三模块增益不能证明在当前 UVInsDet 上也会协同，最终必须以本项目的统一协议复现。

## 主要来源

1. RML-YOLO, DOI: 10.3390/app15116117
2. YOLO-MLSL, DOI: 10.3390/en19102305
3. CDDCR-YOLOv8, DOI: 10.1007/s44196-024-00654-x
4. DFW-YOLO, DOI: 10.18287/2412-6179-co-1600
5. MRB-YOLOv8, DOI: 10.3390/electronics14050830
6. Improved YOLOv8 in complex environments, DOI: 10.3390/e27060633
7. APF-YOLOv8, DOI: 10.12688/f1000research.160650.2
8. SOD-YOLOv8, arXiv:2408.04786
9. DASSF, arXiv:2406.12285
10. LAM-YOLO, arXiv:2411.00485
11. HierLight-YOLO, arXiv:2509.22365
12. ScopeMamba-YOLO, arXiv:2609.10156
