# 部署入口

当前发布请按仓库根目录的 [Linux 部署说明](../../deploy/README.md) 操作。

`install.sh` 已转发到 `deploy/linux.sh`，支持相同参数及 `--check`。同目录下旧的静态 service / nginx 文件保留作历史快照，不是本发行的安装模板；新版脚本会按实际目录和端口生成服务，反向代理示例见新说明。
