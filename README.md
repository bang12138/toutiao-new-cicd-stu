# 新闻资讯

一个移动端风格的新闻资讯 Web 应用：Vue 3 + Vite + Vant 前端，FastAPI + SQLAlchemy（异步）+ MySQL + Redis 后端。

> 适用于学习与演示。新闻内容、作者、图片均为演示数据（图片为 `picsum.photos` 占位图）。

已在 Ubuntu 构建机上验证 Compose 部署和 MySQL 容器重建后的数据保留，详见[第一阶段实验复盘](docs/PHASE-01.md)。仓库已有 `Jenkinsfile`，完整流水线尚未实测，接入步骤见 [Jenkins 文档](docs/JENKINS.md)。

## 功能

- 新闻分类、新闻列表（分页 / 下拉刷新 / 上拉加载）、新闻详情与相关推荐
- 用户注册、登录、个人资料、修改密码
- 收藏、浏览历史（增删查、清空）
- 浅色 / 深色主题切换、简体中文 / English 语言切换
- 接口文档：FastAPI 自带 Swagger UI（`/docs`）
- Redis 缓存：新闻分类、列表、总数、详情、相关推荐、token 校验结果

## 界面预览

<p align="center">
  <img src="docs/screenshots/home.png" width="250" alt="首页" />
  <img src="docs/screenshots/news-detail.png" width="250" alt="新闻详情" />
  <img src="docs/screenshots/settings.png" width="250" alt="设置" />
</p>

## 技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3、Vue Router、Pinia、Vant 4、vue-i18n、Axios、Vite 7 |
| 后端 | Python 3.14、FastAPI、SQLAlchemy 2（async）、asyncmy、passlib + bcrypt |
| 数据 | MySQL 8、Redis |
| 工具 | uv（后端依赖）、npm（前端依赖） |

## 目录结构

```text
.
├── toutiao-backend/            # FastAPI 后端
│   ├── main.py                 # 应用入口、CORS、路由注册
│   ├── routers/                # 接口路由（news / users / favorite / history）
│   ├── crud/                   # 数据库访问
│   ├── models/                 # SQLAlchemy ORM 模型
│   ├── schemas/                # Pydantic 请求 / 响应模型
│   ├── cache/                  # Redis 缓存封装
│   ├── config/                 # 数据库 / Redis 配置
│   ├── utils/                  # 鉴权、密码哈希、统一响应、异常处理
│   ├── sql/database.sql        # 建库、建表与初始化数据
│   ├── pyproject.toml / uv.lock
│   ├── Dockerfile              # 后端镜像
│   └── test_main.http          # 接口调试样例
└── toutiao-frontend/           # Vue 3 前端
    ├── src/
    │   ├── views/              # 页面
    │   ├── components/         # 组件
    │   ├── store/              # Pinia store
    │   ├── router/             # 路由
    │   ├── i18n/               # 国际化文案
    │   └── config/api.js       # API 地址配置
    ├── Dockerfile / nginx.conf # 前端镜像与 Nginx（静态资源 + /api 反向代理）
    └── .env.example
├── docker-compose.yml          # MySQL + Redis + backend + frontend 一键部署
├── Jenkinsfile                 # Jenkins 声明式流水线
└── docs/JENKINS.md             # Jenkins 接入指南
```

## 快速开始

### 环境要求

- Python **3.14+** 与 [uv](https://docs.astral.sh/uv/)
- Node.js **20.19+**（Vite 7 要求）与 npm
- MySQL **8.0+**、Redis

### 0. Docker 一键启动（可选）

本机装了 Docker（Windows 上是 Docker Desktop）的话，不用手动装 MySQL / Redis：

```bash
cp .env.example .env          # 可选；不复制会使用默认开发密码
docker compose up -d --build
```

打开 <http://localhost:8080>（Nginx 会把 `/api/` 同源转发到后端）。数据库首次启动时自动
执行 `toutiao-backend/sql/database.sql`；`docker compose down -v` 会连数据卷一起删除重建。

### 1. 准备数据库

`toutiao-backend/sql/database.sql` 包含建库、6 张业务表、相关新闻 / AI 聊天表、新闻分类与
新闻初始化数据，以及一个测试账号。在仓库根目录直接导入即可：

```bash
mysql -u root -p < toutiao-backend/sql/database.sql
```

> 脚本使用 `CREATE DATABASE IF NOT EXISTS news_app` 和 `CREATE TABLE IF NOT EXISTS`。
> 如果 `news_app` 已经初始化过，不要重复导入（唯一索引会报主键 / 唯一键冲突）。
> SQL 中内置了测试账号 `admin` / `123456`，仅用于本地演示，上线前请删除或修改密码。

### 2. 启动后端

```bash
cd toutiao-backend
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
# 编辑 .env，改成你的 MySQL / Redis 连接信息
uv sync
uv run uvicorn main:app --reload --port 8000
```

- 服务地址：<http://127.0.0.1:8000>
- Swagger 接口文档：<http://127.0.0.1:8000/docs>

### 3. 启动前端

```bash
cd toutiao-frontend
npm install
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
npm run dev
```

打开 <http://localhost:5173>。

前端通过 `VITE_API_BASE_URL` 配置后端地址（默认 `http://127.0.0.1:8000`）。
`npm run build` 的产物在 `dist/`，部署到静态服务器时需配置 SPA history 回退到 `index.html`。

## 环境变量

### 后端（`toutiao-backend/.env`）

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DB_HOST` / `DB_PORT` | `localhost` / `3306` | MySQL 地址 |
| `DB_USER` / `DB_PASSWORD` | `root` / 空 | MySQL 账号密码 |
| `DB_NAME` | `news_app` | 数据库名 |
| `DB_ECHO` | `false` | 是否打印 SQL 日志 |
| `REDIS_HOST` / `REDIS_PORT` | `localhost` / `6379` | Redis 地址 |
| `REDIS_DB` | `0` | Redis DB 编号 |
| `REDIS_PASSWORD` | 空 | Redis 密码，无密码可留空 |
| `DEBUG_MODE` | `false` | `true` 时错误响应带堆栈等调试信息，生产环境务必关闭 |
| `CORS_ORIGINS` | `*` | 允许跨域的前端来源，多个用英文逗号分隔 |

### 前端（`toutiao-frontend/.env`）

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | 后端 API 地址，末尾不要带 `/` |

## 接口一览

所有接口返回统一格式：`{ "code": 200, "message": "...", "data": ... }`。
需要登录的接口通过请求头 `Authorization: <token>` 传 token（注册 / 登录接口会返回）。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 健康检查，返回 `{"status":"ok"}`（Docker HEALTHCHECK 用） |
| GET | `/api/news/categories` | 新闻分类列表 |
| GET | `/api/news/list?categoryId=&page=&pagesize=` | 新闻列表（分页） |
| GET | `/api/news/detail?id=` | 新闻详情（同时增加浏览量） |
| POST | `/api/user/register` | 注册 |
| POST | `/api/user/login` | 登录 |
| GET | `/api/user/info` | 当前用户信息（需登录） |
| PUT | `/api/user/update` | 更新资料（需登录） |
| PUT | `/api/user/password` | 修改密码（需登录） |
| GET | `/api/favorite/check?newsId=` | 是否已收藏（需登录） |
| POST | `/api/favorite/add` | 添加收藏（需登录） |
| DELETE | `/api/favorite/remove?newsId=` | 取消收藏（需登录） |
| GET | `/api/favorite/list?page=&pageSize=` | 收藏列表（需登录） |
| DELETE | `/api/favorite/clear` | 清空收藏（需登录） |
| POST | `/api/history/add` | 添加浏览记录（需登录） |
| GET | `/api/history/list?page=&pageSize=` | 浏览历史（需登录） |
| DELETE | `/api/history/delete/{history_id}` | 删除一条浏览历史（需登录） |
| DELETE | `/api/history/clear` | 清空浏览历史（需登录） |

## 数据表

| 表 | 说明 |
| --- | --- |
| `user` | 用户信息 |
| `user_token` | 登录 token（单用户单 token） |
| `news_category` | 新闻分类 |
| `news` | 新闻 |
| `favorite` | 收藏（`user_id` + `news_id` 唯一） |
| `history` | 浏览历史 |

## 在 VS Code 里提交并推送

1. 点左侧「源代码管理」（`Ctrl+Shift+G`）打开更改列表。
2. 在「消息」框写提交说明；点某个文件旁的 `+` 是暂存该文件。直接点「提交」时如果还有未暂存的更改，VS Code 会询问是否全部暂存并提交。
3. 提交后，点左下角状态栏的同步图标，或在源代码管理面板右上角 `…` →「拉取、推送」→「推送」。
4. 第一次推送：没有上游分支时按钮是「发布分支」（Publish Branch）；设置好之后变成「同步更改」（Sync Changes）。

终端里的 `git push` 和 VS Code 的推送使用同一套 Git 凭据。推送前建议先 `git pull --rebase`；确认只提交源代码，不要把 `.env` 推上去。

## 上线 / 公开仓库前的注意点

- **不要提交 `.env`**：其中是本机数据库与局域网的连接信息；仓库已通过 `.gitignore` 忽略 `.env`、`.venv/`、`node_modules/`、`dist/`、`.idea/`。
- 部署时设置 `DEBUG_MODE=false`，并把 `CORS_ORIGINS` 改成实际的前端域名，不要使用 `*`。
- token 目前存在前端 `localStorage` 中并由前端手动写入 `Authorization` 头；正式上线请使用 HTTPS，并考虑 HttpOnly Cookie / 刷新 token。
- 没有登录限流、验证码、token 主动注销（退出登录目前只清理前端状态）。
- 数据库目前没有迁移工具（如 Alembic），修改模型后需要手动同步表结构。
- 国际化仅覆盖部分文案，`Profile` / `Favorite` / `History` 等页面仍有硬编码中文。
- 暂无自动化测试与 CI；接口也未声明 `response_model`，Swagger 中响应结构是空的。
