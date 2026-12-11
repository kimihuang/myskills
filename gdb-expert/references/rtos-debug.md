# GDB RTOS 调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 十、RTOS 调试

### 10.1 Zephyr RTOS 调试

```bash
# QEMU 调试
west build -b qemu_cortex_m3 -- -DOVERLAY_CONFIG=debug.conf
west debug                            # 自动启动 GDB

# 手动 GDB
arm-zephyr-eabi-gdb build/zephyr.elf
(gdb) target remote :1234

# Zephyr 常用调试信息
print *_kernel                         # 内核主结构
print *_kernel.threads                 # 线程列表
print *_kernel.current                 # 当前线程

# 查看线程堆栈使用
print ((struct _thread_stack *)thread)->stack_info.size
print ((struct _thread_stack *)thread)->stack_info.usage
```

### 10.2 FreeRTOS 调试

```bash
# GDB 辅助查看 FreeRTOS 状态

# 当前任务
print *pxCurrentTCB

# 任务列表
print *pxReadyTasksLists
print *xDelayedTaskList1

# TCB 内容
print *(TCB_t *)pxCurrentTCB
print pxCurrentTCB->pcTaskName
print pxCurrentTCB->uxPriority
print pxCurrentTCB->pxTopOfStack

# 栈高水位
print pxCurrentTCB->pxEndOfStack - pxCurrentTCB->pxTopOfStack

# 队列/信号量
print *(QueueHandle_t)0x20001234
```

### 10.3 RT-Thread 调试

```bash
# 线程信息
print *rt_current_thread
print rt_current_thread->name
print rt_current_thread->priority

# 线程链表
print *rt_object_container[RT_Object_Class_Thread]

# 定时器
print *rt_timer_list
```

---

