# drivers-device-tree

> 来源：原始 `SKILL.md`。范围：内核启动流程（5.8，init/ + arch/arm64/），涵盖驱动与设备树初始化入口。

### 5.8 内核启动流程（init/ + arch/arm64/）

分析切入点：
- 架构无关入口：`init/main.c` 中的 `start_kernel()` → `rest_init()`
- ARM64 架构入口：`arch/arm64/kernel/head.S` (内核入口), `arch/arm64/kernel/setup.c` (setup_arch)
- 启动页表创建：`arch/arm64/kernel/head.S` 中的 `__create_page_tables` / `idmap_pg_dir` / `init_pg_dir`
- MMU 使能：`arch/arm64/kernel/head.S` 中 `__enable_mmu()` (设置 SCTLR_EL1.M = 1)
- ARM64 CPU 特性检测：`arch/arm64/kernel/cpufeature.c` → `init_cpu_features()`
- initcall 机制：`init/main.c` 中的 `do_initcalls()`

关键分析点：
1. head.S 中 identity mapping 到 swapper_pg_dir 的页表切换过程
2. `start_kernel()` 中 `setup_arch()` 的回调：设备树解析、memblock 初始化、paging_init
3. `arm64_memblock_init()` 如何从设备树 `/memory` 节点建立 memblock
4. 内核参数 `bootargs` (FDT chosen 节点) 的解析路径
5. SMP 启动：`smp_init()` → `cpu_psci_cpu_boot()` → PSCI `CPU_ON` → secondary CPU 的 `secondary_entry`
