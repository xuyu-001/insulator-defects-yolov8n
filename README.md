# 绝缘子检测网站

这是当前部署的绝缘子检测 FastAPI 网站快照，包含运行中的模型权重和实验报告。

## 目录

- `server/`：网站后端、页面、部署配置和依赖清单。
- `models/primary.pt`：主检测模型。
- `models/rescue.pt`：兜底检测模型。
- `models/insulator_defect_yolov8n.pt`：缺陷检测模型。
- `reports/交付文档/`：实验方案、双数据集对比与汇总报告。
- `reports/实验归档/`：逐次实验报告。
- `reports/实验管理/`：实验清单、参数和结果记录。
- `reports/docs/`：训练与基线说明。

运行时数据库、用户上传图片、标注输出和 Python 虚拟环境未纳入仓库。网站的接口与配置说明见 `server/README.md`。运行服务时需将三个模型路径分别配置为 `MODEL_PATH`、`RESCUE_MODEL_PATH` 和 `DEFECT_MODEL_PATH`。

本仓库中的实验报告记录了各自的实验条件；不同数据集或预处理条件下的指标不应直接比较。
