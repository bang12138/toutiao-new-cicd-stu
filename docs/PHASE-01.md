# 第一阶段：Ubuntu 部署与验证

在教程项目已有 Dockerfile、Compose 和 Nginx 配置基础上，完成双虚拟机准备、手动部署、故障排查和重建验证。业务运行在 build-server，jenkins-server 仅完成系统准备。

```mermaid
flowchart LR
    W[Windows 浏览器] -->|8080| N[Nginx]
    N -->|/api/| B[FastAPI]
    B --> R[Redis]
    B --> M[MySQL]
    M --> V[命名卷]
```

| 实验 | 关键证据 | 原始条件与步骤 |
|---|---|---|
| 磁盘扩容 | 根文件系统从 28G 增至 48G | [LVM 记录](UBUNTU-LVM.md) |
| 构建缓存 | 首次 42.180 秒，仅改 main.py 注释 6.883 秒，仅改依赖声明注释 27.433 秒。每种条件各测一次 | [构建记录](BUILD-BASELINE.md) |
| BP-001 | 默认网桥丢失 IPv4 地址及路由，重启 Docker 后 npm ci 用时 11.1 秒。地址丢失的触发原因待查 | [前端故障记录](BUILD-BASELINE.md) |
| BP-002 | 初始化 SQL 显式设置连接字符集，重新导入后“头条”的字符数从 6 恢复为 2 | [乱码排查](BP-002.md) |
| 容器重建 | MySQL 容器 ID 改变，卷创建时间保持不变。用户、新闻、收藏和历史计数保持一致 | [重建前后对照](PERSISTENCE.md) |

**复现注意事项**：实验使用修复提交 `b4173cc`，已通过 [PR #1](https://github.com/bang12138/toutiao-new-cicd-stu/pull/1) 合入 `main`（`eaccc21`）。复现时可直接使用该合并提交。从其他分支部署前应核对初始化 SQL 首行是否含 `SET NAMES utf8mb4;`。切勿在有保留需求的环境执行 `docker compose down -v`。

## 面试自测

1. 为什么 /health 返回 200 仍可能无法展示新闻？该路由只返回固定状态。还需从 Nginx 请求真实业务接口并校验内容，注意缓存命中可能掩盖数据库异常。
2. 如何证明 MySQL 复用了旧卷？对比容器 ID、卷名和创建时间，再核对同一用户的数据。只比总数不能证明记录逐条一致。
3. 如何证明 npm 网络恢复？在默认网络下跳过构建层缓存，确认 npm ci 实际执行，并检查构建退出码和镜像产物。

下一步验证重建后的新增收藏，再设计独立测试数据库和 Redis 环境，避免 pytest 修改演示数据。
