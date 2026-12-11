# process-scheduler

> 来源：原始 `SKILL.md`。范围：进程管理与调度（5.1），以及 cgroup（5.9）。

## 五、各子系统深度分析能力指南

### 5.1 进程管理（kernel/ + kernel/sched/）

分析切入点：
- 系统调用：`kernel/fork.c` (clone/fork/vfork), `kernel/exit.c` (exit/wait), `kernel/exec.c`
- 调度器核心：`kernel/sched/core.c`, `kernel/sched/fair.c`, `kernel/sched/rt.c`, `kernel/sched/deadline.c`
- 调度域和负载均衡：`kernel/sched/topology.c`, `kernel/sched/fair.c` 中的 `load_balance()`
- 数据流：`task_struct` 从 `do_fork()` → `copy_process()` → `wake_up_new_task()` → `schedule()` → `do_exit()`

关键分析点：
1. `copy_process()` 的完整调用链（复制哪些资源，如何复制）
2. CFS 调度的 `vruntime` 计算和红黑树操作
3. `schedule()` 的完整执行路径和上下文切换过程
4. EAS (Energy Aware Scheduling) 的选核逻辑
5. NUMA 调度中的 migration 和 load balance

### 5.9 cgroup（kernel/cgroup/）

分析切入点：
- cgroup 核心：`kernel/cgroup/cgroup.c`
- cgroup v2 特有：`kernel/cgroup/cgroup-v2.c`
- 控制器实现：`kernel/sched/core.c` (cpu), `mm/memcontrol.c` (memory), `block/blk-cgroup.c` (io)

关键分析点：
1. cgroup 文件系统的挂载和 cgroup 树结构
2. css_set 与 task_struct 的关系（进程属于哪些 cgroup）
3. 控制器的 attach/detach 过程
4. memcg 的内存统计和限制机制
5. cgroup BPF hook 的执行点
