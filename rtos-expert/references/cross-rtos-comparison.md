# 跨 RTOS 对比分析参考

> 使用本参考前，先遵守 SKILL.md 的输出语言规范、分析铁律与 Output Contract。

## 七、跨 RTOS 对比分析指南

### 7.1 线程/任务管理对比

| 特性 | Zephyr | FreeRTOS | RT-Thread |
|------|--------|----------|-----------|
| 线程创建 API | `k_thread_create()` | `xTaskCreate()` / `xTaskCreateStatic()` | `rt_thread_create()` / `rt_thread_init()` |
| 优先级范围 | -NUM_COOP 到 NUM_PREEMPT-1 | 0 到 configMAX_PRIORITIES-1 | 0 到 RT_THREAD_PRIORITY_MAX-1 |
| 最高优先级值 | 负数 (协作) / 小值更高 | 大值更高 | 小值更高 |
| 最小栈大小 | 架构相关 (几百字节起) | configMINIMAL_STACK_SIZE | 可配置 (通常 512 字节起) |
| 时间片 | 支持 (CONFIG_TIMESLICING) | 支持 (同优先级默认开启) | 支持 (RT_THREAD_PRIORITY_MAX 条时间片) |
| 延时精度 | tick / k_timeout_t | tick 精度 | tick / rt_tick_t |
| SMP 支持 | 是 (CONFIG_SMP) | 是 (FreeRTOS v11 kernel) | 是 (RT-Thread Smart, 用户态) |
| 用户态线程 | CONFIG_USERSPACE | 否 (标准版无用户态) | RT-Thread Smart 有用户态 |
| 线程 CPU 亲和性 | 否 (由调度器自动选择) | 是 (xCoreAffinityMask, v11) | 是 (RT-Thread 多核绑定) |

### 7.2 同步机制对比

| 特性 | Zephyr | FreeRTOS | RT-Thread |
|------|--------|----------|-----------|
| 二进制信号量 | `k_sem_init(sem, 0, 1)` | `xSemaphoreCreateBinary()` | `rt_sem_create("name", 0, RT_IPC_FLAG_FIFO)` |
| 计数信号量 | `k_sem_init(sem, count, max)` | `xSemaphoreCreateCounting(max, count)` | `rt_sem_create("name", count, RT_IPC_FLAG_FIFO)` |
| 互斥量(基本) | `k_mutex_init()` 带 PCP | `xSemaphoreCreateMutex()` 带 PIP | `rt_mutex_create()` 带 PIP |
| 递归互斥量 | `k_mutex_init()` 不支持递归 | `xSemaphoreCreateRecursiveMutex()` | 不支持标准递归互斥 |
| 消息队列 | `k_msgq_init()` | `xQueueCreate()` | `rt_mq_create()` |
| 事件标志 | `k_event_init()` | `xEventGroupCreate()` | `rt_event_create()` |
| 任务通知 | `k_poll_event` / `k_poll_signal` | `xTaskNotify*()` (轻量级) | 通过 mailbox 变通 |
| 完成量 | `k_poll_signal` | 通过 Event Group 变通 | `rt_completion` |
| 邮箱 | 通过 msgq 替代 | 无原生支持 | `rt_mb_create()` (RT-Thread 独有) |
| 优先级继承 (PIP) | Mutex 默认支持 | Mutex 默认支持 | Mutex 默认支持 |
| 优先级天花板 (PCP) | Mutex 可选 | 无原生支持 | 无原生支持 |

### 7.3 定时器/超时对比

| 特性 | Zephyr | FreeRTOS | RT-Thread |
|------|--------|----------|-----------|
| 软件定时器 | `k_timer_init()` + `k_timer_start()` | `xTimerCreate()` + `xTimerStart()` | `rt_timer_create()` + `rt_timer_start()` |
| 单次/周期 | 支持周期模式 (K_TIMER_PERIODIC) | 支持 (auto-reload) | 支持 (RT_TIMER_FLAG_PERIODIC) |
| 定时器精度 | tick / k_timeout_t | tick 精度 | tick 精度 |
| 回调上下文 | 系统工作队列 / 自定义 work_q | 定时器服务任务 (daemon) | 系统 timer 线程 |
| 时间管理 | `k_uptime_get()` (64-bit) | `xTaskGetTickCount()` (32-bit) | `rt_tick_get()` (32-bit) |
| 溢出处理 | 64-bit 无溢出 | 32-bit 需软件处理溢出 | 32-bit 需软件处理溢出 |
| 超时 API | 统一 k_timeout_t (tick/ms/us/forever/no_wait) | 独立参数 portMAX_DELAY / pdMS_TO_TICKS() | 独立参数 RT_WAITING_FOREVER / rt_tick_from_millisecond() |

### 7.4 内存管理对比

| 特性 | Zephyr | FreeRTOS | RT-Thread |
|------|--------|----------|-----------|
| 通用堆 | sys_heap (TLSF) | heap_1~5 (first-fit + coalesce) | rt_malloc/rt_free (small memory) |
| 固定块池 | k_mem_slab | 通过 Queue 变通 (item size=actual data) | rt_mp_create() |
| 多尺寸块 | sys_mem_blocks | 不支持原生 | 通过多个 mempool 变通 |
| 动态申请 | 支持 (k_malloc) | pvPortMalloc() | rt_malloc() |
| 静态分配 | 全面支持 | configSUPPORT_STATIC_ALLOCATION | rt_object_init() 系列 |
| 线程栈保护 | MPU/MMU 栈 guard | MPU Stack Overflow Detection | 软件栈检查 + 可选 MPU |
| 内存统计 | CONFIG_SYS_HEAP_RUNTIME_STATS | uxTaskGetStackHighWaterMark() | list_memheap/list_mempool |
| 堆碎片化 | 较低 (TLSF 算法) | heap_4 中等 / heap_2 高 | 取决于使用方式 |

---
