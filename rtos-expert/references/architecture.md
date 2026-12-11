# RTOS 架构平台深度分析参考

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。

## 五、架构平台深度分析指南

### 5.1 ARM Cortex-M 架构 (ARMv6-M/ARMv7-M/ARMv8-M)

RTOS 在 Cortex-M 上的核心关注点：

#### 异常模型

```
Cortex-M 异常优先级（从高到低）：
1. Reset                    (-3)
2. NMI                      (-2)
3. HardFault                (-1)
4. MemManage Fault          (可配)
5. BusFault                 (可配)
6. UsageFault               (可配)
7. SVCall                   (可配)  ← 用户态系统调用入口（Zephyr userspace）
8. PendSV                   (可配)  ← RTOS 上下文切换入口
9. SysTick                  (可配)  ← RTOS 时基 tick 源
10. External Interrupts     (可配)
```

**PendSV 的核心地位**：
- PendSV 优先级通常设为最低（仅次于空闲循环），保证不会抢占其他中断
- RTOS 上下文切换统一通过 PendSV 进行，避免在 ISR 中间接切换
- PendSV 挂起位通过 ICSR (Interrupt Control and State Register) 设置
- ARMv8-M 上 PendSV 支持 Secure/Non-Secure 分区

**关键分析点**：
1. PendSV_Handler 中 callee-saved 寄存器的保存/恢复序列
2. EXC_RETURN 值的含义：0xFFFFFFF9 (MSP), 0xFFFFFFFD (PSP), 0xFFFFFFBC (NS PSP)
3. SVC (Supervisor Call) 的系统调用实现：svc 号分配、参数传递（R0-R3）
4. MPU 区域配置：线程切换时的 MPU 加载/卸载开销
5. FPU 惰性压栈：CONTROL.FPCA 和 lazy stacking 的时序

#### 源码路径索引

| 模块 | Zephyr 路径 | FreeRTOS 路径 | RT-Thread 路径 |
|------|-----------|-------------|--------------|
| 异常向量表 | `arch/arm/core/aarch32/cortex_m/vector_table.S` | `portable/<compiler>/ARM_CM*/port.c` | `libcpu/arm/cortex-m*/context_*.S` |
| PendSV Handler | `arch/arm/core/aarch32/cortex_m/swap_helper.S` | `portable/<compiler>/ARM_CM*/port.c` | `libcpu/arm/cortex-m*/context_rvds.S` |
| SVC Handler | `arch/arm/core/aarch32/cortex_m/fault_s.S` | — (FreeRTOS 不用 SVC) | `libcpu/arm/cortex-m*/context_rvds.S` |
| SysTick 配置 | `drivers/timer/arm_cortex_m_systick.c` (Zephyr timer) | `port.c:xPortSysTickHandler()` | `libcpu/arm/cortex-m*/cpuport.c` |
| MPU 管理 | `arch/arm/core/aarch32/cortex_m/mpu/` | `portable/Common/mpu_wrappers.c` | — (标准版无 MPU) |
| FPU 上下文 | `arch/arm/core/aarch32/cortex_m/fpu.S` | `port.c:portTASK_FUNCTION()` 内联 | `libcpu/arm/cortex-m*/context_*.S` |
| 线程栈初始化 | `arch/arm/core/aarch32/thread.c` | `port.c:pxPortInitialiseStack()` | `libcpu/arm/cortex-m*/cpuport.c:rt_hw_stack_init()` |

#### Cortex-M 上的上下文切换核心流程

```
触发源：
├── SysTick 超时 (tick interrupt)
├── portYIELD() / k_yield() / rt_thread_yield()
├── ISR 完成后检查 (portYIELD_FROM_ISR)
└── 阻塞操作 (k_sem_take, xQueueReceive, rt_sem_take 等)

触发流程 (FreeRTOS 示例):
  taskA 执行中
    │
    ├── SysTick_Handler 中断到达
    │   └── xTaskIncrementTick()
    │       └── taskB 优先级 > taskA 当前优先级
    │           └── *pxHigherPriorityTaskWoken = pdTRUE
    │
    ├── 中断返回 (检查 pxHigherPriorityTaskWoken)
    │   └── pxHigherPriorityTaskWoken == pdTRUE
    │       └── portEND_SWITCHING_ISR()
    │           └── 设置 PendSV 挂起位 (ICSR |= (1<<28))
    │
    ├── 中断返回后的尾链 (tail-chaining)
    │   └── PendSV_Handler 立即执行（无需完整压栈出栈）
    │       ├── 保存 taskA 上下文 (R4-R11, PSP)
    │       ├── 选择 taskB (vTaskSwitchContext)
    │       ├── 恢复 taskB 上下文
    │       └── BX LR (EXC_RETURN → 返回 Thread mode)
    │
    └── taskB 继续执行
```

### 5.2 ARM Cortex-A/ARM64 架构

RTOS 在 Cortex-A/ARM64 上的核心关注点：

#### ARM64 (AArch64) 异常模型

```
EL0: 用户态 RTOS 任务 (需 CONFIG_USERSPACE 或 RT-Thread 用户态组件)
EL1: RTOS 内核
EL2: (可选) Hypervisor (KVM 或自定义 Hypervisor)
EL3: (可选) Secure Monitor (TF-A)

异常向量表 (VBAR_EL1):
├── Current EL (EL1)
│   ├── EL1t (SP_EL0)     → 很少使用
│   ├── EL1h (SP_EL1)     → 内核态同步异常 (data abort/prefetch abort)
│   ├── EL1t IRQ          → (很少用)
│   └── EL1h IRQ          → 外设中断
├── Lower EL (EL0) AArch64
│   ├── EL0t Sync         → 用户态系统调用 (SVC)
│   ├── EL0t IRQ          → 用户态中断
│   └── EL0t SError       → 用户态系统错误
└── Lower EL (EL0) AArch32
    └── (32-bit 用户态支持)
```

**关键分析点**：
1. ARM64 页表设计：`TTBR0_EL1` (用户空间) / `TTBR1_EL1` (内核空间) 切换
2. `el1_irq` 处理路径和 GICv3 `ICC_IAR1_EL1` / `ICC_EOIR1_EL1` 时序
3. `el0_sync` → `el0_svc` 系统调用路径中的参数传递 (X0-X7)
4. Generic Timer (CNTPCT_EL0) 作为 RTOS tick 源
5. KPTI (Kernel Page Table Isolation) 在 RTOS 上的开销

#### 源码路径索引

| 模块 | Zephyr 路径 | FreeRTOS 路径 |
|------|-----------|-------------|
| 内核入口 | `arch/arm64/core/vector_table.S` | `portable/<compiler>/ARM_CA53_64_BIT/` |
| 上下文切换 | `arch/arm64/core/switch.S` | `port.c:pxPortInitialiseStack()` + PendSV |
| 中断处理 | `arch/arm64/core/isr_wrapper.S` | GIC driver |
| MMU/页表 | `arch/arm64/core/mmu.c` | (通常裸机运行，无 MMU) |
| GICv3 驱动 | `drivers/interrupt_controller/intc_gicv3.c` | 用户自定义 GIC driver |
| Generic Timer | `drivers/timer/arm_arch_timer.c` | `port.c` 中的 tick 配置 |

#### ARM Cortex-A (ARMv7-A) 异常模型

```
Cortex-A 七种模式:
├── User (usr)          — 用户态任务
├── FIQ (fiq)           — 快速中断
├── IRQ (irq)           — 通用中断
├── Supervisor (svc)    — 内核态（系统调用入口）
├── Abort (abt)         — 数据/指令异常
├── Undefined (und)     — 未定义指令
└── System (sys)        — 特权级（与 Supervisor 同级别）

RTOS 使用模式:
- 任务运行在 User 或 System 模式
- 中断使用 IRQ/FIQ 模式
- 系统调用通过 SVC 指令进入 Supervisor 模式
```

**关键分析点**：
1. SVC 号 0 作为调度器系统调用 (FreeRTOS: `vPortSVCHandler`)
2. IRQ 模式下的 Banked 寄存器 (LR_irq, SPSR_irq, SP_irq)
3. GICv2 中断控制器的 Distributor + CPU Interface 编程
4. TrustZone 下的 Normal World / Secure World 切换开销
5. L1/L2 cache 的维护一致性 (PL310/L2C-310 cache controller)

### 5.3 RISC-V 架构 (RV32/RV64)

RISC-V 平台 RTOS 的核心关注点：

#### 特权级别与中断

```
RISC-V 特权级别:
├── M-mode (Machine)    — 最高特权，RTOS 内核通常在此运行
├── S-mode (Supervisor) — 可选，用于类 Linux 内核
└── U-mode (User)       — 用户态任务

中断源:
├── Machine Timer Interrupt（MTI，mcause=7）
│   └── 源: CLINT mtime >= mtimecmp
│   └── 等价于 ARM SysTick
└── Machine External Interrupt（MEI，mcause=11）
    └── 源: PLIC (Platform-Level Interrupt Controller)
    └── 等价于 ARM NVIC/GIC 的外设中断

关键 CSR:
├── mtvec       — 陷阱向量基址寄存器（中断入口地址）
├── mepc        — 机器异常程序计数器（保存被中断的指令地址）
├── mcause      — 机器异常原因寄存器（中断/异常号）
├── mstatus     — 机器状态寄存器（MIE 全局中断使能、MPIE 保存位）
├── mie         — 机器中断使能寄存器（MTIE/MEIE 使能）
├── mip         — 机器中断挂起寄存器（MTIP/MEIP）
├── mscratch    — 机器暂存寄存器（通常用于保存上下文指针）
└── mtval       — 机器陷阱值寄存器（异常的附加信息）
```

#### 中断处理流程 (M-mode)

```
硬件中断 → 检查 mstatus.MIE
    │
    ├── MIE=1 (中断使能)
    │   ├── mepc = 被中断指令的 PC
    │   ├── mcause = 中断原因码
    │   ├── mstatus.MPIE = mstatus.MIE
    │   ├── mstatus.MIE = 0（进入中断后自动关中断）
    │   └── PC = mtvec（跳转到陷阱处理程序）
    │
    ├── 陷阱处理程序:
    │   ├── 保存上下文 (x1-x31 + mepc + mstatus)
    │   ├── 检查 mcause:
    │   │   ├── mcause=7 (Machine Timer)
    │   │   │   ├── 清除 timer 中断 (写 mtimecmp)
    │   │   │   └── 调用 RTOS tick handler
    │   │   ├── mcause=11 (Machine External)
    │   │   │   ├── 读取 PLIC claim (获取中断源)
    │   │   │   └── 分发给设备 ISR
    │   │   └── 其他: 异常处理
    │   └── 恢复上下文
    │
    └── mret 指令:
        ├── mstatus.MIE = mstatus.MPIE（恢复之前的中断使能状态）
        └── PC = mepc（返回到被中断的指令）
```

#### RISC-V 上下文切换

```
RTOS 上下文切换 (cooperative switching):
    taskA → taskB
    
    1. taskA 调用 yield() 或阻塞在某个对象上
    2. 触发 ecall 进入 M-mode
    3. 陷阱处理程序保存 taskA 上下文:
       ├── sw x1-x31, offset(sp)     # 保存全部通用寄存器
       ├── csrr t0, mepc
       ├── sw t0, mepc_offset(sp)    # 保存 mepc
       └── csrr t0, mstatus
           sw t0, mstatus_offset(sp) # 保存 mstatus
    4. 更新 taskA->sp = sp
    5. 调度器选择 taskB
    6. 加载 taskB 上下文:
       ├── sp = taskB->sp
       ├── lw t0, mepc_offset(sp)
       ├── csrw mepc, t0            # 恢复 taskB 的 mepc
       ├── lw t0, mstatus_offset(sp)
       ├── csrw mstatus, t0         # 恢复 taskB 的 mstatus
       └── lw x1-x31, offset(sp)   # 恢复通用寄存器
    7. mret → 返回到 taskB 继续执行
```

**关键分析点**：
1. `mtvec` 的两种模式：直接模式 (Direct) 和向量模式 (Vectored)
2. RISC-V ABI 中 callee-saved vs caller-saved 寄存器分配
3. CLINT vs CLIC (Core-Local Interrupt Controller) 的中断延迟差异
4. PMP (Physical Memory Protection) 的区域配置和最小权限原则
5. RISC-V 原子操作：`lr.w`/`sc.w` (RV32) 和 `lr.d`/`sc.d` (RV64)
6. RISC-V 内存一致性模型 (RVWMO) 和 `fence` 指令的使用
7. S-mode 下的页表格式：Sv32 (RV32, 2级), Sv39 (RV64, 3级), Sv48 (RV64, 4级)
8. RISC-V H-extension (Hypervisor) 和两阶段地址转换

#### 源码路径索引

| 模块 | Zephyr 路径 | FreeRTOS 路径 | RT-Thread 路径 |
|------|-----------|-------------|--------------|
| 中断入口 | `arch/riscv/core/isr.S` | `portable/<compiler>/RISC-V/portASM.S` | `libcpu/risc-v/*/context_gcc.S` |
| 上下文切换 | `arch/riscv/core/swap.S` | `portASM.S:freertos_risc_v_application_exception_handler` | `libcpu/risc-v/*/context_gcc.S` |
| 线程栈初始化 | `arch/riscv/core/thread.c` | `port.c:pxPortInitialiseStack()` | `libcpu/risc-v/*/cpuport.c` |
| Timer (CLINT) | `drivers/timer/riscv_machine_timer.c` | `port.c` + CLINT 寄存器操作 | `libcpu/risc-v/*/interrupt_gcc.S` |
| PLIC 驱动 | `drivers/interrupt_controller/intc_plic.c` | 用户自定义 | `libcpu/risc-v/*/interrupt_gcc.S` |
| ecall 处理 | `arch/riscv/core/isr.S` | `portASM.S:freertos_risc_v_application_exception_handler` | `libcpu/risc-v/*/trap.c` |
| PMP 配置 | `arch/riscv/core/pmp.c` | — (FreeRTOS 标准版无 PMP) | — |

---

## 六、各 RTOS 深度分析指南
