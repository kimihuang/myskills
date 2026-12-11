---
name: quantum-docker-build
description: Project-specific knowledge for the quantum_yocto Docker build entry. This skill should be used when a task involves the Docker bitbake wrapper in build/docker_build.sh, Dockerfile hash-label auto rebuild, quantum_docker_status output, QUANTUM_BUILD_BACKEND selection, container mounts/cache, or judging whether a past build ran in Docker. It covers only this project's build entry behavior and hands off general Yocto/BitBake concepts to yocto-expert, QEMU boot to qemu-boot-verification, BitBake task failures to bitbake-failure-diagnosis, and final evidence verdicts to verification-gate-expert.
---

# Quantum Docker Build

## Overview

Provide accurate, source-verified knowledge for the `quantum_yocto` Docker build entry: src stays on the host, the Docker image supplies build dependencies, and all BitBake targets go through a shell wrapper. Consume only the reference that matches the question; keep this entry file lean.

## Scope and Boundaries

Handle in this skill:

- `build/docker_build.sh` wrapper behavior: backend selection, image rebuild decisions, container arguments, status fields.
- `docker/Dockerfile` sha256 label mechanism and image staleness.
- Determining whether a previous build used Docker.
- Cache directory semantics and Docker-unavailable behavior.

Hand off explicitly:

- General Yocto/BitBake concepts, recipe/layer/machine configuration → `yocto-expert`.
- Board profile, lunch, generated `board.conf`, path conventions → `quantum-yocto-project-expert`.
- QEMU boot validation and `qemu_boot` → `qemu-boot-verification`.
- BitBake task failures and fetch/compile errors → `bitbake-failure-diagnosis`.
- Final PASS/FAIL evidence gate → `verification-gate-expert`.

## Core Workflow

1. Determine the actual project root from the current environment (`build/envsetup.sh` sets `PROJECT_ROOT` from `pwd`) and confirm `build/docker_build.sh` and `docker/Dockerfile` exist there; do not assume a fixed checkout path.
2. Read the matching reference from the index below before answering or acting.
3. When the question concerns live behavior, re-read `build/docker_build.sh` and `build/envsetup.sh` to verify function names, variables, and status fields against current source.
4. Report with code-level evidence: exact function names, environment variables, label key, and status field names. Avoid generic Docker or Yocto advice that belongs to other skills.
5. If the request is outside scope, name the owning skill and stop instead of duplicating its guidance.

## References

Read one reference per task; load more only when the task spans areas.

- `references/docker-build-entry.md` — envsetup load order, `bitbake()` wrapper, `QUANTUM_BUILD_BACKEND` branches, container mounts, UID/GID, TTY and proxy passthrough.
- `references/hash-label-rebuild.md` — Dockerfile sha256 computation, image label key, rebuild decision branches, `docker build --label` mechanics, future `COPY`/`ADD` risk.
- `references/status-troubleshooting.md` — `quantum_docker_status` fields, stale logic, Docker-unavailable behavior, missing label/image, install failure, cache directories.
- `references/verification-checklist.md` — verified evidence and repeatable checks for rebuild branches and BitBake passthrough.

## Constraints

- Treat this skill as documentation only: no scripts, no assets, no zip packaging, no changes to the quantum_yocto source tree.
- Never assert a function name, variable, path, or status field without checking the current `build/docker_build.sh`.
- Do not modify `docker/Dockerfile` business content when verifying this entry.
- Keep QEMU boot out of scope; it runs on the host via `qemu_boot`, not through Docker.
