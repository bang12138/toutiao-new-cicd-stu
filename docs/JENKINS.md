# Jenkins CI/CD 接入指南

这份文档说明如何为这个示例项目搭一条 Jenkins 流水线。仓库里已经准备好：

- 根目录 [`Jenkinsfile`](../Jenkinsfile)：声明式流水线
- [`docker-compose.yml`](../docker-compose.yml)：MySQL + Redis + backend + frontend
- [`toutiao-backend/Dockerfile`](../toutiao-backend/Dockerfile)
- [`toutiao-frontend/Dockerfile`](../toutiao-frontend/Dockerfile)、[`nginx.conf`](../toutiao-frontend/nginx.conf)
- [`toutiao-backend/sql/database.sql`](../toutiao-backend/sql/database.sql)：建库、建表、初始化数据

## 流水线流程

```text
git push / PR
     │  (GitHub Webhook 或 Poll SCM)
     ▼
Jenkins（Jenkinsfile）
     ├─ Checkout
     ├─ Backend check   uv sync --frozen + python compileall
     ├─ Frontend build  npm ci + npm run build
     ├─ Docker build    docker compose build
     └─ Deploy（仅 main）docker compose up -d + HTTP 健康检查
     ▼
http://<Jenkins 主机>:8080
   Nginx → 静态前端
          └─ /api/ 反向代理 → backend:8000 → mysql / redis
```

## 还缺什么

代码层面能提前准备的 Dockerfile、Compose、Jenkinsfile 都已经补上了。真正跑起来还需要你那边提供：

| 缺的东西 | 说明 |
| --- | --- |
| Jenkins 服务 | 本机当前**没有** Jenkins 服务；Java 25 已安装。Jenkins 可以装在 Linux 虚拟机 / WSL2，或远程服务器 |
| Jenkins agent | 需要用 Linux agent（`Jenkinsfile` 里是 `sh` 命令、`agent any`）。agent 上要有 `git`、`docker` + `docker compose`、`uv 0.13+`、`Node.js 24` |
| Docker daemon | Windows 上先启动 Docker Desktop；Jenkins 用户需要能执行 `docker`（Linux 上把 jenkins 加入 docker 组） |
| Jenkins 插件 | Pipeline、Git、GitHub（Webhook 触发用）、Credentials Binding；`Pipeline: Stage View` / Blue Ocean 可选 |
| GitHub 连接 | 公开仓库只需填 URL；私有仓库要加 GitHub 凭据。Webhook 需要 Jenkins 有公网可达地址，否则就用轮询 |
| 部署目标 | 当前 Deploy 是「在 Jenkins 同一台机器上 docker compose 部署」。要发到别的服务器还得加 SSH 凭据 / 远程主机 / 防火墙放行 |
| 生产配置 | 根目录 `.env` 的 `MYSQL_ROOT_PASSWORD`、`FRONTEND_PORT`、`CORS_ORIGINS`。默认密码只适合本地演示 |
| 测试 | 目前没有自动化测试，流水线的质量门槛只有后端编译 + 前端构建，建议之后补 pytest / vitest 和 lint |

## 第 1 步：先用 Docker Compose 跑通

Windows 上先打开 Docker Desktop（或 `Start-Service com.docker.service` 后启动），确认：

```bash
docker info
```

在仓库根目录执行：

```bash
cp .env.example .env        # 可选；Windows PowerShell: Copy-Item .env.example .env
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/api/news/categories
```

浏览器打开 <http://localhost:8080>。常用命令：

```bash
docker compose logs -f backend     # 看后端日志
docker compose down                # 停止（保留数据）
docker compose down -v             # 停止并删除 MySQL 数据卷（重跑初始化 SQL 时用）
```

说明：

- MySQL 容器首次创建数据卷时会自动执行 `toutiao-backend/sql/database.sql`。之后修改 SQL 要 `docker compose down -v` 才会重新初始化。
- compose 内 `mysql`、`redis` 没有映射到宿主机端口；需要外部访问时可在 `docker-compose.yml` 给对应服务加 `ports`。
- 前端镜像构建时 `VITE_API_BASE_URL` 传的是空字符串，即走同源 `/api/`；本机直接 `npm run dev` 时仍默认请求 `http://127.0.0.1:8000`。
- 不设置 `MYSQL_ROOT_PASSWORD` 时 compose 会用默认开发密码 `news_app_dev_password`，上线前请在 `.env` 中覆盖。

## 第 2 步：准备 Jenkins

### 2.1 Linux agent 上的依赖

在 Jenkins 所在机器 / agent 上安装：

- Docker Engine + Docker Compose 插件（`docker compose version` 可用）
- `uv`（后端使用 `uv sync --frozen`）
- Node.js 24（`npm ci`、`npm run build`）
- Git

Linux 上让 Jenkins 用户能调用 Docker：

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

> 如果 Jenkins 本人也只跑在 Docker 容器里：官方 `jenkins/jenkins` 镜像**不自带** docker CLI / compose / uv / node，
> 并且 `docker compose` 里的相对路径 bind mount 在容器内调用宿主机 Docker 时容易对不上。
> 示例里更省事的方式是把 Jenkins 装在 Linux 宿主机（或 WSL2），或给 Jenkins 配一个具备这些工具的 Linux agent。

### 2.2 安装插件

Jenkins → Manage Jenkins → Plugins 里安装：

- Pipeline（Workflow Aggregator）
- Git
- GitHub
- Credentials Binding
- Docker Pipeline（可选）
- Pipeline: Stage View / Blue Ocean（可选，只是界面更好看）

### 2.3 新建 Pipeline Job

1. New Item → **Pipeline**，名字例如 `toutiao-news`。
2. Definition 选 **Pipeline script from SCM**。
3. SCM 选 Git，填你的 GitHub 仓库地址；私有仓库在 Credentials 里加 GitHub 账号 / token。
4. Branch Specifier 填 `*/main`。
5. Script Path 填 `Jenkinsfile`。
6. 保存后点 Build Now，先手动跑一次确认成功。

### 2.4 配置自动触发

- **方式 A（推荐，需要 Jenkins 公网可达）**：GitHub 仓库 → Settings → Webhooks →
  Add webhook：Payload URL 填 `http://<你的 Jenkins 地址>/github-webhook/`，
  Content type 选 `application/json`；Job 里勾选 *GitHub hook trigger for GITScm polling*。
- **方式 B（本机 Jenkins，无需公网）**：Job 的 Build Triggers 勾选 *Poll SCM*，填 `H/5 * * * *`（每 5 分钟轮询）。

## 第 3 步：配置环境变量 / 凭据

当前 `Jenkinsfile` 的流水线**不需要任何 Jenkins 凭据**就能在 Jenkins 本机部署（靠同机 Docker Compose）。
需要在线修改的参数放在仓库根目录的 `.env`（被 `.gitignore` 忽略，不进 Git）：

| 变量 | 说明 |
| --- | --- |
| `MYSQL_ROOT_PASSWORD` | MySQL root 密码。默认 `news_app_dev_password` 只适合本地 |
| `FRONTEND_PORT` | 宿主机端口，默认 `8080` |
| `CORS_ORIGINS` | 允许跨域的前端地址；同源 Nginx 代理时不需要它，默认 `*` |

注意：Jenkins 每次从 Git 拉代码会重置工作区里被 Git 跟踪的文件，`.env` 不在 Git 中，所以它可以在 job 工作区里
长期保留；更稳妥的做法是把它放进 Jenkins 的全局环境变量（Manage Jenkins → System → Global properties →
Environment variables），或给 Job 配置 Environment 覆盖。

如果之后要接入镜像仓库（Docker Hub / GHCR），建议在 Jenkins 里新增 **Username with password** 类型的凭据
（ID 例如 `docker-registry`），并在 Jenkinsfile 的 push 阶段用 `withCredentials` / `docker login`：

```groovy
withCredentials([usernamePassword(credentialsId: 'docker-registry',
        usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
    sh 'echo "$REG_PASS" | docker login -u "$REG_USER" --password-stdin'
    sh 'docker push <registry>/<namespace>/toutiao-backend:$BUILD_NUMBER'
}
```

## 后续建议补的

- **真正的测试**：目前没有测试框架和用例（`pytest` / `vitest`），流水线只做编译和构建。
- **Lint / 格式化**：`ruff`、`eslint`、`prettier`。
- **镜像推送与回滚**：当前镜像只留在本机（`toutiao-backend:local`），没有 tagged 镜像仓库和回滚步骤。
- **远程部署**：当前 Deploy 只适用于 Jenkins 同机；远程要加 SSH agent / `ssh` 凭据，或改为 `kubectl`。
- **环境分离 / 审批**：可加 `staging`、`production` 分支和 manual approval；生产用 HTTPS + 域名。
- **换掉示例测试账号**：`database.sql` 里 `admin / 123456` 只用于本地演示，部署到公网前务必删掉或改密码。
