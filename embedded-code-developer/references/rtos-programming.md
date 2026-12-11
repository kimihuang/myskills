# RTOS 任务编程参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。

## 五、RTOS 任务代码编写指南

### 5.1 Zephyr 任务编写

```c
/**
 * @file app_main.c
 * @brief Zephyr RTOS 多任务应用程序示例
 *
 * 演示:
 * - 线程创建 (静态 + 动态栈)
 * - 信号量 (计数信号量)
 * - 消息队列 (线程间数据传输)
 * - 互斥量 (共享资源保护)
 * - 工作队列 (延迟和周期性任务)
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(app_main, LOG_LEVEL_INF);

/* ========== 设备 ========== */
#define LED0_NODE DT_ALIAS(led0)
static const struct gpio_dt_spec led = GPIO_DT_SPEC_GET(LED0_NODE, gpios);

/* ========== 线程栈 (静态分配) ========== */
#define SENSOR_STACK_SIZE  1024
#define PROCESSOR_STACK_SIZE 2048

K_THREAD_STACK_DEFINE(sensor_stack, SENSOR_STACK_SIZE);
K_THREAD_STACK_DEFINE(processor_stack, PROCESSOR_STACK_SIZE);

/* ========== 线程控制块 ========== */
static struct k_thread sensor_thread_data;
static struct k_thread processor_thread_data;

/* ========== 同步对象 ========== */
static K_SEM_DEFINE(sensor_sem, 0, 1);           /* 初始计数 0, 最大 1 */
static K_MUTEX_DEFINE(data_mutex);                /* 保护共享数据 */
static K_MSGQ_DEFINE(data_msgq, sizeof(uint32_t), 16, 4); /* 消息队列 */

/* ========== 工作队列 ========== */
static struct k_work_delayable status_work;       /* 可延迟的工作项 */

/* ========== 共享数据 ========== */
static uint32_t g_latest_value;                   /* 受 data_mutex 保护 */
static uint32_t g_error_count;                    /* 受 data_mutex 保护 */

/* ========== 传感器读取线程 ========== */
static void sensor_thread(void *arg1, void *arg2, void *arg3)
{
    uint32_t sensor_raw;

    while (1) {
        /* 模拟传感器读取 */
        sensor_raw = k_cycle_get_32() & 0xFFF;

        /* 放入消息队列 (如果队列满则等待最多 100ms) */
        if (k_msgq_put(&data_msgq, &sensor_raw, K_MSEC(100)) != 0) {
            k_mutex_lock(&data_mutex, K_FOREVER);
            g_error_count++;
            k_mutex_unlock(&data_mutex);
        }

        /* 通知处理线程有新数据 */
        k_sem_give(&sensor_sem);

        /* 每 100ms 采样一次 */
        k_sleep(K_MSEC(100));
    }
}

/* ========== 数据处理线程 ========== */
static void processor_thread(void *arg1, void *arg2, void *arg3)
{
    uint32_t value;
    static uint32_t sum;
    static uint32_t count;

    while (1) {
        /* 等待传感器数据 (超时 500ms 防止死等) */
        if (k_sem_take(&sensor_sem, K_MSEC(500)) != 0) {
            LOG_WRN("sensor timeout, no data for 500ms");
            continue;
        }

        /* 从消息队列读取数据 */
        if (k_msgq_get(&data_msgq, &value, K_NO_WAIT) != 0) {
            continue;
        }

        /* 处理数据 (加锁保护共享变量) */
        k_mutex_lock(&data_mutex, K_FOREVER);
        g_latest_value = value;
        sum += value;
        count++;
        k_mutex_unlock(&data_mutex);

        /* 控制 LED (每收到 10 个数据点切换) */
        if (count % 10 == 0) {
            gpio_pin_toggle_dt(&led);
        }
    }
}

/* ========== 状态上报工作项 ========== */
static void status_work_handler(struct k_work *work)
{
    uint32_t latest, errors;

    k_mutex_lock(&data_mutex, K_FOREVER);
    latest = g_latest_value;
    errors = g_error_count;
    k_mutex_unlock(&data_mutex);

    LOG_INF("status: latest=%u, errors=%u", latest, errors);

    /* 重新调度: 5 秒后再次执行 */
    k_work_schedule(&status_work, K_SECONDS(5));
}

/* ========== 主函数 ========== */
int main(void)
{
    LOG_INF("application starting...");

    /* 初始化 GPIO */
    if (!device_is_ready(led.port)) {
        LOG_ERR("LED device not ready");
        return -ENODEV;
    }
    gpio_pin_configure_dt(&led, GPIO_OUTPUT_ACTIVE);

    /* 创建线程 */
    k_thread_create(&sensor_thread_data, sensor_stack,
                    K_THREAD_STACK_SIZEOF(sensor_stack),
                    sensor_thread, NULL, NULL, NULL,
                    K_PRIO_PREEMPT(5), 0, K_NO_WAIT);

    k_thread_create(&processor_thread_data, processor_stack,
                    K_THREAD_STACK_SIZEOF(processor_stack),
                    processor_thread, NULL, NULL, NULL,
                    K_PRIO_PREEMPT(3), 0, K_NO_WAIT);

    /* 初始化定时上报工作 */
    k_work_init_delayable(&status_work, status_work_handler);
    k_work_schedule(&status_work, K_SECONDS(5));

    LOG_INF("application started");

    return 0;
}
```

### 5.2 FreeRTOS 任务编写

```c
/**
 * @file app_main.c
 * @brief FreeRTOS 多任务应用程序示例
 *
 * 演示:
 * - 任务创建 (xTaskCreate)
 * - 队列 (xQueue)
 * - 信号量 (SemaphoreHandle_t)
 * - 互斥量 (SemaphoreHandle_t + 优先级继承)
 * - 软件定时器 (xTimer)
 * - 任务通知 (ulTaskNotifyTake)
 */

#include <stdio.h>
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include "timers.h"

/* ========== 任务句柄和参数 ========== */
static TaskHandle_t  sensor_task_handle;
static TaskHandle_t  processor_task_handle;
#define SENSOR_TASK_PRIO     (tskIDLE_PRIORITY + 3)
#define PROCESSOR_TASK_PRIO  (tskIDLE_PRIORITY + 2)
#define SENSOR_STACK_SIZE    (configMINIMAL_STACK_SIZE * 2)
#define PROCESSOR_STACK_SIZE (configMINIMAL_STACK_SIZE * 3)

/* ========== 队列和信号量 ========== */
static QueueHandle_t        data_queue;      /* 传感器数据队列 */
static SemaphoreHandle_t    data_mutex;      /* 互斥量 (保护共享数据) */
static SemaphoreHandle_t    data_ready_sem;  /* 二进制信号量 */

/* ========== 软件定时器 ========== */
static TimerHandle_t       status_timer;     /* 状态上报定时器 */

/* ========== 共享数据 (受 data_mutex 保护) ========== */
static uint32_t g_latest_value = 0;
static uint32_t g_error_count  = 0;

/* ========== 传感器任务 ========== */
static void vSensorTask(void *pvParameters)
{
    uint32_t sensor_raw;
    TickType_t xLastWakeTime = xTaskGetTickCount();

    for (;;) {
        /* 模拟传感器读取 */
        sensor_raw = xTaskGetTickCount() & 0xFFF;

        /* 发送到队列 (最多等待 100ms) */
        if (xQueueSend(data_queue, &sensor_raw, pdMS_TO_TICKS(100)) != pdPASS) {
            xSemaphoreTake(data_mutex, portMAX_DELAY);
            g_error_count++;
            xSemaphoreGive(data_mutex);
        }

        /* 信号量通知 (ISR 安全: 此处在任务中直接 give) */
        xSemaphoreGive(data_ready_sem);

        /* 精确延时: 100ms 周期 */
        vTaskDelayUntil(&xLastWakeTime, pdMS_TO_TICKS(100));
    }
}

/* ========== 数据处理任务 ========== */
static void vProcessorTask(void *pvParameters)
{
    uint32_t value;
    uint32_t sum = 0;
    uint32_t count = 0;

    for (;;) {
        /* 等待数据通知 (超时 500ms) */
        if (xSemaphoreTake(data_ready_sem, pdMS_TO_TICKS(500)) != pdPASS) {
            printf("[WARN] data timeout\n");
            continue;
        }

        /* 从队列读取 */
        if (xQueueReceive(data_queue, &value, 0) != pdPASS) {
            continue;
        }

        /* 更新共享数据 (临界区保护) */
        xSemaphoreTake(data_mutex, portMAX_DELAY);
        g_latest_value = value;
        sum += value;
        count++;
        xSemaphoreGive(data_mutex);
    }
}

/* ========== 状态定时器回调 (定时器服务任务中执行) ========== */
static void vStatusTimerCallback(TimerHandle_t xTimer)
{
    uint32_t latest, errors;

    xSemaphoreTake(data_mutex, portMAX_DELAY);
    latest = g_latest_value;
    errors = g_error_count;
    xSemaphoreGive(data_mutex);

    printf("[STATUS] latest=%lu, errors=%lu\n", (unsigned long)latest,
           (unsigned long)errors);
}

/* ========== 主函数 ========== */
int main(void)
{
    /* 创建队列 (16 个 uint32_t 元素) */
    data_queue = xQueueCreate(16, sizeof(uint32_t));
    configASSERT(data_queue != NULL);

    /* 创建互斥量 (启用优先级继承) */
    data_mutex = xSemaphoreCreateMutex();
    configASSERT(data_mutex != NULL);

    /* 创建二进制信号量 (初始不可用) */
    data_ready_sem = xSemaphoreCreateBinary();
    configASSERT(data_ready_sem != NULL);

    /* 创建状态定时器 (周期 5 秒) */
    status_timer = xTimerCreate("StatusTimer",
                                pdMS_TO_TICKS(5000),
                                pdTRUE,  /* 自动重载 */
                                NULL,
                                vStatusTimerCallback);
    configASSERT(status_timer != NULL);
    xTimerStart(status_timer, 0);

    /* 创建任务 */
    (void)xTaskCreate(vSensorTask, "Sensor",
                      SENSOR_STACK_SIZE, NULL,
                      SENSOR_TASK_PRIO, &sensor_task_handle);

    (void)xTaskCreate(vProcessorTask, "Processor",
                      PROCESSOR_STACK_SIZE, NULL,
                      PROCESSOR_TASK_PRIO, &processor_task_handle);

    /* 启动调度器 (永不返回) */
    vTaskStartScheduler();

    /* 不应到达此处 */
    for (;;);
    return 0;
}

/* ========== FreeRTOS 钩子函数 ========== */
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName)
{
    printf("[FATAL] Stack overflow in task: %s\n", pcTaskName);
    /* 进入死循环以便调试器捕获 */
    for (;;);
}

void vApplicationMallocFailedHook(void)
{
    printf("[FATAL] Malloc failed\n");
    for (;;);
}
```

### 5.3 RT-Thread 任务编写

```c
/**
 * @file app_main.c
 * @brief RT-Thread 多线程应用程序示例
 *
 * 演示:
 * - 动态线程创建 (rt_thread_create)
 * - 静态线程初始化 (rt_thread_init)
 * - 信号量 (rt_sem)
 * - 互斥量 (rt_mutex + 优先级继承)
 * - 消息队列 (rt_mq)
 * - 邮箱 (rt_mb)
 * - 软件定时器 (rt_timer)
 */

#include <rtthread.h>
#include <rtdevice.h>

/* ========== 线程控制块和栈 ========== */
static struct rt_thread sensor_thread;
static struct rt_thread processor_thread;
static char sensor_stack[1024];
static char processor_stack[2048];

/* ========== IPC 对象 ========== */
static rt_sem_t  data_ready_sem = RT_NULL;
static rt_mutex_t data_mutex = RT_NULL;
static rt_mq_t   data_mq = RT_NULL;

/* ========== 共享数据 ========== */
static rt_uint32_t g_latest_value = 0;
static rt_uint32_t g_error_count  = 0;

/* ========== 传感器线程入口 ========== */
static void sensor_thread_entry(void *parameter)
{
    rt_uint32_t sensor_raw;

    while (1) {
        /* 模拟传感器读取 */
        sensor_raw = rt_tick_get() & 0xFFF;

        /* 发送到消息队列 (等待 100 tick) */
        if (rt_mq_send(data_mq, &sensor_raw, sizeof(sensor_raw)) != RT_EOK) {
            rt_mutex_take(data_mutex, RT_WAITING_FOREVER);
            g_error_count++;
            rt_mutex_release(data_mutex);
        }

        /* 释放信号量 */
        rt_sem_release(data_ready_sem);

        /* 延时 100ms */
        rt_thread_mdelay(100);
    }
}

/* ========== 数据处理器线程入口 ========== */
static void processor_thread_entry(void *parameter)
{
    rt_uint32_t value;
    rt_uint32_t sum = 0;
    rt_uint32_t count = 0;

    while (1) {
        /* 等待数据 (超时 500ms) */
        if (rt_sem_take(data_ready_sem, rt_tick_from_millisecond(500)) != RT_EOK) {
            rt_kprintf("[WARN] data timeout\n");
            continue;
        }

        /* 从消息队列接收 */
        if (rt_mq_recv(data_mq, &value, sizeof(value), RT_WAITING_NO) != RT_EOK) {
            continue;
        }

        /* 更新共享数据 */
        rt_mutex_take(data_mutex, RT_WAITING_FOREVER);
        g_latest_value = value;
        sum += value;
        count++;
        rt_mutex_release(data_mutex);
    }
}

/* ========== 定时器回调 ========== */
static void status_timer_callback(void *parameter)
{
    rt_uint32_t latest, errors;

    rt_mutex_take(data_mutex, RT_WAITING_FOREVER);
    latest = g_latest_value;
    errors = g_error_count;
    rt_mutex_release(data_mutex);

    rt_kprintf("[STATUS] latest=%u, errors=%u\n", latest, errors);
}

/* ========== 主函数 ========== */
int main(void)
{
    rt_kprintf("RT-Thread application starting...\n");

    /* 创建信号量 (初始值 0, 最大值 1) */
    data_ready_sem = rt_sem_create("data_sem", 0, RT_IPC_FLAG_FIFO);
    RT_ASSERT(data_ready_sem != RT_NULL);

    /* 创建互斥量 (启用优先级继承) */
    data_mutex = rt_mutex_create("data_mtx", RT_IPC_FLAG_PRIO);
    RT_ASSERT(data_mutex != RT_NULL);

    /* 创建消息队列 (16 个元素, 每个 sizeof(uint32_t)) */
    data_mq = rt_mq_create("data_mq", sizeof(rt_uint32_t), 16, RT_IPC_FLAG_FIFO);
    RT_ASSERT(data_mq != RT_NULL);

    /* 初始化传感器线程 (静态) */
    rt_thread_init(&sensor_thread,
                   "sensor",
                   sensor_thread_entry,
                   RT_NULL,
                   sensor_stack, sizeof(sensor_stack),
                   RT_THREAD_PRIORITY_MAX - 3,  /* 优先级 */
                   10);  /* 时间片 */
    rt_thread_startup(&sensor_thread);

    /* 创建处理器线程 (动态) */
    processor_thread_handle = rt_thread_create("processor",
                                                processor_thread_entry,
                                                RT_NULL,
                                                processor_stack_size,
                                                RT_THREAD_PRIORITY_MAX - 2,
                                                10);
    if (processor_thread_handle != RT_NULL) {
        rt_thread_startup(processor_thread_handle);
    }

    /* 创建定时器 (周期 5 秒) */
    rt_timer_t status_timer = rt_timer_create("status",
                                               status_timer_callback,
                                               RT_NULL,
                                               rt_tick_from_millisecond(5000),
                                               RT_TIMER_FLAG_PERIODIC |
                                               RT_TIMER_FLAG_SOFT_TIMER);
    if (status_timer != RT_NULL) {
        rt_timer_start(status_timer);
    }

    rt_kprintf("application started\n");
    return 0;
}
```
