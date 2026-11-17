# 绝缘子智能巡检服务端

这是一个独立的 FastAPI 服务，用于：

- 上传单张图片或 ZIP 图片包
- 调用 YOLOv8 进行绝缘子检测
- 对检测框进行裁剪，并用可选缺陷模型或异常兜底算法判断绝缘子状况
- 生成标注图和检测框数据
- 人工审核检测结果
- 对确认异常的结果创建维修工单
- 查询检测记录、批次进度和统计信息

## 本地启动

建议使用项目已有的 Python 3.12 虚拟环境：

```powershell
cd C:\Users\Administrator\Documents\ChatGPT\yolov8\server
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

服务默认使用：

```text
模型：../最终模型/yolov8n-final/best.pt
数据库：./data/insulator.db
上传目录：./data/uploads
标注图目录：./data/annotated
```

打开 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) 查看接口文档。

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/uploads/image` | 上传单张图片 |
| POST | `/api/uploads/zip` | 上传 ZIP 图片包 |
| GET | `/api/uploads/batches/{id}` | 查看 ZIP 批次进度 |
| GET | `/api/records` | 查询检测记录 |
| GET | `/api/records/{id}` | 查询单条记录和检测框 |
| GET | `/api/records/{id}/detections` | 查询检测框列表 |
| POST | `/api/records/{id}/review` | 提交人工审核结果 |
| POST | `/api/records/{id}/repair-order` | 创建维修工单 |
| GET | `/api/repair-orders` | 查询维修工单 |
| PATCH | `/api/repair-orders/{id}` | 更新维修工单 |
| POST | `/api/repair-orders/{id}/complete` | 完成维修工单 |
| GET | `/api/summary` | 查看统计摘要 |
| GET | `/health` | 健康检查 |

## 配置

复制 `.env.example` 的内容到环境变量中。常用配置：

- `MODEL_PATH`：YOLOv8 权重路径。
- `DEVICE`：`cpu` 或 CUDA 设备号。
- `CONF_THRESHOLD`：检测置信度阈值。
- `DEFECT_MODEL_PATH`：可选的绝缘子缺陷模型路径，缺省时使用异常兜底。
- `DEFECT_CONF_THRESHOLD`：缺陷模型置信度阈值。
- `DATABASE_URL`：SQLite 或 PostgreSQL 连接地址。
- `API_KEY`：非空时，所有业务接口都要求 `X-API-Key`。

## Docker 启动

在 `server` 目录执行：

```bash
docker compose up -d --build
```

模型通过卷挂载到 `/models/best.pt`，数据持久化到 `./data`。

