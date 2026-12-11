# 状态查询与故障排查

## `quantum_docker_status` 字段

字段来自 `build/docker_build.sh` 的 `quantum_docker_status()`，按输出顺序解释：

| 字段 | 含义 |
|---|---|
| `backend` | 当前 `QUANTUM_BUILD_BACKEND`（auto/docker/native）。 |
| `image` | 当前镜像 tag `QUANTUM_DOCKER_IMAGE`。 |
| `board` | `BOARD_NAME`；未执行 lunch 时为 `<unset>`。 |
| `project_root` | `PROJECT_ROOT`，应为工程根目录。 |
| `dockerfile` | `QUANTUM_DOCKERFILE` 绝对路径。 |
| `dockerfile_sha256` | 当前 Dockerfile 的 sha256；文件缺失时为 `<unavailable>`。 |
| `docker` | `available cmd=docker` 或 `available cmd=sudo -n docker`；不可用时为 `unavailable`。 |
| `image_state` | `present`、`missing` 或 `unknown`（Docker 不可用时）。 |
| `image_sha256` | 镜像 label 中的 hash；无 label 为 `<none>`，Docker 不可用为 `<unknown>`。 |
| `image_stale` | `no`（label 与当前 hash 一致）、`yes`（不一致/缺失/镜像不存在）、`unknown`（Docker 不可用或 Dockerfile 不可读）。 |

注意：即使 Docker 不可用，函数仍会先计算并显示 `dockerfile_sha256`，随后显示 `docker=unavailable`、`image_state=unknown`、`image_stale=unknown`。

## 常见场景

### 旧镜像没有 label

现象：`image_state=present`、`image_sha256=<none>`、`image_stale=yes`。下次 `bitbake` 时 `quantum_docker_ensure()` 输出 `Docker image lacks hash label; rebuilding image` 并重建一次。

### Dockerfile 被修改

现象：`dockerfile_sha256` 变化，`image_sha256` 仍是旧值，`image_stale=yes`。`quantum_docker_ensure()` 输出 `Dockerfile changed (...); rebuilding image`。验证完成后用 `sha256sum docker/Dockerfile` 与状态字段交叉核对。

### 镜像不存在

现象：`image_state=missing`、`image_sha256=<none>`、`image_stale=yes`。`quantum_docker_ensure()` 输出 `Building Docker image ...`。可用临时 tag（如 `quantum-yocto-build:hash-smoke-missing`）复现，验证后删除 tag。

### hash 一致

现象：`image_stale=no`，`image_sha256` 与 `dockerfile_sha256` 相同。此时 `quantum_docker_ensure()` 无任何 note 输出，`docker build` 被完全跳过。

### Docker 不可用

现象：`docker=unavailable`、`image_state=unknown`、`image_stale=unknown`、`image_sha256=<unknown>`，但 `dockerfile_sha256` 正常显示。`auto` 模式下 `bitbake` 回退原生；`docker` 强制模式返回 1。若未设置 `QUANTUM_SKIP_DOCKER_INSTALL=1`，`quantum_docker_install()` 会尝试非交互安装；无 root/sudo-nopasswd 权限时安装失败并输出提示。

### BOARD_NAME 为空

`quantum_docker_run_bitbake()` 返回 2，提示 `run 'lunch <board>' first`。先执行 `source build/envsetup.sh && lunch <board>`。

## 判断一次构建是否走过 Docker

从构建目录日志取证（不要仅凭终端历史判断）：

- `bitbake-cookerdaemon.log` 中出现 `'QUANTUM_DOCKER_INSIDE': '1'` 与 `'HOME': '/tmp'`。
- `monitor_disk.log` 中出现 `overlay:` 文件系统。
- 容器入口 note 形如 `[quantum-docker] backend=docker image=... board=... args=...`。

这些证据由 `docker run -e QUANTUM_DOCKER_INSIDE=1 -e HOME=/tmp` 与容器 overlay 文件系统自然产生。

## 缓存目录语义

- `out/<board>/yocto` 为 TOPDIR；`out/`、`downloads/`、`sstate-cache/` 均为工程根下被 `.gitignore` 忽略的共享目录。
- 容器以同一绝对路径挂载这些目录，删除 `out/` 后 BitBake 任务会重跑，但 `downloads/` 与 `sstate-cache/` 仍可复用。
- 镜像重建（hash 变化）不会清掉这些目录；只有 Dockerfile 指令层变化才影响镜像本身。

## 排查顺序建议

1. `quantum_docker_status` 先看 backend、docker 可用性、image_state 与 stale。
2. `sha256sum docker/Dockerfile` 与状态中的两个 hash 交叉比对。
3. 需要重建时先确认是否期望变更 Dockerfile；复验时用临时注释，验证后恢复。
4. BitBake 任务本身失败时转交 `bitbake-failure-diagnosis`，不要在 Docker 入口反复重试。
