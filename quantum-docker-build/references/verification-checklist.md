# 验证清单与已验证证据

本文件记录 hash label 改造后的运行时证据与可复验步骤。复验时使用工程根 `/home/lion/workdir/sourcecode/quantum_yocto`，不要修改 `docker/Dockerfile` 业务内容；临时注释验证后必须移除。

## 基线

- 基线 Dockerfile hash：`f6390d5debb1a7335935082abdd02070bc5a77d9630b40a7bd090342582efcb1`。
- 基线镜像：`quantum-yocto-build:ubuntu24.04`。
- label key：`quantum.dockerfile.sha256`。
- 语法检查：`bash -n build/docker_build.sh` 输出 `SYNTAX_OK`，IDE lint 0 诊断。

## 四分支验证

### 1. 旧镜像无 label → 重建

复验：找到无 label 的镜像，执行：

```bash
source build/envsetup.sh >/dev/null 2>&1
quantum_docker_status
quantum_docker_ensure
quantum_docker_status
```

期望证据：重建前 `image_sha256=<none>`、`image_stale=yes`；ensure 输出 `Docker image lacks hash label; rebuilding image`；重建后 `image_stale=no` 且两个 hash 一致。

### 2. hash 一致 → 复用

复验：在 hash 一致状态下捕获 ensure 输出：

```bash
out=$(quantum_docker_ensure 2>&1); echo "rc=$? out=[$out]"
```

期望：`rc=0` 且 `out=[]`，无 `docker build` 输出。

### 3. Dockerfile 变更 → 重建

复验：在 `docker/Dockerfile` 末尾临时追加注释，然后执行 status 与 ensure；验证后移除注释并再次 ensure 恢复。

期望证据：

- 变更后 `dockerfile_sha256` 变化，`image_sha256` 仍为旧值，`image_stale=yes`。
- ensure 输出 `Dockerfile changed (image=<old> current=<new>); rebuilding image`。
- 重建后 `image_stale=no` 且 label 更新为新 hash。
- 恢复注释后 hash 回到基线，状态再次 `image_stale=no`，`git diff -- docker/Dockerfile` 为空。

### 4. 镜像不存在 → 构建

复验：使用临时 tag 避免触碰主镜像：

```bash
export QUANTUM_DOCKER_IMAGE=quantum-yocto-build:hash-smoke-missing
quantum_docker_status    # image_state=missing
quantum_docker_ensure    # Building Docker image ...
quantum_docker_status    # image_state=present, image_stale=no
docker image inspect --format '{{index .Config.Labels "quantum.dockerfile.sha256"}}' "$QUANTUM_DOCKER_IMAGE"
docker image rm -f "$QUANTUM_DOCKER_IMAGE"
```

期望：直接 inspect 输出当前 Dockerfile hash；临时 tag 已删除。

## 状态与入口回归

### Docker 不可用分支

用 stub 脚本模拟（验证后删除临时目录）：

```bash
tmpdir=$(mktemp -d)
printf '#!/bin/sh\nexit 1\n' > "$tmpdir/docker"
printf '#!/bin/sh\nexit 1\n' > "$tmpdir/sudo"
chmod +x "$tmpdir/docker" "$tmpdir/sudo"
PATH="$tmpdir:$PATH" bash -c 'source build/envsetup.sh >/dev/null 2>&1; quantum_docker_status'
rm -rf "$tmpdir"
```

期望：仍显示 `dockerfile_sha256`，同时 `docker=unavailable`、`image_state=unknown`、`image_stale=unknown`。

### BitBake 入口透传

```bash
source build/envsetup.sh >/dev/null 2>&1
lunch quantum_qemu_debug >/dev/null 2>&1
bitbake --version
bitbake -e | grep -m1 '^MACHINE='
QUANTUM_BUILD_BACKEND=native bitbake --version
```

期望：`BitBake Build Tool version 2.20.0`，`MACHINE="quantum-qemuarm64"`，native 模式输出 `backend=native` 且版本一致。入口 note 显示 `args=--version`，说明 target 透传未被 wrapper 改写。

## 失败模式扫描要点

- 所有验证命令退出码应为 0；检查 ensure 的 rc 与 note 输出，不只看退出码。
- Docker build 日志不得含 `ERROR`；layer 命中时 `RUN apt-get ...` 显示 `CACHED` 属正常。
- 临时注释、临时 tag、stub 目录必须清理；`docker/Dockerfile` git diff 必须为空。
- 最终主镜像 label 应与当前 Dockerfile hash 完全一致，`image_stale=no`。
- 最终证据判定转交 `verification-gate-expert`。
