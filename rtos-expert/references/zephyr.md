# Zephyr RTOS 深度分析参考

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。

#### Zephyr 特有的分析要点

```
1. 内核对象生命周期: k_*_init() → k_*_start() → k_*_stop() → k_*_cleanup()
2. 设备模型: DEVICE_DT_DEFINE → SYS_INIT 级别 → init_fn → pm_device_state_set
3. 线程调度: z_ready_thread() → z_swap() → z_arch_switch() → PendSV/SW_IRQ 上下文切换
4. Devicetree 驱动绑定: DT_DRV_COMPAT → DT_INST_FOREACH_STATUS_OKAY → DEVICE_DT_INST_DEFINE
5. ISO C 兼容性: 内核头文件必须兼容 C99/C11, 线程局部存储 (__thread)
6. 构建系统级联: Kconfig → CMake → Devicetree → 编译目标
```
### 6.1 Zephyr RTOS 深度分析

#### 6.1.1 内核启动全流程

```
硬件 Reset
    │
    ├── __reset (arch/<arch>/core/reset.S)
    │   ├── 初始化栈指针 (MSP/SP_EL1)
    │   ├── 复制 data section
    │   ├── 清零 BSS
    │   ├── 配置 MPU/MMU（如启用）
    │   └── 跳转到 z_cstart()
    │
    ▼
z_cstart() (kernel/init.c)
    │
    ├── z_prep_c()
    │   ├── 早期 boot banner 打印
    │   ├── z_early_rand_get() (早期随机数)
    │   └── 架构相关初始化
    │
    ├── z_sys_init_run_level(_SYS_INIT_LEVEL_PRE_KERNEL_1)
    │   └── 执行 PRE_KERNEL_1 级别的 SYS_INIT 函数
    │
    ├── z_sys_init_run_level(_SYS_INIT_LEVEL_PRE_KERNEL_2)
    │   └── 执行 PRE_KERNEL_2 级别的 SYS_INIT 函数
    │
    ├── --- 切换到主线程和后台线程 ---
    │
    ├── z_cstart() 创建 _main_thread 和 _idle_thread
    │   └── CREATE_THREAD(_main_thread, bg_thread_main, ..., &_idle_threads[0])
    │
    ├── z_sys_post_kernel() → 后续初始化由 bg_thread_main 处理
    │
    ▼
bg_thread_main() — 内核后台线程（最低优先级之一）
    │
    ├── z_sys_init_run_level(_SYS_INIT_LEVEL_POST_KERNEL)
    ├── z_sys_init_run_level(_SYS_INIT_LEVEL_APPLICATION)
    ├── z_sys_init_run_level(_SYS_INIT_LEVEL_SMP) (仅 SMP)
    │
    └── boot_banner() → 系统完全就绪
```

**关键分析点**：
1. init level 的分类和顺序 (PRE_KERNEL_1/2 → POST_KERNEL → APPLICATION → SMP)
2. `_main_thread` 和 `_idle_thread` 的创建时机
3. 为什么需要后台线程 (避免在 early boot 阶段使用完整内核功能)
4. SMP 启动时 secondary CPU 的 `smp_init_top()` 和 init level 同步

#### 6.1.2 调度器核心

**调度算法**：

```
Zephyr 使用基于优先级的抢占式调度，辅以时间片轮转：

就绪队列数据结构 (_ready_q):
├── 红黑树 (rb-tree): O(log N) 插入/删除/查找最高优先级
│   └── key = 线程优先级 (prio)
│   └── qnode_rb 链接
└── 运行队列缓存 (cache): O(1) 获取下一个线程
    └── 缓存最近的调度决策结果

多级队列 (CONFIG_SCHED_MULTIQ):
├── 按优先级分为多个就绪队列
├── 每个队列内按 FIFO 顺序
└── 减少红黑树操作的锁竞争（多核场景）

调度时机:
├── 显式让出: k_yield(), k_sleep(), k_sem_take(K_NO_WAIT)
├── 阻塞操作: k_sem_take(timeout), k_msgq_get(timeout) 等
├── 中断返回: 唤醒的最高优先级线程 > 当前线程
├── 时间片到期: 同优先级线程轮流运行 (CONFIG_TIMESLICING)
├── 抢占点: 线程被更高优先级线程抢占
└── SMP 工作窃取: 空闲 CPU 从其他 CPU 的就绪队列窃取线程
```

**上下文切换路径**:

```
z_swap() → 触发架构相关的上下文切换
    │
    ├── CONFIG_SWAP_NONATOMIC 路径
    │   └── do_swap() → arch_switch()
    │       └── 汇编实现: 保存当前线程 callee-saved → 恢复新线程 callee-saved
    │
    └── 传统路径 (原子性)
        └── arch_switch() (内联汇编)
```

**关键分析点**：
1. `z_swap()` 中的关键临界区：为什么在交换过程中不能开中断
2. SMP 下的调度锁 (`sched_spinlock`) 的粒度
3. Meta-IRQ (CONFIG_SCHED_METAIRQ) 的实现：允许高优先级中断抢占比调度器更低的代码
4. 协作线程 (负优先级) 的特殊处理：不参与抢占，需显式让出
5. `k_thread_priority_set()` 中优先级变更后的重新调度逻辑

#### 6.1.3 设备驱动模型

```
Zephyr 设备模型的核心设计: 编译时绑定 + 运行时初始化

设备定义 (driver code):
    DEVICE_DT_DEFINE(dev_node, init_fn, pm_device, data_ptr, cfg_ptr,
                     level, prio, api_ptr)

宏展开效果:
    → 生成 struct device 实例
    → 注册到 .z_device_PRE_KERNEL_1 / .z_device_POST_KERNEL / ... section
    → linker script 自动按 level 排序

设备初始化流程:
    1. 编译时: 编译器将 struct device 放入对应的 init section
    2. 链接时: linker 按 level 排序 device 指针数组
    3. 运行时: SYS_INIT() 级别遍历 → 调用每个 device 的 init_fn
    4. 就绪: device->state 设为 DEVICE_STATE_READY

设备 API 调度:
    struct device_api {
        void (*func1)(const struct device *dev, ...);
        int (*func2)(const struct device *dev, ...);
    };
    → __device_driver_api() → 通过 dev->api->func(dev, ...) 调用

Devicetree 驱动匹配:
    #define DT_DRV_COMPAT vendor,my_device
    #define MY_DEVICE_INIT(inst)
        DEVICE_DT_INST_DEFINE(inst, init_fn, NULL, &data[inst], &cfg[inst],
                              POST_KERNEL, MY_DEVICE_INIT_PRIORITY,
                              &my_device_api);
    DT_INST_FOREACH_STATUS_OKAY(MY_DEVICE_INIT)
```

**关键分析点**：
1. DEVICE_DT_DEFINE 生成的完整代码结构
2. init level section 的 linker 脚本实现 (`.z_device_*` sections)
3. 设备依赖关系：`DEVICE_DT_GET()` 获取依赖设备的编译时引用
4. 设备电源管理状态机：`ACTIVE → SUSPENDING → SUSPENDED → RESUMING → ACTIVE`
5. Sensor/SPI/I2C 等子系统驱动 API 的设计模式

#### 6.1.4 内存管理

```
Zephyr 内存分配器层次:

Memory Heaps (k_heap / sys_heap):
├── 通用堆分配器 (支持多块内存池)
├── 线程安全 (spinlock 保护)
├── 支持 aligned allocation
├── 内存统计 (CONFIG_SYS_HEAP_RUNTIME_STATS)
└── k_heap_alloc() / k_heap_free()

Memory Slabs (k_mem_slab):
├── 固定大小内存块池
├── O(1) 分配和释放
├── 等待机制: slab 空时阻塞等待
└── k_mem_slab_alloc() / k_mem_slab_free()

Memory Blocks (sys_mem_blocks):
├── 多尺寸分配器 (支持多种 block size)
├── 基于 buddy algorithm
├── 无等待 (不阻塞，失败即返回)
└── sys_mem_blocks_alloc() / sys_mem_blocks_free()

Memory Pool (k_mem_pool, 已废弃):
├── 传统多分区内存池
├── Quad-block memory allocation
└── 功能被 sys_heap + k_mem_slab 替代

用户态内存 (CONFIG_USERSPACE):
├── Memory domains (k_mem_domain)
├── 内存分区 (k_mem_partition)
└── 用户态线程只能访问已授权的内存区域
```

**关键分析点**：
1. `sys_heap` 的 alloc/free 算法实现（TLSF: Two-Level Segregated Fit）
2. `k_mem_slab` 的 wait queue 设计和优先级继承
3. 用户态内存访问的 MPU/MMU 强制机制

---
