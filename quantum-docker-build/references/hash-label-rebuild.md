# Dockerfile hash 与镜像自动重建

## 关键变量与路径

- `QUANTUM_DOCKERFILE` 默认为 `$PROJECT_ROOT/docker/Dockerfile`，可由环境变量覆盖。
- `QUANTUM_DOCKER_CTX` 默认为 `$PROJECT_ROOT/docker`。
- `QUANTUM_DOCKER_IMAGE` 默认为 `quantum-yocto-build:ubuntu24.04`。
- label key 固定为 `quantum.dockerfile.sha256`。
- 当前基线 hash（本次验证时）：`f6390d5debb1a7335935082abdd02070bc5a77d9630b40a7bd090342582efcb1`。

## hash 计算

`quantum_docker_dockerfile_sha <path>`：

- 参数缺省时使用 `$QUANTUM_DOCKERFILE`。
- 文件不存在返回 1，不输出 hash。
- 命令：`sha256sum "$dockerfile" 2>/dev/null | awk '{print $1}'`。

只 hash `docker/Dockerfile` 的依据：当前 Dockerfile 没有 `COPY` 或 `ADD`，构建上下文没有其他输入文件影响镜像内容。若未来 Dockerfile 引入本地文件复制，必须扩展 hash 范围（例如 hash 整个 `docker/` 目录），否则本地文件变化不会触发重建。

## 镜像 label 读取

`quantum_docker_image_sha()`：

```bash
"${QUANTUM_DOCKER_PREFIX[@]}" docker image inspect \
    --format '{{index .Config.Labels "quantum.dockerfile.sha256"}}' \
    "$QUANTUM_DOCKER_IMAGE" 2>/dev/null
```

镜像不存在或 label 缺失时返回 1，输出为空；`case ''|'<no value>')` 显式过滤模板空值，避免空字符串被误判为一致。调用前必须确保 `quantum_docker_detect()` 已设置 `QUANTUM_DOCKER_PREFIX`。

## 重建决策（`quantum_docker_ensure()`）

1. `QUANTUM_BUILD_BACKEND=native` 时直接返回 1。
2. Docker 探测/安装失败时返回 1，由 `bitbake()` 决定回退或报错。
3. 计算当前 Dockerfile hash；失败（文件缺失）时输出提示并返回 1。
4. 读取镜像 label；若非空且等于当前 hash，直接返回 0，完全跳过 `docker build`。
5. 否则重建：
   - label 有旧值：`Dockerfile changed (image=... current=...); rebuilding image`。
   - 镜像存在但无 label：`Docker image lacks hash label; rebuilding image`。
   - 镜像不存在：`Building Docker image '...' from '...'`。
6. 构建命令：

```bash
"${QUANTUM_DOCKER_PREFIX[@]}" docker build \
    --label "quantum.dockerfile.sha256=$wanted_sha" \
    -f "$QUANTUM_DOCKERFILE" \
    -t "$QUANTUM_DOCKER_IMAGE" \
    "$QUANTUM_DOCKER_CTX"
```

构建失败输出 `Docker image build failed` 并返回 1；成功返回 0。Docker layer cache 保留：只有 Dockerfile 指令层变化才失效，仅 label 变化不会重新执行 `apt-get` 等昂贵步骤。

## 为什么用 image label 而不是工程内记录文件

状态存储在镜像自身，删除 `out/`、切换工作目录或多 tag 场景都不会丢失；`.gitignore` 变化不会影响 label。首次改造后旧镜像没有 label，会触发一次重建，这是预期行为。

## 调用链

`bitbake <target>` → `bitbake()` → `quantum_docker_ensure()`（hash 检查/重建）→ `quantum_docker_run_bitbake()`（容器内 lunch + 真实 BitBake）。hash 检查发生在 BitBake 执行前；不改 target 透传语义。
