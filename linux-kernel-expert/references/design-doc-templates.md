# design-doc-templates

> 来源：原始 `SKILL.md`。范围：模块架构分析输出模板，以及内核代码注释规范（Doxygen/kernel-doc）。

## 三、模块架构分析输出模板

分析任何内核模块时，按以下模板输出架构文档：

```markdown
# <模块名称> 架构分析

## 1. 模块概述
- **内核版本**：<version>
- **代码位置**：<source file paths>
- **核心功能**：<1-2 句话描述>
- **配置宏**：<相关 Kconfig 选项>

## 2. 文件索引
| 文件 | 功能 |
|------|------|
| xxx.c | 核心实现 |
| xxx.h | 数据结构定义 |

## 3. 模块架构

### 3.1 架构总览（ASCII 图）
<绘制模块的分层架构或数据流图>

### 3.2 核心数据结构
<逐成员分析核心结构体，标注每个成员的用途>

### 3.3 关键函数
<列出关键函数及其功能，标注调用关系>

## 4. 核心流程分析

### 4.1 初始化流程
<从 initcall 到就绪的完整调用链>

### 4.2 核心数据流程
<核心功能的代码路径分析>

### 4.3 异常/错误路径
<错误处理和异常路径分析>

## 5. 模块间接口
<该模块暴露的接口和被哪些模块依赖>

## 6. 关键设计要点
<列出源码中体现的关键设计决策>
```

---

## 四、内核代码注释规范

在为内核源码添加注释时，遵循 **kernel-doc** 格式（Linux 内核标准文档格式）：

### 4.1 文件头注释（Doxygen 兼容）

```c
/**
 * @file process.c
 * @brief 进程管理核心实现
 *
 * 本文件实现了 Linux 进程管理的核心功能，包括进程创建（fork/exec）、
 * 进程终止（exit）、进程调度入口（schedule）、等待队列机制等。
 *
 * @note 本文件中的函数是内核最核心的代码路径之一，修改需慎重。
 */
```

### 4.2 函数注释（kernel-doc 格式）

```c
/**
 * do_fork - 创建子进程
 * @clone_flags: 控制克隆行为的标志位组合（CLONE_*/CLONE_NEW* 等）
 * @stack_start: 子进程栈的起始地址
 * @stack_size: 子进程栈的大小（未使用时传 0）
 * @parent_tidptr: 指向父进程中存放子进程 TID 的用户空间指针
 * @child_tidptr: 指向子进程中存放自己 TID 的用户空间指针
 *
 * 根据 clone_flags 创建新的进程。这是 fork()/vfork()/clone() 系统调用
 * 的公共后端，统一处理进程创建的各个分支。
 *
 * 调用链: do_fork -> copy_process -> wake_up_new_task
 *
 * Return: 0 时返回子进程 PID；负值为错误码
 *
 * Context: 进程上下文，可睡眠
 */
static long do_fork(unsigned long clone_flags, unsigned long stack_start,
                    unsigned long stack_size, int __user *parent_tidptr,
                    int __user *child_tidptr)
```

### 4.3 结构体注释（kernel-doc 格式）

```c
/**
 * struct task_struct - 进程描述符
 *
 * 每个进程在内核中都有一个 task_struct 实例，包含进程的完整状态信息。
 * 这是内核中最大、最复杂的数据结构之一，贯穿所有子系统。
 *
 * 分配：copy_process() -> dup_task_struct()
 * 释放：__put_task_struct() -> free_task_struct()
 */
struct task_struct {
    /**
     * @state: 进程运行状态
     *
     * 有效值：
     * - TASK_RUNNING: 可运行或正在运行
     * - TASK_INTERRUPTIBLE: 可中断睡眠
     * - TASK_UNINTERRUPTIBLE: 不可中断睡眠
     * - __TASK_STOPPED: 被停止
     * - __TASK_TRACED: 被调试器跟踪
     * - EXIT_ZOMBIE: 僵尸状态（已退出但等待父进程回收）
     * - EXIT_DEAD: 最终状态
     *
     * 修改：通过 set_current_state()、set_task_state() 设置
     */
    volatile long state;

    /** @stack: 进程内核栈指针，指向 thread_info 或独立的栈 */
    void *stack;

    /**
     * @usage: 引用计数
     *
     * 使用 get_task_struct()/put_task_struct() 增/减引用计数。
     * 当计数归零时释放 task_struct。
     */
    refcount_t usage;

    /** @flags: 进程标志位（PF_*），控制进程行为和内核决策 */
    unsigned int flags;

    /**
     * @prio: 动态优先级
     *
     * CFS 调度器中，100～139 为实时任务（映射为 0～99 RT prio），
     * 100～139 由 nice 值和负载动态计算。值越小优先级越高。
     */
    int prio;

    /** @tasks: 链接所有进程的循环链表节点（init_task 为链表头） */
    struct list_head tasks;

    /**
     * @mm: 进程地址空间描述
     *
     * 指向 mm_struct 结构体，包含进程的用户态虚拟地址空间映射。
     * 内核线程（kthread）为 NULL，借用前一个用户进程的 mm。
     */
    struct mm_struct *mm;

    /** @active_mm: 当前活跃的地址空间（内核线程借用时有效） */
    struct mm_struct *active_mm;

    /** @pid: 全局进程 ID */
    pid_t pid;

    /** @tgid: 线程组 ID（主线程的 PID） */
    pid_t tgid;

    /** @real_parent: 原始父进程（fork 该进程的进程） */
    struct task_struct __rcu *real_parent;

    /** @parent: 当前父进程（可能被 ptrace 改变） */
    struct task_struct __rcu *parent;

    /** @children: 子进程链表头 */
    struct list_head children;

    /** @sibling: 兄弟进程链表节点 */
    struct list_head sibling;

    /** @files: 打开文件表指针（struct files_struct） */
    struct files_struct *files;

    /**
     * @nsproxy: 命名空间代理
     *
     * 指向 nsproxy 结构体，包含进程所属的所有命名空间
     * (UTS/IPC/MNT/PID/NET/USER/CGROUP/TIME)。
     */
    struct nsproxy *nsproxy;

    /** @signal: 信号描述符 */
    struct signal_struct *signal;

    /** @sighand: 信号处理表 */
    struct sighand_struct *sighand;
};
```

### 4.4 关键逻辑注释示例

```c
/*
 * 进程调度入口 - schedule()
 *
 * 选择下一个可运行进程并切换上下文。这是内核最核心的函数之一，
 * 在以下场景被调用：
 * 1. 显式调用 schedule()（如等待条件时）
 * 2. 系统调用返回时检查 need_resched 标志
 * 3. 中断返回时检查 need_resched 标志（preempt_schedule_irq）
 *
 * 调用者必须持有 rq->lock（通过 pick_next_task 或 __schedule 的锁传递）。
 */
static void __sched __schedule(unsigned int sched_mode)
{
    struct task_struct *prev, *next;
    struct rq *rq;
    int cpu;

    cpu = smp_processor_id();
    rq = cpu_rq(cpu);
    prev = rq->curr;

    // ... 核心调度逻辑 ...

    /*
     * context_switch 执行实际的地址空间和寄存器切换：
     * 1. switch_mm() 切换虚拟地址空间（ARM64: 设置 TTBR0_EL1 + TLBI + ASID）
     * 2. switch_to() 切换任务上下文（ARM64: cpu_switch_to 实现寄存器/栈指针切换）
     *
     * 注意: 从 CPU 视角，context_switch 不会返回当前进程；
     * 当进程被重新调度回来时，它从 switch_to() 之后继续执行。
     */
    context_switch(rq, prev, next, &rf);
}
```

---
