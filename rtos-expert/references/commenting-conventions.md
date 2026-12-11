# RTOS 代码注释规范

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。

## 四、RTOS 代码注释规范

### 4.1 文件头注释

```c
/**
 * @file zephyr/kernel/sched.c
 * @brief Zephyr RTOS 调度器核心实现
 *
 * 本文件实现了 Zephyr 的基于优先级的抢占式调度器。
 * 调度器使用红黑树（rb-tree）管理就绪线程就绪队列，
 * 通过元闰轮（Meta-IRQ）和线程抢占实现实时调度。
 *
 * @note 调度器入口函数 z_swap() 是关键路径，执行频率高，需保持精简。
 * @note 调度器在 SMP 下有每 CPU 就绪队列 (struct _cpu) 和全局调度域的概念。
 *
 * @see struct k_thread, struct _ready_q, include/zephyr/kernel.h
 */
```

### 4.2 函数注释（kernel-doc 风格）

```c
/**
 * @brief 创建并初始化一个 Zephyr 线程
 *
 * 分配线程栈空间（或使用预分配栈），初始化线程控制块，
 * 设置入口函数和参数，将线程加入就绪队列。
 *
 * @param new_thread 指向线程控制块的指针（输出参数）
 * @param stack      线程栈空间指针（NULL 表示使用 k_thread_stack_alloc 动态分配）
 * @param stack_size 栈大小（字节）。会根据架构要求进行对齐。
 * @param entry      线程入口函数
 * @param p1         传递给入口函数的参数1
 * @param p2         传递给入口函数的参数2
 * @param p3         传递给入口函数的参数3
 * @param prio       线程优先级（数值越小优先级越高）。负数表示协作线程。
 * @param options    创建选项：K_ESSENTIAL/K_FP_REGS/K_USER/K_INHERIT_PERMS
 * @param delay      启动延迟：K_NO_WAIT 立即运行 / K_FOREVER 需外部启动 /
 *                   非零值表示延迟指定时间后自动启动
 *
 * @return 线程 ID（与 new_thread 指针相同）；错误时返回负值错误码
 *
 * @note 线程创建后处于挂起状态，需调用 k_thread_start() 或等待 delay 超时后
 *       自动开始运行。
 * @note 用户态线程（K_USER 选项）需要额外的权限检查和内存域配置。
 *
 * @warning 在 SMP 系统上，k_thread_create 可在任何 CPU 上被调用，
 *          但线程将在第一次被调度时确定 home CPU。
 *
 * @see k_thread_start(), k_thread_abort(), k_thread_join()
 * @since 1.0
 */
k_tid_t k_thread_create(struct k_thread *new_thread,
                         k_thread_stack_t *stack,
                         size_t stack_size,
                         k_thread_entry_t entry,
                         void *p1, void *p2, void *p3,
                         int prio, uint32_t options, k_timeout_t delay);
```

### 4.3 结构体注释示例

```c
/**
 * @brief Zephyr 线程控制块
 *
 * 每个线程在内核中对应一个 k_thread 实例，是调度、同步、
 * 超时的核心数据结构。线程的生命周期从 k_thread_create 开始，
 * 到 k_thread_abort（正常退出）或线程入口函数返回（隐式 abort）结束。
 *
 * @details
 * 线程状态转换：
 * @dot
 * digraph thread_states {
 *     NEW -> SUSPENDED [label="k_thread_create()"];
 *     SUSPENDED -> READY [label="k_thread_start() 或 delay 超时"];
 *     READY -> RUNNING [label="调度器选中"];
 *     RUNNING -> READY [label="时间片用完 或 被抢占"];
 *     RUNNING -> SUSPENDED [label="k_sleep/k_sem_take 等阻塞操作"];
 *     RUNNING -> DEAD [label="线程入口返回 或 k_thread_abort()"];
 *     DEAD -> SUSPENDED [label="k_thread_create() 复用 TCB"];
 * }
 * @enddot
 */
struct k_thread {
    /** @private 线程栈信息（包含栈起始地址、大小、MPU 区域等） */
    struct _thread_stack_info stack_info;

    /**
     * @brief 线程切换时保存的 callee-saved 寄存器快照
     * @private
     *
     * 此成员是 callee_saved 寄存器的第一个元素，
     * 在上下文切换时被 arch_switch() 保存/恢复。
     * 具体寄存器集取决于架构：
     * - ARM: r4-r11, PSP, lr (exc_return)
     * - ARM64: x19-x29, sp, lr
     * - RISC-V: s0-s11, sp, ra
     */
    struct _callee_saved callee_saved;

    /**
     * @brief 线程在就绪队列中的红黑树节点
     * @private
     *
     * 以线程优先级为 key 插入就绪队列的 rb-tree。
     * 调度时通过 rb_next(最小 key) 获取最高优先级线程。
     */
    struct rbnode qnode_rb;

    /** @brief 线程入口函数指针 */
    k_thread_entry_t entry;

    /** @brief 传递给入口函数的用户参数（三个 void* 指针） */
    void *p1, *p2, *p3;

    /** @brief 线程状态位掩码（_THREAD_* 标志组合） */
    uint8_t base_state;

    /** @brief 线程优先级（数值越小优先级越高，负数为协作线程） */
    int8_t prio;

    /** @brief 等待队列链表节点（用于阻塞在信号量/互斥量等对象上） */
    _wait_q_t *pended_on;

    /** @brief 定时超时节点（用于 k_sleep/k_sem_take(K_MSEC(n)) 等超时处理） */
    struct _timeout timeout;

    /** @brief 线程 join 等待者（用于 k_thread_join） */
    struct _thread_join join;

    /** @brief 用户态线程权限位掩码（仅 CONFIG_USERSPACE=y 时有效） */
    uint32_t perm;

    /**
     * @brief 线程栈空间
     * @private
     *
     * 当用户未提供栈空间时，Zephyr 为线程分配栈空间。
     * 包含栈保护区域（CONFIG_THREAD_STACK_MEM_MAPPED_ARCH 和
     * CONFIG_MPU_STACK_GUARD 配置时）。
     */
    k_thread_stack_t *stack;
};
```

### 4.4 ARM 汇编逐行注释规范（FreeRTOS port 示例）

```asm
/**
 * @brief PendSV 异常处理程序（FreeRTOS ARM Cortex-M 上下文切换）
 *
 * PendSV 是 ARM Cortex-M 中优先级最低的异常，用于实现协作式上下文切换。
 * 当 portYIELD() 被调用或 tick 中断检测到更高优先级任务就绪时，
 * 设置 PendSV 挂起位，异常返回后立即进入 PendSV Handler 执行切换。
 *
 * @note 所有实时任务切换都通过 PendSV 实现，保证切换的确定性。
 * @note 进入时处理器已自动保存 R0-R3、R12、LR、PC、xPSR 到任务栈。
 */
xPortPendSVHandler:
    mrs r0, psp                  /* r0 = PSP（当前任务栈指针） */
    isb                          /* 指令同步屏障：确保 PSP 读取完成 */

    ldr r3, =pxCurrentTCB       /* r3 = &pxCurrentTCB（任务控制块指针地址） */
    ldr r2, [r3]                /* r2 = *pxCurrentTCB（当前任务 TCB 指针） */

    stmdb r0!, {r4-r11, r14}    /* 保存 callee-saved 寄存器到任务栈
                                  * r4-r11: 编译器约定由被调用者保存
                                  * r14 (LR): 异常返回地址 (EXC_RETURN)
                                  * r0 递减后指向新栈顶 */

    str r0, [r2]                /* TCB->pxTopOfStack = 当前任务栈顶 */

    stmdb sp!, {r0, r3}         /* 临时保存 r0, r3 到主栈
                                  * 因为接下来要调用 C 函数，可能破坏这些寄存器 */
    mov r0, #configMAX_SYSCALL_INTERRUPT_PRIORITY
    msr basepri, r0             /* BASE[3:0] = 最高屏蔽优先级
                                  * 屏蔽所有优先级 >= configMAX_SYSCALL_INTERRUPT_PRIORITY
                                  * 的中断，相当于退出临界区 */
    dsb                          /* 数据同步屏障：确保 BASEPRI 写入完成 */
    isb                          /* 指令同步屏障：确保后续指令在新 BASEPRI 下执行 */

    bl vTaskSwitchContext        /* 调用 C 函数选择下一个运行的任务
                                  * vTaskSwitchContext 会更新 pxCurrentTCB */

    mov r0, #0
    msr basepri, r0             /* BASEPRI = 0，重新使能所有中断 */

    ldmia sp!, {r0, r3}         /* 恢复 r0, r3 */

    ldr r1, [r3]                /* r1 = 新的 pxCurrentTCB 指针 */
    ldr r0, [r1]                /* r0 = 新任务的栈顶 (pxTopOfStack) */

    ldmia r0!, {r4-r11, r14}    /* 恢复新任务的 callee-saved 寄存器和 EXC_RETURN
                                  * r0 递增后指向新栈顶 */
                                  * 注意：r14 的值决定了异常返回时的模式：
                                  * - 0xFFFFFFFD: 返回 Thread mode, 使用 PSP
                                  * - 0xFFFFFFF1: 返回 Handler mode, 使用 MSP (不应发生) */

    msr psp, r0                 /* PSP = 新任务栈指针 */
    isb                          /* 指令同步：确保 PSP 更新完成 */

    bx r14                      /* 异常返回：
                                  * 硬件自动从 PSP 恢复 R0-R3,R12,LR,PC,xPSR
                                  * 切换到新任务继续执行 */
```

### 4.5 RISC-V 汇编注释规范

```asm
/**
 * @brief RISC-V 机器模式定时器中断处理程序
 *
 * CLINT (Core Local Interruptor) 的 mtime 定时器到达比较值
 * mtimecmp 时触发此中断。这是 RISC-V 平台的 tick 中断源，
 * 等价于 ARM Cortex-M 的 SysTick 中断。
 *
 * @note 进入时 mepc 指向被中断的指令地址。
 * @note mcause 的最高位为 1 表示中断，低 31 位 = 7 表示 Machine Timer Interrupt。
 */
freertos_risc_v_trap_handler:
    addi sp, sp, -(32*4)-(20*4) /* 栈帧空间分配：
                                  * 32*4 = x1-x31 寄存器（8-byte 对齐）
                                  * 20*4 = 额外 MEPC/MSTATUS 等 CSRs */

    /* --- 保存全部 caller-saved 和 callee-saved 寄存器 --- */
    sw x1, 1*4(sp)             /* ra (return address) */
    sw x5, 5*4(sp)             /* t0 (temporary) */
    sw x6, 6*4(sp)             /* t1 */
    sw x7, 7*4(sp)             /* t2 */
    sw x10, 10*4(sp)           /* a0 (function argument/return) */
    sw x11, 11*4(sp)           /* a1 */
    sw x12, 12*4(sp)           /* a2 */
    sw x8, 8*4(sp)             /* s0/fp (saved register/frame pointer) */
    sw x9, 9*4(sp)             /* s1 (saved register) */
    sw x18, 18*4(sp)           /* s2-s11 (saved registers) */
    sw x19, 19*4(sp)
    /* ... s3-s11 ... */

    /* --- 保存关键 CSR --- */
    csrr t0, mepc              /* t0 = mepc (异常返回地址) */
    sw t0, 32*4(sp)            /* 保存 mepc 到栈帧 */

    csrr t0, mstatus           /* t0 = mstatus（全局中断使能、特权级别） */
    sw t0, 33*4(sp)            /* 保存 mstatus */

    /* --- 清除 mtime 中断，设置下次 tick --- */
    csrr t0, mcause            /* t0 = mcause（中断原因寄存器） */
    li t1, 0x80000007          /* t1 = 最高位置1 + 中断码7 = Machine Timer Interrupt */
    bne t0, t1, handle_other   /* 不是定时器中断则跳转其他处理 */

    /* 重新设置 mtimecmp = mtime + tick_cycle_count */
    la t0, mtimecmp_addr
    la t1, mtime_addr
    lw t2, 0(t1)               /* t2 = mtime 低 32 位 */
    lw t3, (tick_cycles)       /* t3 = 每次 tick 的时钟周期数 */
    add t2, t2, t3
    sw t2, 0(t0)               /* mtimecmp = mtime + tick_cycles */

    /* --- 调用 FreeRTOS tick 处理 --- */
    la t0, xTaskIncrementTick  /* 加载 tick 处理函数地址 */
    jalr ra, t0                /* 调用 xTaskIncrementTick() */

    la t0, vTaskSwitchContext  /* 检查是否需要上下文切换 */
    /* ... 上下文恢复逻辑 ... */
```

### 4.6 中断服务例程序注释

```c
/**
 * @brief UART 接收中断处理程序（FreeRTOS + ARM 示例）
 *
 * 从 UART 数据寄存器读取接收到的字节，通过 FreeRTOS 流缓冲区
 * 传递给等待的任务。这是典型的两阶段中断处理：
 * 1. ISR 阶段（本函数）：读取硬件、发送事件通知
 * 2. 任务阶段：处理数据内容、解析协议
 *
 * @note 本函数在中断上下文中执行，不能调用任何可能阻塞的 FreeRTOS API。
 *       使用 FromISR 后缀的 API 变体（如 xStreamBufferSendFromISR）。
 * @note 如果接收 FIFO 中有多个字节，应该连续读取直到 FIFO 空或达到批次上限，
 *       以分摊中断进入/退出的开销。
 */
void UART0_RX_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint8_t byte;
    uint32_t status;

    /*
     * 步骤1：检查并处理所有待接收的数据
     * 批次上限为 FIFO_SIZE 防止单个中断占用过多时间（影响实时性）
     */
    for (int count = 0; count < UART_RX_FIFO_SIZE; count++) {
        status = UART0->STATUS;
        if (!(status & UART_STATUS_RX_DATA_READY)) {
            break;  /* FIFO 空，退出 */
        }

        if (status & UART_STATUS_RX_ERROR) {
            /* 接收到带错误标志的字节（帧错误、校验错误、溢出）
             * 清除错误标志继续处理（不丢失后续有效数据） */
            UART0->STATUS = status & UART_STATUS_RX_ERROR_MASK;
            /* 记录错误统计但不阻塞数据流 */
            g_uart_rx_error_count++;
        }

        byte = (uint8_t)(UART0->DATA & 0xFF);

        /*
         * 步骤2：通过流缓冲区将字节传递给消费者任务
         * xStreamBufferSendFromISR 是 ISR 安全版本：
         * - 不阻塞等待空间（缓冲区满时返回 0）
         * - 通过 xHigherPriorityTaskWoken 通知是否需要上下文切换
         */
        size_t sent = xStreamBufferSendFromISR(
            xUartRxStreamBuffer,
            &byte,
            1,
            &xHigherPriorityTaskWoken
        );

        if (sent == 0) {
            /* 流缓冲区满，数据丢失
             * TODO: 考虑增大缓冲区或实现硬件流控 (RTS/CTS) */
            g_uart_rx_overflow_count++;
        }
    }

    /*
     * 步骤3：中断退出前进行上下文切换
     * 如果 ISR 唤醒的任务优先级高于被中断的任务，
     * portYIELD_FROM_ISR 会请求 PendSV 切换
     */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

---
