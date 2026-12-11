# TRACE32 OS Awareness

> 遵守 SKILL.md 的输出语言规范与注意事项。

## 六、OS Awareness (内核感知调试)

### 6.1 OS 感知原理

```
OS Awareness 是 TRACE32 通过解析 OS 内核数据结构，
将底层寄存器/内存调试提升到 OS 任务/线程/进程层面的能力。

工作流程:
1. TRACE32 加载 OS 感知扩展 (扩展文件 .men)
2. 解析内核符号 (通过 ELF 符号表或 vmlinux)
3. 定位关键内核数据结构:
   ├── Linux: init_task → task_struct 链表
   ├── FreeRTOS: pxCurrentTCB → TCB 链表
   ├── Zephyr: _kernel → k_thread 结构
   └── RT-Thread: rt_thread 对象链表
4. 构建任务/线程列表
5. 支持任务级断点、任务上下文切换检测
```

### 6.2 Linux 内核感知调试

```cmm
; ============================================
; Linux 内核感知调试脚本
; ============================================

; 1. 加载 Linux 内核符号
Data.Load.Elf vmlinux /PATH /NoCODE

; 2. 加载 OS 感知扩展
TASK.CONFIG /Linux /Symbol "init_task" /Vmlinux vmlinux

; 3. 启用任务感知
TASK.ON

; 4. 查看任务列表
TASK.List

; 5. 查看特定任务
TASK.Display <task_id>

; 6. 任务级断点 (仅在指定进程/线程命中)
Break.Set 0x80100000 /TASK <task_id>

; 7. 查看当前任务
TASK.Current

; 8. 切换任务上下文
TASK.Switch <task_id>
```

### 6.3 FreeRTOS 内核感知调试

```cmm
; FreeRTOS OS 感知

; 加载 FreeRTOS 符号
Data.Load.Elf application.elf

; 配置 FreeRTOS 感知 (需要对应的 .men 文件)
TASK.CONFIG /FreeRTOS /Symbol "pxCurrentTCB"

; 启用
TASK.ON

; 查看任务列表 (含任务名、优先级、状态)
TASK.List

; 查看任务堆栈
TASK.Display /Stack <task_id>
```

---

