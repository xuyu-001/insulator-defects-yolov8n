# Linux 部署（v1.0.1）

适用于 Ubuntu 24.04、Python 3.12、systemd、x86_64 CPU 的新安装。需要 sudo/root、软件源及 Python 包源可访问，磁盘空间足够容纳 Python/PyTorch 环境。此脚本不会配置 CUDA。发行归档包含网站、三个权重和报告，运行数据库与上传数据在安装时新建。

## 安装

最省事的方式，在目标 Ubuntu 24.04 服务器执行一行：

```bash
curl -fsSL https://git.xuyu001.work:8003/xuyu/insulator-inspection/raw/tag/v1.0.1/deploy/bootstrap.sh | sudo bash -s -- --host 0.0.0.0
```

需要 `curl`、sudo 和正常 HTTPS 访问。`bootstrap.sh` 自动下载固定版本完整归档，核对发布附件 `release-archives.sha256`，解压并转交 `linux.sh`，结束后删除本次临时下载目录；数据库和上传数据保存在正式安装目录。校验失败或下载失败会停止。软件源/Python 包源仍需能访问。

命令末尾可继续加 `--port 9101`、`--app-dir /opt/insulator-demo`、`--service insulator-demo`；`--check` 只下载、校验和预检，不安装软件或启动服务。需要固定其他已发布版本时使用 `--version v1.0.0`。默认下载 `v1.0.1`，入口脚本和实际部署版本均有明确版本号。

上述一行命令显式设置 `--host 0.0.0.0`，完成后访问 `http://服务器IP:9100/`；云安全组和系统防火墙需允许 TCP 9100。只想配反向代理时删去 `--host 0.0.0.0`，保持本机监听。

手动下载方式：

在完整源码归档解压后的仓库根目录运行：

```bash
bash deploy/linux.sh --check
sudo bash deploy/linux.sh
```

自定义示例：

```bash
bash deploy/linux.sh --check --app-dir /opt/insulator-demo --service insulator-demo --port 9101
sudo bash deploy/linux.sh --app-dir /opt/insulator-demo --service insulator-demo --port 9101
```

默认目录 `/opt/insulator-inspection-release`，服务名 `insulator-inspection-release`，地址 `127.0.0.1:9100`。`--check` 验证系统、Python、目录/服务/端口冲突、模型完整性，不安装软件。完整安装创建独立服务用户、虚拟环境，安装 CPU PyTorch 和项目依赖，生成环境配置与 systemd 单进程服务，启用开机启动并检查 `/health`。

实际安装的依赖版本写入安装目录 `requirements-installed.txt`；除 Ultralytics 外，依赖仍采用仓库版本范围，因此不同安装日期并非字节级可复现。当前发行验证使用既有 Python 3.12 / Ultralytics 8.4.210 环境，完成独立目录启动、三个权重加载与一次检测；没有在生产机上重新安装一套系统软件和 PyTorch。

## 访问与代理

首页 `/` 上传图片或 ZIP，`/review` 审核，`/repair` 管理工单，`/docs` 查看接口，`/health` 健康检查。默认仅本机访问，可通过 SSH 转发检查：

```bash
ssh -L 9100:127.0.0.1:9100 ubuntu@YOUR_SERVER_IP
```

然后在客户端打开 `http://127.0.0.1:9100/`。需要直接通过服务器 IP 访问时，在安装命令后加 `--host 0.0.0.0`，并放行云安全组和系统防火墙的相应 TCP 端口。脚本不修改这些规则。

已有 Nginx 可在独立站点中代理到 `127.0.0.1:9100`。将下面示例中的域名改为自己的域名，保存为新的站点配置，执行 `sudo nginx -t` 成功后再 reload；HTTPS 使用自己的证书。端口 80 已有同域名站点时应合并到现有配置。

```nginx
server {
    listen 80;
    server_name inspect.example.com;
    client_max_body_size 200m;
    location / {
        proxy_pass http://127.0.0.1:9100;
        proxy_read_timeout 600s;
        proxy_send_timeout 600s;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 配置与运维

配置位于安装目录 `service.env`，root 可读；修改后重启对应服务。权重路径和数据目录均已写为绝对路径。默认 CPU 单 worker，适合小型 VPS；完整多模型链路的容量应按实际图片数、目标数量和并发评估。

```bash
sudo systemctl status insulator-inspection-release --no-pager
sudo journalctl -u insulator-inspection-release -n 100 --no-pager
sudo systemctl restart insulator-inspection-release
```

业务接口可通过 `API_KEY` + `X-API-Key` 启用校验，界面与静态文件并不是完整的用户权限系统。默认空 API_KEY 适用于当前演示方式；存放敏感巡检资料时需部署额外访问控制。

`/health` 只验证应用可响应，并不加载全部模型。安装后应上传一张有代表性的图片，确认检测、标注图、人工审核和工单流程；这也能发现权重加载或图像依赖问题。

## 更新、恢复与失败处理

此脚本只做新安装。更新时先停旧服务，备份整个 `data/`（含 SQLite 数据库、上传和标注图）、`service.env`，记录旧版本和模型哈希，再选新的目录、服务名和端口安装。新版本检测验证完成后再切换代理；恢复时将代理指回保留的旧服务。需要迁移数据时，在两边服务停止状态下复制完整数据目录，并按新目录调整配置和权限。

不要覆盖旧目录，也不要在数据库写入时直接复制 SQLite 文件。中途失败会保留新安装目录和已有诊断信息，不自动删除数据；检查错误后为下一次安装使用新的目录和服务名。脚本不会删除旧服务、旧数据或替换现有 Nginx 配置。
