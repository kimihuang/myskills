# arm64-architecture

> 来源：原始 `SKILL.md`。范围：ARM64 架构专属分析（5.10）与 ARM64 启动全流程（5A）。

### 5.10 ARM64 架构专属分析（arch/arm64/）

**这是本 skill 的核心架构视角。在分析任何内核模块时，架构相关部分默认以 ARM64 为准。**

#### ARM64 源码目录结构

```
arch/arm64/
├── kernel/          # 架构核心逻辑
│   ├── head.S       # 内核入口（primary/secondary CPU）
│   ├── entry.S      # 异常向量表和处理入口
│   ├── process.c    # 进程切换（cpu_switch_to/cpu_do_idle）
│   ├── setup.c      # 架构初始化（setup_arch）
│   ├── smp.c        # SMP 启动 (secondary_start_kernel)
│   ├── signal.c     # 信号处理
│   ├── ptrace.c     # ptrace 支持
│   ├── cpufeature.c # CPU 特性检测与启用
│   ├── cpu_errata.c # CPU Errata 处理
│   ├── psci.c       # PSCI 接口封装
│   └── efi.c        # UEFI 支持
├── mm/              # ARM64 内存管理
│   ├── mmu.c        # 页表创建/修改/销毁
│   ├── init.c       # 启动阶段内存初始化
│   ├── fault.c      # do_mem_abort/page_fault 处理
│   ├── context.c    # ASID/VMID 管理
│   ├── hugetlbpage.c # 大页支持
│   ├── flush.c      # TLB/Cache 刷新操作
│   └── caches.S     # cache 维护汇编
├── kvm/             # KVM/ARM64 虚拟化
│   ├── arm.c        # KVM host 初始化
│   ├── mmu.c        # Stage-2 页表管理
│   ├── vgic/        # 虚拟 GIC
│   └── hyp/         # Hyp 模式代码 (EL2)
├── boot/dts/        # 设备树源文件
├── crypto/          # ARM64 加密扩展
├── include/asm/     # 架构头文件
│   ├── page.h       # 页表定义
│   ├── pgtable.h    # 页表操作宏
│   ├── barrier.h    # 内存屏障 (dmb/dsb/isb)
│   ├── atomic.h     # 原子操作 (LDXR/STXR)
│   ├── cacheflush.h # cache 维护接口
│   ├── tlbflush.h   # TLB 刷新接口
│   ├── processor.h  # CPU 特性与 ID 寄存器
│   └── gic.h        # GIC 相关定义
└── configs/         # defconfig 文件
```

#### ARM64 异常模型

ARM64 有 4 个异常级别：

| 异常级别 | 典型运行内容 | Linux 使用 |
|----------|-------------|-----------|
| EL0 | 用户态应用程序 | 用户空间 |
| EL1 | 操作系统内核 | Linux 内核 |
| EL2 | Hypervisor | KVM (VHE/nVHE) |
| EL3 | Secure Monitor | ATF (TF-A) |

**内核 EL1 异常向量表** (`arch/arm64/kernel/entry.S`):
```
Vector table 基址寄存器: VBAR_EL1
├── Current EL with SP0 (EL1h/EL1t)
│   ├── Synchronous    → el1_sync
│   ├── IRQ           → el1_irq
│   ├── FIQ           → el1_fiq（通常禁用）
│   └── SError        → el1_error
└── Lower EL (EL0) using AArch64
    ├── Synchronous    → el0_sync (syscall/page fault)
    ├── IRQ           → el0_irq
    ├── FIQ           → el0_fiq
    └── SError        → el0_error
```

**关键分析点**：
1. 内核入口：`arch/arm64/kernel/head.S` 中 `__primary_switched` 的 MMU 使能过程
2. `el1_sync` 的完整调度路径：中断抢占检查 → `arm64_preempt_schedule_irq`
3. `el0_sync` 的系统调用入口：`el0_svc` → `el0_svc_common` → `invoke_syscall`
4. `do_mem_abort` (page fault) 的三级异常路径：data abort / instruction abort / SError
5. KPTI (Kernel Page Table Isolation) 在 ARM64 上的实现

#### ARM64 页表设计

ARM64 支持 3/4/5 级页表（由 `CONFIG_ARM64_VA_BITS` 和 `CONFIG_ARM64_PAGE_SHIFT` 决定）：

```
虚拟地址布局（48-bit VA 示例）:
| 63-48 | 47-39 | 38-30 | 29-21 | 20-12 | 11-0  |
| 符号扩展 | PGD   | PUD   | PMD   | PTE   | Offset |
   (TTBR1: 全1  TTBR0: 全0)
```

**页表寄存器**：
| 寄存器 | 用途 | Linux 设置点 |
|--------|------|-------------|
| TTBR0_EL1 | 用户空间页表基址 | `cpu_do_switch_mm()` |
| TTBR1_EL1 | 内核空间页表基址 | `cpu_install_idmap()` |
| TCR_EL1 | 页表配置 (ASID大小/PA大小/粒度) | `__cpu_setup()` |
| MAIR_EL1 | 内存属性 (normal/device/cacheable) | `__cpu_setup()` |
| SCTLR_EL1 | 系统控制 (MMU/cache 使能) | `__enable_mmu()` |

**Linux 页表宏** (ARM64 4级页表, 4KB 页):

```c
/* arch/arm64/include/asm/pgtable-hwdef.h */
#define PTRS_PER_PGD    512     // 9 bits
#define PTRS_PER_PUD    512     // 9 bits
#define PTRS_PER_PMD    512     // 9 bits
#define PTRS_PER_PTE    512     // 9 bits

/* 页表项标志 (ARM64 descriptor format) */
#define PTE_VALID       (_AT(pteval_t, 1) << 0)   // bit 0: 有效
#define PTE_TABLE_BIT   (_AT(pteval_t, 1) << 1)   // bit 1: 是页表
#define PTE_BLOCK       (_AT(pteval_t, 1) << 1)   // bit 1: 是块
#define PTE_AF          (_AT(pteval_t, 1) << 10)  // Access Flag
#define PTE_NG          (_AT(pteval_t, 1) << 11)  // Non-Global (ASID)
#define PTE_DBM         (_AT(pteval_t, 1) << 51)  // Dirty Bit Modifier
#define PTE_UXN         (_AT(pteval_t, 1) << 54)  // User eXecute Never
#define PTE_PXN         (_AT(pteval_t, 1) << 53)  // Privileged eXecute Never
```

关键分析点：
1. `swapper_pg_dir` 的创建过程：`paging_init()` → `map_mem()`
2. `cpu_do_switch_mm()` 的 TTBR0 切换和 `__tlbi` 操作
3. `create_mapping_noalloc()` 的页表逐级创建路径
4. Huge page (PMD/PUD level block mapping) 的创建和使用
5. `update_mmu_cache()` (实际是 `set_pte_at`) 是否需要 DSB 的微妙 case

#### ARM64 内存屏障与缓存

```c
/* arch/arm64/include/asm/barrier.h */
#define dmb(opt)    asm volatile("dmb " #opt : : : "memory")
#define dsb(opt)    asm volatile("dsb " #opt : : : "memory")
#define isb()       asm volatile("isb" : : : "memory")

// Linux 封装使用
void flush_tlb_all(void)              // TLBI VMALLE1IS + DSB ISH + ISB
void __flush_dcache_area(void *addr, size_t len)  // DC CVAU
void __inval_dcache_area(void *addr, size_t len)  // DC IVAC
```

**何时必须使用 DSB**:
- 修改页表后，必须 DSB 确保对内存系统的写入完成，再 TLBI
- 修改系统控制寄存器 (SCTLR_EL1, TCR_EL1 等) 后必须 ISB
- 所有 TLBI 操作后必须 DSB 确保 TLB 无效化完成

**何时必须使用 DMB**:
- `smp_mb()` → `dmb ish` (inner shareable domain full barrier)
- `smp_wmb()` → `dmb ishst` (store-only barrier)
- `smp_rmb()` → `dmb ishld` (load-only barrier)

关键分析点：
1. `set_pte_at()` 中是否需要 DSB 的讨论（ARMv8.4-TTRem and ARMv8.5-BTI）
2. `__flush_tlb_range()` 中 TLBI + DSB + ISB 的完整序列
3. DMA coherent 与 non-coherent 的 cache 维护差异

#### ARM64 原子操作与排他访问

ARM64 使用 Load-Exclusive/Store-Exclusive 对实现原子操作：

```c
/* arch/arm64/include/asm/atomic_ll_sc.h (LL/SC 版本) */
static inline void arch_atomic_add(int i, atomic_t *v)
{
    unsigned long tmp;
    int result;
    asm volatile(
    "1: ldxr    %w0, [%3]\n"        // 排他加载
    "   add     %w0, %w0, %w4\n"    // 执行操作
    "   stlxr   %w1, %w0, [%3]\n"   // 排他存储（带释放语义）
    "   cbnz    %w1, 1b"            // 失败则重试
    : "=&r" (result), "=&r" (tmp), "+m" (v->counter)
    : "r" (&v->counter), "Ir" (i));
}

/* 当 CONFIG_ARM64_LSE_ATOMICS=y 时使用硬件原子指令 */
// stadd  w4, [x3]   // 单指令原子加（无需 LL/SC 循环）
```

关键分析点：
1. LL/SC 路径 vs LSE (Large System Extensions) 路径的静态/动态选择
2. `arch_atomic_*` 的内存序语义 (acquire/release/relaxed/full)
3. Exclusive monitor 的状态机（本地 vs 全局 exclusive monitor）

#### ARM64 SMP 启动（PSCI）

ARM64 多核启动依靠 PSCI (Power State Coordination Interface)：

```
CPU0 (primary):                     CPU1-N (secondary):
  smp_init()                           (等待 CPU0 PSCI 唤醒)
  → cpu_up(1)                          (上电启动)
  → cpu_psci_cpu_boot(1)               └→ secondary_entry (head.S)
  → psci_ops.cpu_on(cpu, entry)        └→ secondary_holding_pen
  → psci_cpu_on()  SMC/HVC 调用        └→ 检查是否在 pen 中
  → 固件唤醒 CPU1                      └→ __secondary_switched
                                       └→ secondary_start_kernel
                                       └→ notify_cpu_starting()
                                       └→ set_cpu_online()
                                       └→ complete(&cpu_running)
```

**PSCI 版本与能力**:
| PSCI 版本 | 支持的调用 | 特性 |
|-----------|----------|------|
| PSCI 0.1 | `CPU_ON`, `CPU_OFF`, `CPU_SUSPEND` | 基本 SMP |
| PSCI 0.2 | 增加 `SYSTEM_RESET`, `SYSTEM_OFF`, `AFFINITY_INFO` | PSCIv0.2 规范 |
| PSCI 1.0 | 增加 `SYSTEM_SUSPEND`, `FEATURES` | 系统级挂起, MIGRATE_INFO_TYPE |
| PSCI 1.1 | 增加 `PC_CONDUIT` 等 | 优化 |

关键分析点：
1. `psci_dt_init()` 的设备树解析和 PSCI 函数 ID 提取
2. `secondary_holding_pen` vs `cpu_entry_addr` 两种启动模式
3. CPU hotplug 的 `cpu_die()` → PSCI `CPU_OFF` 路径

#### ARM64 GIC 中断控制器

ARM64 平台主要使用 GIC (Generic Interrupt Controller) v2/v3/v4：

```
GICv3 架构:
├── Distributor (GICD)       — 中断配置与分发
├── Redistributor (GICR)     — 每个 PE 私有，管理 PPI/SGI
├── CPU Interface (ICC_*)    — 系统寄存器接口
│   ├── ICC_IAR1_EL1         — 读取应答的中断 ID
│   ├── ICC_EOIR1_EL1        — 中断完成通知
│   ├── ICC_PMR_EL1          — 优先级屏蔽寄存器
│   ├── ICC_BPR1_EL1         — 优先级分组
│   └── ICC_SGI1R_EL1        — 发送 SGI (IPI)
└── ITS (可选)               — MSI 转换 (GICv4: 虚拟化支持)
```

**Linux GIC 驱动入口**:
- GICv2: `drivers/irqchip/irq-gic.c`, `arch/arm64/kernel/irq-gic.c`
- GICv3: `drivers/irqchip/irq-gic-v3.c`, `drivers/irqchip/irq-gic-v3-its.c`

**中断处理路径 (ARM64)**:
```
硬件中断 → GIC → 读 ICC_IAR1_EL1 → VBAR_EL1 向量表
  → el1_irq (entry.S)
  → handle_arch_irq (gic_handle_irq)
  → handle_domain_irq()
  → generic_handle_irq()
  → request_irq() 注册的 handler
  → 写 ICC_EOIR1_EL1 (中断完成)
  → 检查 need_resched/preempt → 可能触发调度
```

关键分析点：
1. `gic_handle_irq()` 的实现和 ICC_IAR1/ICC_EOIR1 的时序
2. GICv3 ITS 的 LPI (Locality-specific Peripheral Interrupt) 转换路径
3. IPI 机制：SGI 的发送 (`gic_ipi_send_mask`) 和处理 (`handle_IPI`)

#### ARM64 KVM 虚拟化

ARM64 KVM 专有实现（区别于 x86 的 VMX/SVM）:

```
KVM/ARM64 执行模式:
├── VHE (Virtualization Host Extensions, ARMv8.1+)
│   └── Host 运行在 EL2，Guest 运行在 EL1/EL0
│       优势: 减少 context switch 开销
└── nVHE (non-VHE, 传统模式)
    ├── Host 运行在 EL1 (Linux 内核)
    └── Guest 时切换到 EL2 (Hypervisor 模式)
       每个 VM exit/entry 需要完整的 EL1↔EL2 切换
```

**Stage-2 页表** (Guest Physical → Host Physical):
- `arch/arm64/kvm/mmu.c` 中的 `kvm_*_stage2_*` 函数族
- Stage-2 页表格式与 Stage-1 相同 (块/页表/页描述符)
- VMID 用于 Stage-2 TLB tag，支持 ASID+VMID 组合

**虚拟 GIC (vGIC)**:
- `arch/arm64/kvm/vgic/` 目录
- 支持 GICv2/v3/v4 虚拟化
- vGICv4 支持直接注入虚拟 LPI (无需 Hypervisor 参与)

关键分析点：
1. `__kvm_vcpu_run()` 的汇编实现 (EL1↔EL2 切换细节)
2. `kvm_handle_exit()` 的 VM exit 处理分发
3. Stage-2 fault 处理流程 (`user_mem_abort`)

---

## 5A. ARM64 启动全流程（arch/arm64/kernel/head.S）

ARM64 Linux 内核的启动过程是理解架构的核心：

```
U-Boot/EFI (EL2 或 EL1)
    │
    ├── 加载 kernel Image 到内存
    ├── 加载 FDT 到内存 (x0 = FDT 地址)
    ├── 设置启动 CPU 上下文
    └── 跳转到 _text (head.S)
         │
         ▼
    _text (arch/arm64/kernel/head.S)
    │
    ├── preserve_boot_args()         // 保存 x0(FDT)/x1/x2/x3 到 boot_args
    ├── 创建 identity mapping        // 用于启用 MMU 的过渡页表
    │   ├── create_table_entry       // 创建各级页表
    │   └── create_pgd_entry + create_block_map
    │
    ├── __cpu_setup()                // 配置 TCR/MAIR/SCTLR 等系统寄存器
    │   ├── 设置 TCR_EL1 (TTBR0/TTBR1 区域大小, ASID 位数)
    │   ├── 设置 MAIR_EL1 (内存属性索引)
    │   ├── 设置 SCTLR_EL1 (缓存/MMU 策略)
    │   └── 返回 TCR 配置 flags
    │
    ├── __enable_mmu()               // 使能 MMU
    │   ├── load TTBR0_EL1/TTBR1_EL1
    │   ├── 加载 MAIR_EL1, TCR_EL1
    │   ├── isb                        // 确保系统寄存器生效
    │   └── 设置 SCTLR_EL1.M = 1      // 使能 MMU
    │
    ├── __primary_switch()
    │   ├── 切换到 init_task 栈 (init_thread_union + THREAD_SIZE)
    │   ├── 设置 CPU 异常向量表 → VBAR_EL1
    │   └── b start_kernel            // 跳转到架构无关代码
    │
    ▼
start_kernel (init/main.c)          // 架构无关内核初始化
    │
    ├── setup_arch()                // 回调 arch/arm64/kernel/setup.c
    │   ├── setup_machine_fdt()     // 解析 FDT
    │   ├── arm64_memblock_init()   // 初始化 memblock (设备树 /memory 节点)
    │   ├── paging_init()           // 创建正式内核页表
    │   └── 其他架构初始化
    │
    ├── ... 各子系统初始化 ...
    ├── smp_init()                   // 启动 secondary CPU
    │   └── secondary_start_kernel() // 每个从核入口
    │
    └── rest_init()
        └── kernel_init()           // PID 1
            └── run_init_process()  // 执行用户态 init
```

**关键分析点**：
1. head.S 中 identity mapping 页表的临时性 — 仅在 MMU 使能过渡期间使用
2. `__cpu_setup()` 中对 TCR_EL1 的配置如何影响页表寻址范围
3. `__enable_mmu` 中的 ISB 为什么必须（确保系统寄存器生效后才进入虚拟地址模式）
4. `setup_arch()` → `paging_init()` 中正式页表的构建与 head.S 临时页表的关系
5. secondary CPU 从 `secondary_entry` 到 `secondary_start_kernel` 的启动路径

---
