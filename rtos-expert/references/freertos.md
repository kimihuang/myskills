# FreeRTOS 深度分析参考

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。汇编注释规范见 commenting-conventions.md。

#### FreeRTOS 特有的分析要点

```
1. 配置驱动: 一切行为由 FreeRTOSConfig.h 中的 config* 宏控制
2. 静态/动态分配: configSUPPORT_STATIC_ALLOCATION 决定对象分配方式
3. 临界区实现: taskENTER_CRITICAL()/taskEXIT_CRITICAL() 的不同实现 (关中断 vs 仅屏蔽部分)
4. Tickless idle: configUSE_TICKLESS_IDLE 下的低功耗调度逻辑
5. 协程遗留代码: configUSE_CO_ROUTINES 控制的 croutine.c (已废弃但仍有分析价值)
6. SMP 实现: FreeRTOS v11 kernel 引入的 Symmetric Multi-Processing
7. 内存方案对比: heap_1~5 五种堆实现的适用场景差异
```
### 6.2 FreeRTOS 深度分析

#### 6.2.1 任务管理与调度

```
FreeRTOS 优先级调度算法:

就绪任务链表:
    pxReadyTasksLists[configMAX_PRIORITIES]
    ├── 数组大小 = configMAX_PRIORITIES（由用户配置）
    ├── 每个优先级对应一个链表（List_t）
    ├── 插入: vListInsert()（按优先级顺序）
    └── 获取最高优先级: uxTopReadyPriority（位图加速）

常量时间调度:
    ├── uxTopReadyPriority 位图
    ├── taskSELECT_HIGHEST_PRIORITY_TASK()
    │   └── uxTopReadyPriority = __clz(~uxTopReadyPriority)
    └── 从 pxReadyTasksLists[uxTopReadyPriority] 取链表头

调度触发:
    ├── 任务阻塞: vTaskDelay() 延时, xQueueReceive() 等
    ├── 任务让出: taskYIELD() (同优先级时间片)
    ├── tick 中断: xTaskIncrementTick() 检测更高优先级任务就绪
    ├── ISR 通知: xSemaphoreGiveFromISR() 唤醒任务
    └── 任务创建: xTaskCreate() 新任务优先级 > 当前任务
    
SMP 调度 (FreeRTOS v11 kernel):
    ├── configNUMBER_OF_CORES 多核支持
    ├── 每 CPU 有独立的就绪链表 (pxCurrentTCBs[])
    ├── 任务亲和性: xCoreAffinityMask
    ├── 被动工作窃取: 空闲 CPU 从 busy CPU 窃取任务
    └── 自旋锁同步代替关中断
```

**关键分析点**：
1. `xTaskIncrementTick()` 的 tick 处理中检查抢占的完整逻辑
2. 时间片 (configUSE_TIME_SLICING) 的同优先级轮流策略
3. `vTaskDelayUntil()` 的绝对延时计算方法（避免累积误差）
4. SMP 版本中 `vTaskCoreAffinitySet()` 的实现
5. `configUSE_TASK_PREEMPTION_DISABLE` 禁抢占模式下的调度行为变化

#### 6.2.2 队列与同步机制

```
FreeRTOS 同步原语层次:

Queue (xQueue):
├── 底层数据传输机制
├── 支持按副本传递 (xQueueSend/xQueueReceive)
├── 阻塞等待 (portMAX_DELAY) 和超时等待
├── 从 ISR 发送/接收 (xQueueSendFromISR/xQueueReceiveFromISR)
├── Queue Set: 多队列同时等待 (xQueueCreateSet/xQueueSelectFromSet)
└── Queue Registry: 通过名称查找队列 (vQueueAddToRegistry)

Semaphore (基于 Queue 实现):
├── Binary Semaphore: Queue length=1, item size=0
├── Counting Semaphore: Queue length=count, item size=0
├── Recursive Mutex: 同任务可重复获取，计数释放
└── Mutex: 包含优先级继承 (PIP)

Event Groups:
├── 位掩码事件等待: xEventGroupWaitBits()
├── 可等待多个事件组合 (AND/OR)
├── 事件清除选项: 手动/自动清除
└── 从 ISR 设置: xEventGroupSetBitsFromISR()

Task Notifications (轻量级):
├── 每任务 32-bit 通知值
├── 比 Queue/Semaphore 快 ~45% (无需创建对象)
├── 发送: xTaskNotify() / xTaskNotifyFromISR()
├── 等待: ulTaskNotifyTake() / xTaskNotifyWait()
└── 限制: 只能一对一通知

Stream Buffers:
├── 面向流的字节传输
├── 生产者-消费者模型
├── Trigger Level: 达到 N 字节或超时后通知消费者
├── 无锁实现 (单生产者单消费者)
└── Message Buffers: 基于 Stream Buffer 的变长消息
```

**关键分析点**：
1. `xQueueGenericSend()` 的完整代码路径（copy/dequeue 逻辑）
2. 优先级继承 (Priority Inheritance) 在 Mutex 中的实现
3. Task Notification 的内部实现：为什么比 Queue 快
4. Stream Buffer 的无锁设计原理（head/tail 指针分离）
5. `xQueueReceiveFromISR` 与 `xQueueReceive` 的关键区别

#### 6.2.3 内存管理方案对比

```
FreeRTOS 五种堆实现 (heap_1 ~ heap_5):

heap_1.c:
├── 最简单的实现: 只分配不释放
├── 适用场景: 所有任务在启动时创建，永不删除
├── 确定性: O(1) 分配时间
├── 片段: 无
└── 选择: configTOTAL_HEAP_SIZE 固定大小

heap_2.c:
├── 可分配和释放，但不合并相邻空闲块
├── 适用场景: 重复分配/释放相同大小的任务
├── 分配: first-fit + 分割
├── 释放: 直接标记为空闲（不合并）
└── 缺点: 长时间运行产生大量碎片

heap_3.c:
├── 标准 malloc()/free() 的线程安全包装
├── 挂起调度器后调用标准库函数
├── 适用场景: 应用提供 malloc()/free()
└── 不确定性: 取决于底层 malloc 实现

heap_4.c:
├── 可分配、释放、合并相邻空闲块
├── 适用场景: 频繁创建/删除任务的应用
├── 分配: first-fit + 分割
├── 释放: 立即合并相邻空闲块
└── 特点: 常用选择，碎片较少

heap_5.c:
├── 基于 heap_4.c，支持跨多个非连续内存区域的堆
├── 适用场景: 系统有多个独立的 RAM 区域
│   (如 Internal SRAM + External SDRAM)
├── 初始化: vPortDefineHeapRegions() 注册多个 HeapRegion_t
└── 分配: 按注册顺序尝试各区域的 first-fit
```

**关键分析点**：
1. heap_4 的块链表结构 (`BlockLink_t`) 和空闲块合并算法
2. prvInsertBlockIntoFreeList() 的按地址排序插入
3. heap_2 vs heap_4 的碎片化程度对比
4. Static Allocation (configSUPPORT_STATIC_ALLOCATION) 的优缺点

#### 6.2.4 Tickless Idle 低功耗

```
FreeRTOS Tickless Idle 流程:

空闲钩子 (vApplicationIdleHook 或 Idle task):
    │
    ├── 当所有任务阻塞时，进入低功耗模式
    │
    ├── configUSE_TICKLESS_IDLE == 1:
    │   ├── 计算下一个唤醒时间 (xExpectedIdleTime)
    │   │   ├── 扫描 xDelayedTaskList 获取最小延时
    │   │   └── 计算 idle ticks 数
    │   │
    │   ├── 调用 portSUPPRESS_TICKS_AND_SLEEP(xExpectedIdleTime)
    │   │   ├── 停止 SysTick
    │   │   ├── 设置低功耗定时器唤醒 (RTC/低功耗 Timer)
    │   │   └── 进入 sleep/deep sleep
    │   │       └── WFI / WFE (Cortex-M)
    │   │       └── 等特定硬件低功耗指令
    │   │
    │   ├── 唤醒后:
    │   │   ├── 重新启动 SysTick
    │   │   ├── 计算实际睡眠的 ticks
    │   │   └── vTaskStepTick(xActualIdleTime)
    │   │       └── 补偿 tick 计数器
    │   │       └── 处理在此期间到期的延时任务
    │   │
    │   └── 重新调度
    │
    └── configUSE_TICKLESS_IDLE == 2 (用户自定义):
        └── 完全由用户控制低功耗进入和唤醒策略
```

**关键分析点**：
1. `xExpectedIdleTime` 的计算逻辑（需考虑 timer overflow）
2. `portSUPPRESS_TICKS_AND_SLEEP()` 的架构实现差异
3. `vTaskStepTick()` 中的延时链表补偿
4. SysTick 停止期间使用 RTC 计时的精度和功耗权衡

---
