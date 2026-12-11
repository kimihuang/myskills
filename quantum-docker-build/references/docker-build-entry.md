# Docker 构建入口

## 加载顺序

- `build/envsetup.sh` 设置 `PROJECT_ROOT="$(pwd)"`，因此必须从工程根目录 `/home/lion/workdir/sourcecode/quantum_yocto` 执行 `source build/envsetup.sh`。
- 加载顺序：`list_boards.sh` → `lunch.sh` → `docker_build.sh`。`docker_build.sh` 必须在 `lunch.sh` 之后加载，因为它消费 `lunch` 导出的 `BOARD_NAME` 与 `YOCTO_BUILD`。
- `build/bitbake` 脚本保留原有 menuconfig 包装逻辑；`docker_build.sh` 定义的 shell 函数 `bitbake()` 会覆盖 PATH 中的同名脚本，容器内 `QUANTUM_DOCKER_INSIDE=1` 时不重复定义 wrapper。

## 后端选择

`QUANTUM_BUILD_BACKEND` 默认为 `auto`，支持三种取值，行为来自 `bitbake()` 的 case 分支：

| 取值 | 行为 |
|---|---|
| `native` | 直接 `command bitbake "$@"`，不检测 Docker。 |
| `docker` | 先 `quantum_docker_ensure`；失败则输出提示并返回 1，不回退原生。 |
| `auto` | 先尝试 Docker；仅当基础设施不可用或镜像重建失败时回退原生。BitBake 任务本身失败时直接返回码，不重复原生构建。 |
| 其他值 | 输出未知后端提示，走原生 bitbake。 |

Docker 探测由 `quantum_docker_detect()` 完成：直接 `docker info`，失败时尝试 `sudo -n docker info`。探测失败后 `quantum_docker_install()` 尝试非交互安装 `docker.io`（root 或 sudo-nopasswd）；`QUANTUM_SKIP_DOCKER_INSTALL=1` 可禁止安装并直接返回失败。

## 容器执行语义

`quantum_docker_run_bitbake()` 在 `BOARD_NAME` 为空时返回 2，并提示先执行 `lunch <board>`。随后：

- `quantum_docker_prepare_dirs` 创建 `out/`、`downloads/`、`sstate-cache/`。
- `--user "$(id -u):$(id -g)"` 映射当前 UID/GID，避免产物被 root 所有。
- `-e HOME=/tmp`、`-e TERM=...`、`-e QUANTUM_DOCKER_INSIDE=1`、`-e QUANTUM_BOARD=$BOARD_NAME`。
- `-w "$PROJECT_ROOT"`；工程根只读挂载到同一绝对路径，`out/`、`downloads/`、`sstate-cache/` 分别可写挂载到同一绝对路径。
- 宿主 stdin 为 TTY 时追加 `-it`，保证 menuconfig 等交互场景可用。
- 透传 `http_proxy`、`https_proxy`、`no_proxy` 及大写同名变量（非空时）。
- 容器内执行：`source build/envsetup.sh` → `lunch "$QUANTUM_BOARD"` → `cd "$YOCTO_BUILD"` → `exec bitbake "$@"`。

## 同路径挂载为何重要

`quantum_layers/meta-quantum/conf/templates/default/local.conf.sample`（`envsetup.sh` 中的 `YOCTO_TEMPLATE`）定义了 `DL_DIR="${TOPDIR}/../../../downloads"`、`SSTATE_DIR="${TOPDIR}/../../../sstate-cache"`，依赖 `TOPDIR` 与工程根在容器内外一致。挂载点与宿主绝对路径相同，保证缓存复用和所有 board 的相对解析成立。

## 边界

- 镜像包含依赖环境，不 COPY 源码；源码始终在宿主本地。
- QEMU 启动验证（`qemu_boot` / `scripts/qemu-boot.sh`）走宿主，不属于本入口。
- 通用 Yocto/BitBake 概念、recipe、machine 配置不属于本 skill；转交 `yocto-expert` 或 `quantum-yocto-project-expert`。
