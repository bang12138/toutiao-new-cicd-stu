# BuildPilot 后端构建实验

| 轮次与改动 | real（秒） | 复制依赖文件 | uv sync | 复制源码 | 导出（秒） |
|---|---:|---|---|---|---:|
| 01 无构建缓存 | 42.180 | 执行 | 8.8 秒 | 执行 | 13.0 |
| 02 无改动 | 6.135 | 命中 | 命中 | 命中 | 0.2 |
| 03 仅 main.py 注释 | 6.883 | 命中 | 命中 | 执行 | 0.2 |
| 04 仅 pyproject.toml 注释 | 27.433 | 执行 | 8.0 秒 | 执行 | 12.5 |

每种条件只测一次。第 3、4 轮均以原始提交为基准，各自只改变一个文件。两轮相差 20.550 秒，表明注释所在的构建步骤会影响缓存复用范围。实际依赖版本没有变更，不能据此推算更换依赖版本的成本。

## 第 1 次构建（2026-12-28 21:34，UTC+8）

在 Ubuntu 构建机上执行，业务仓库提交为 `e1a80c7caa2169b3cef8a3d429059c5aedd1202a`。构建机使用 4 vCPU、6 GiB 内存、linux/amd64、Docker 29.10.2、Compose v5.8.1、BuildKit v0.35.2，网络经 VMware NAT 和宿主机 Clash TUN。构建前 Docker 报告构建缓存为 0 B，本地已有两个非业务镜像。

| 实测指标 | 结果 |
|---|---:|
| Bash time 实际耗时（real） | 42.180 秒 |
| uv sync（步骤 12） | 8.8 秒 |
| 导出镜像（步骤 14，含解包） | 13.0 秒 |
| Docker 显示的镜像磁盘占用 | 525 MB |
| Docker 显示的内容大小 | 120 MB |
| 构建后全机构建缓存 | 588 MB（14 条） |

日志中出现 `Image toutiao-backend:local Built`，导出的镜像索引摘要与本地镜像 ID 一致。原始命令的退出码未写入日志。此次只验证构建，尚未启动服务。

- 镜像 ID 为 `sha256:26339eb21733eb59ed8101eb72a4d10db8c1068fed68945c4cbf0f669b9badbc`。
- 原始日志保留在构建机 `~/buildpilot-labs/logs/backend-build-01.log`。
- 日志 SHA-256 为 `028f267bbd3aff68ac980b7f852315530afb045e2d9503a44ff4910425c56b46`。

## 第 2 次构建（2026-12-28 22:19，UTC+8）

提交仍为 `e1a80c7`，构建机工作区干净。保留首轮缓存，第二轮日志记录了 `pipeline_exit=0`。

| 指标 | 首次 | 第二次 |
|---|---:|---:|
| real | 42.180 秒 | 6.135 秒 |
| Python / uv 元数据加载 | 8.2 / 9.4 秒 | 4.6 / 5.2 秒 |
| uv sync | 8.8 秒 | CACHED |
| 导出镜像 | 13.0 秒 | 0.2 秒 |
| 磁盘占用 / 内容大小 | 525 / 120 MB | 525 / 120 MB |
| 全机构建缓存 | 588 MB | 588 MB |

第二次节省 36.045 秒，耗时降低 85.46%，加速比 6.88 倍。步骤 9 至 13 均显示 CACHED。两次元数据加载时间也有变化，不能把全部差值归因于缓存。每种条件仅测一次，验证的是已有构建配置。

两次运行镜像清单和配置摘要相同，构建证明清单摘要不同，顶层镜像索引 ID 也随之变化。

- 第二次镜像 ID 为 `sha256:a121626f52839237bbe345a0cd643253274f16103633cb6b1643910c6658e305`。
- 原始日志为 `~/buildpilot-labs/logs/backend-build-02.log`，SHA-256 为 `041fac5e7c67c92426dc384d795ef424421f70f3ae16b420dbbaf03b7cc25397`。

## 第 3 次构建（2026-12-28 22:23，UTC+8）

在构建机的 `e1a80c7` 工作区中执行下列命令后，沿用第二次构建的命令和缓存。已逐字节确认 main.py 仅追加了空行和注释，其他受跟踪文件未修改。

```bash
printf '\n# BuildPilot cache experiment 03\n' >> toutiao-backend/main.py
```

实测 real 为 6.883 秒，pipeline_exit=0。复制 uv、设置工作目录、复制依赖声明和执行 uv sync 四步均显示 CACHED。最后的 COPY . . 显示 DONE 0.0s，表示执行时间短于显示精度。导出耗时 0.2 秒。镜像磁盘占用 525 MB，内容大小 120 MB。全机构建缓存为 588.4 MB（15 条）。

本次验证了单独修改 main.py 可以复用依赖层。相较第二次多用 0.748 秒，其中 uv 镜像元数据加载由 5.2 秒变为 5.9 秒，不能把差值直接算作源码复制耗时。

- 镜像 ID 为 `sha256:e8b6c5474623ddd82e19739b091e4939814b0c80c43bcdad9048fc9e1705e098`，包含实验注释。恢复源码后应重新构建再部署。
- 原始日志为 `~/buildpilot-labs/logs/backend-build-03.log`，SHA-256 为 `84117a0da6cd7363e5d3952e0d2c7034b5fb7544b71657f83ed73b171ef57f3b`。

## 第 4 次构建（2026-12-28 22:31，UTC+8）

确认第 3 轮注释已移除。对比提交 `e1a80c7`，唯一差异与以下命令追加的内容逐字节一致。

```bash
printf '\n# BuildPilot cache experiment 04\n' >> toutiao-backend/pyproject.toml
```

日志记录 pipeline_exit=0。复制 uv 和 WORKDIR 命中缓存。从复制依赖文件开始，后续步骤重新执行。镜像磁盘占用 525 MB，内容大小 120 MB。全机构建缓存 871.5 MB（18 条），其中可回收 346.6 MB。

- 镜像 ID 为 `sha256:2edb914c5b49df17d541d3b7502bd6628e25ff819a77613ab26a9b6c5fd3a88e`。部署前需恢复 pyproject.toml 并重新构建。
- 原始日志为 `~/buildpilot-labs/logs/backend-build-04.log`，SHA-256 为 `25281421322cdcb0f91fb4133344c931b4f180a7d5f130a645a6fc0e2c9614cc`。

## 后端复现与对照

在相同提交和配置的项目根目录用 Bash 执行。首次构建可在独立、无已有构建缓存的构建机上复现。保留缓存且不修改代码时，下面的命令测量第二次构建。每次使用新的日志文件名。

```bash
mkdir -p ~/buildpilot-labs/logs
set -o pipefail
log=~/buildpilot-labs/logs/backend-build-$(date +%Y%m%d-%H%M%S).log
{ time docker compose --progress=plain build backend; } 2>&1 | tee "$log"
rc=$?
printf 'pipeline_exit=%s\n' "$rc" | tee -a "$log"
docker images toutiao-backend
docker system df
```

首次耗时包含网络访问。BuildKit 部分步骤并行，以 real 比较总耗时。镜像和缓存可能共享数据，不将两者相加估算磁盘增量。单次结果不代表稳定平均值。

## BP-001 前端构建时 npm ci 长时间无进展

默认构建的 npm ci 运行超过 6 分 25 秒时仍未完成。第二次通过临时 Compose 覆盖文件将 frontend.build.network 设为 host，复用了部分缓存。总耗时 21.557 秒，其中 npm ci 11.7 秒，npm run build 6.2 秒。日志显示 Built，未记录退出码。镜像 02c0be9d1631 占用 103 MB，静态目录 608 KiB，index.html 非空。首次没有完整耗时，无法计算加速比。

构建机原始日志位于 ~/buildpilot-labs/logs/frontend-build-01.log 和 frontend-build-02.log。

复测发现，默认 bridge 上的容器无法访问网关 172.17.0.1。即使容器运行中，docker0 也缺少预期的 172.17.0.1/16，宿主机将到 172.17.0.2 的流量路由至 ens33。临时自定义桥接网络可直接查询同一 DNS 服务器 192.168.111.2 并访问 npm HTTPS。已清理诊断容器和临时网络。

执行 `sudo systemctl restart docker` 后，docker0 恢复 172.17.0.1/16。默认 bridge 上的临时容器能解析 registry.npmjs.org、ping 通网关并从 https://registry.npmjs.org/vue 收到 HTTP 200。容器运行时，宿主机到 172.17.0.2 的路由指向 docker0。容器退出后网桥从 UP 回到 DOWN，IPv4 地址仍在。已清理临时容器。

### 第三次构建通过恢复验证

在提交 `e1a80c7` 上使用默认 Compose 配置，未加载临时 host 覆盖文件。第三次构建日志显示步骤 12 的 `npm ci` 实际执行了 11.1 秒，步骤 14 的 `npm run build` 执行了 6.4 秒，整体耗时 22.194 秒，管道退出码为 0。两次成功构建的缓存条件不同，不能据此比较网络模式的性能。

日志导出摘要与本机镜像 `toutiao-frontend:local` 的 ID 前缀 `9e059b0b46e4` 一致。磁盘占用 103 MB，内容大小 29 MB，静态目录 608 KiB，index.html 非空。默认 bridge 上的临时容器访问 npm 再次返回 HTTP 200。故障已恢复，docker0 地址丢失的触发原因尚未确定。

原始日志位于构建机 `~/buildpilot-labs/logs/frontend-build-03.log`，SHA-256 为 `e2d02b6cf6ab326348a20defb1bf0968a24eb283c63deb1148b0fb55165ea3a3`。
