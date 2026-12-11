# RTOS 调用链与源码分析参考

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。

## 二、源码分析方法论

### 2.1 RTOS 源码入口定位策略

```
1. API 层入口
   - Zephyr: 公共 API 以 k_* 开头, include/kernel.h, include/zephyr/kernel.h
   - FreeRTOS: 公共 API 以 x* 或 v* 开头, include/FreeRTOS.h, task.h, queue.h 等各头文件
   - RT-Thread: 公共 API 以 rt_* 开头, include/rtthread.h

2. 内核初始化入口
   - Zephyr: z_cstart() → bg_thread_main() → 各子系统 init (SYS_INIT 宏注册)
   - FreeRTOS: main() → xTaskCreate() → vTaskStartScheduler() → xPortStartScheduler()
   - RT-Thread: rtthread_startup() → rt_hw_board_init() → rt_show_version() → rt_system_scheduler_start()

3. 中断/异常入口
   - ARM Cortex-M: vectors (启动文件), PendSV_Handler, SVC_Handler
   - ARM Cortex-A/ARM64: VBAR_EL1, irq_handler, svc_handler, fiq_handler
   - RISC-V: mtvec (CLINT timer), PLIC external interrupt, ecall 系统调用

4. 调度器入口
   - Zephyr: z_swap(), z_arch_switch() / arch_switch()
   - FreeRTOS: vTaskSwitchContext(), portYIELD(), xPortPendSVHandler()
   - RT-Thread: rt_schedule(), rt_hw_context_switch()

5. 设备驱动入口
   - Zephyr: DEVICE_DT_DEFINE() 宏 → init_fn → DEVICE_API 回调
   - FreeRTOS: 无统一设备模型, 外设驱动由用户应用管理
   - RT-Thread: rt_device_register() + rt_device_ops 回调结构
```

### 2.2 模块文件定位方法

```
1. Zephyr
   - 通过 Kconfig 定位: grep "config.*MODULE" subsys/*/Kconfig
   - 通过 CMakeLists.txt 建立文件列表
   - 通过 Devicetree compatible 搜索驱动: grep "compatible" dts/ drivers/
   - SYS_INIT 宏注册: grep "SYS_INIT" kernel/ subsys/

2. FreeRTOS
   - 核心文件固定: tasks.c, queue.c, list.c, timers.c, event_groups.c
   - 配置开关: FreeRTOSConfig.h 中 configUSE_* 宏
   - 架构移植: portable/<compiler>/<arch>/port.c + portmacro.h
   - 堆实现: portable/MemMang/heap_*.c

3. RT-Thread
   - 内核核心: src/*.c
   - 组件通过 env 工具启用: Kconfig → SConscript 绑定
   - 驱动框架: components/drivers/
   - BSP 移植: bsp/<vendor>/<board>/
   - libcpu 架构层: libcpu/<arch>/
```

### 2.3 调用链追踪方法

```bash
# 方法1: 搜索函数定义（RTOS 有命名前缀）
# Zephyr
grep -rn "^.*k_thread_create\b" kernel/
# FreeRTOS
grep -rn "^.*xQueueGenericSend\b" Source/
# RT-Thread
grep -rn "^.*rt_thread_create\b" src/

# 方法2: 搜索函数指针赋值（理解回调注册）
grep "->.*=.*\&" <path>

# 方法3: 搜索 SYS_INIT/INIT 宏（Zephyr 设备初始化顺序）
grep "SYS_INIT\|DEVICE_DT_DEFINE" drivers/

# 方法4: 搜索架构相关的关键宏定义
# ARM: PendSV, SVC, SVCall, SysTick
# RISC-V: ecall, mret, mtvec, mepc
# 中断控制器: NVIC_SetPriority, GIC, PLIC
```

## 九、源码搜索与分析策略

### 9.1 任务规划流程

```
Phase 1: 快速侦察
├── 定位 RTOS 版本和源码树结构
├── 识别模块所在的子目录
├── 通过 Kconfig/Config 宏定位编译开关
├── 列出所有相关源文件和头文件
└── 阅读核心数据结构定义

Phase 2: 入口点分析
├── 定位模块初始化函数 (SYS_INIT/vApplication*/rt_hw_*)
├── 定位公共 API 入口 (k_*/x*/rt_*)
├── 定位中断/异常入口 (PendSV_Handler/IRQ_Handler/trap_handler)
└── 追踪一条完整的 API 调用 → 内核实现 → 架构抽象路径

Phase 3: 深度分析
├── 逐个分析关键函数的实现
├── 追踪数据结构的生命周期 (init → use → destroy)
├── 分析错误处理路径和边界条件
├── 并分析 ARM/ARM64/RISC-V 三个架构的实现差异
└── 绘制模块间接口关系和数据流

Phase 4: 综合输出
├── 整理架构设计文档和详细设计文档（按模板）
├── 添加详细代码注释
├── 记录关键设计决策及其理由
├── 标注跨架构实现差异
└── 标注潜在问题和改进点
```

### 9.2 搜索策略

```bash
# Zephyr 源码搜索
grep -rn "k_thread_create" zephyr/kernel/
grep -rn "SYS_INIT" zephyr/subsys/ zephyr/drivers/
grep -rn "DT_DRV_COMPAT" zephyr/drivers/

# FreeRTOS 源码搜索
grep -rn "xTaskCreate\b" FreeRTOS/Source/
grep -rn "configUSE_" FreeRTOS/Source/include/FreeRTOS.h
grep -rn "vPortSVCHandler\|xPortPendSVHandler" FreeRTOS/Source/portable/

# RT-Thread 源码搜索
grep -rn "rt_thread_create\b" rt-thread/src/
grep -rn "rt_device_register" rt-thread/src/ rt-thread/components/
grep -rn "INIT_BOARD_EXPORT\|INIT_APP_EXPORT" rt-thread/

# 架构相关搜索 (ARM/ARM64/RISC-V)
grep -rn "PendSV\|SVCall\|SysTick" <arch_portable_dir>
grep -rn "mtvec\|mepc\|mstatus\|PLIC\|CLINT" <riscv_portable_dir>
grep -rn "VBAR_EL1\|ICC_\|GIC" <arm64_portable_dir>
```

### 9.3 并发分析

使用 `Agent` 工具并行分析：
- 同时分析一个模块的 `api.h` 和 `impl.c` 以理解接口与实现
- 同时分析 ARM、ARM64、RISC-V 三个架构的同一功能实现
- 同时分析调用者 (`caller.c`) 和被调用者 (`callee.c`) 以理解调用关系
- 同时分析 Kconfig/CMakeLists.txt 以理解编译配置

---
