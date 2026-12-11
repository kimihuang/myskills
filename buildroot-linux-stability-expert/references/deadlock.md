# 死锁与 Hung Task 参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

## 四、死锁分析

### 4.1 Lockdep 使用

#### 启用 Lockdep

```kconfig
CONFIG_LOCKDEP=y
CONFIG_PROVE_LOCKING=y
CONFIG_DEBUG_LOCK_ALLOC=y
```

**注意**：Lockdep 有显著性能开销（~5x 慢），仅在调试构建中启用

#### Lockdep 报告解读

```
=====================================================
WARNING: possible circular locking dependency detected
------------------------------------------------------
task/1234 is trying to acquire lock:
ffff0000c1234560 (&dev->lock){+.+.}-{3:3}, at: my_driver_ioctl+0x48/0x120

but task is already holding lock:
ffff0000c1234ab0 (&data->mutex){+.+.}-{3:3}, at: my_driver_ioctl+0x20/0x120

which lock already depends on the new lock.
```

**关键信息**：
- `possible circular locking dependency` — 检测到潜在循环依赖
- 第一段：当前任务试图获取的锁及其调用点
- 第二段：当前任务已持有的锁及其获取点
- 后续：已有的锁依赖链（从新锁回溯到已持锁的路径）

**分析步骤**：
1. 提取两条锁获取路径
2. 确认是否存在真正的 ABBA 死锁
3. 检查是否为误报（不同执行上下文的合法嵌套）
4. 修复：统一锁获取顺序或使用 `spin_lock_nested`/`mutex_lock_nested` 标注

#### Lockdep 类别标记

```c
/* 单锁多实例场景（如 per-device lock）需标注子类 */
spin_lock_nested(&dev->lock, SINGLE_DEPTH_NESTING);

/* 或使用自定义 lock_class_key */
static struct lock_class_key my_lock_key;
spin_lock_init_key(&dev->lock, &my_lock_key);
```

### 4.2 Spinlock 死锁

#### 典型场景

**场景 1：中断上下文中重复获取**

```c
/* 错误：中断处理函数中获取已在其他地方持有的 spinlock */
spin_lock(&dev->lock);
process_data(dev);
    → 中断发生
    → irq_handler()
    → spin_lock(&dev->lock);  /* 死锁！同 CPU 重复获取 */
```

**修复**：使用 `spin_lock_irqsave`/`spin_lock_bh`

```c
unsigned long flags;
spin_lock_irqsave(&dev->lock, flags);
process_data(dev);
spin_unlock_irqrestore(&dev->lock, flags);

/* IRQ handler 中仍用 spin_lock / spin_unlock（中断已关） */
```

**场景 2：关中断后调用睡眠函数**

```c
spin_lock_irqsave(&dev->lock, flags);
kmalloc(size, GFP_KERNEL);  /* BUG: 可能睡眠！应使用 GFP_ATOMIC */
spin_unlock_irqrestore(&dev->lock, flags);
```

**检测**：`CONFIG_DEBUG_ATOMIC_SLEEP=y`，在可能睡眠的函数中检查 `preempt_count`

### 4.3 Soft Lockup / Hard Lockup

#### Soft Lockup

```
BUG: soft lockup - CPU#0 stuck for 22s! [kworker/0:1:123]
Modules linked in: my_driver ...
CPU: 0 PID: 123 Comm: kworker/0:1 Tainted: G        W
```

**常见嵌入式原因**：
- 驱动中无睡眠的轮询循环（如等待硬件状态位 `while (!(readl(base + STATUS) & BIT));`）
- spinlock 长时间争用
- 大量计算未让出 CPU

**修复**：
```c
/* 替换忙等待为睡眠等待 */
while (!(readl(base + STATUS) & BIT)) {
    if (time_after(jiffies, timeout)) {
        dev_err(dev, "timeout waiting for STATUS\n");
        return -ETIMEDOUT;
    }
    cpu_relax();   /* 或 cond_resched() 在进程上下文 */
}

/* 更好的方式：使用等待队列 */
wait_event_timeout(dev->waitq, readl(base + STATUS) & BIT, msecs_to_jiffies(1000));
```

#### Hard Lockup

```
NMI watchdog: BUG: hard lockup - CPU#1 stuck for 23s!
```

**常见嵌入式原因**：
- 长时间关中断后死循环
- MMIO 读操作挂死（设备未响应，CPU 在总线等待）
- PLL/Clock 未正确使能导致总线挂起

**MMIO 挂死防护**：

```c
/* 不要直接 readl 无超时保护 */
val = readl(base + REG);  /* 可能永远不返回 */

/* 使用超时轮询替代 */
int retry = 1000;
while (!(readl(base + STATUS) & READY) && --retry)
    udelay(1);
if (!retry) {
    dev_err(dev, "device not ready, possible bus hang\n");
    return -ETIMEDOUT;
}
```

### 4.4 Hung Task

```
INFO: task kworker/0:1:123 blocked for more than 120 seconds.
      Tainted: G        W
"echo 0 > /proc/sys/kernel/hung_task_timeout_secs" disables this message.
task:kworker/0:1   state:D stack:    0 pid:  123 ppid:   2
Call trace:
 __switch_to+0x0/0xc0
 schedule+0x0/0x100
 schedule_timeout+0x0/0x40
 wait_for_completion+0x0/0x80
 my_driver_init+0x0/0x200
 do_one_initcall+0x0/0x1c0
```

**分析**：
1. 确认 `state:D`（TASK_UNINTERRUPTIBLE）— 不可中断等待
2. 从 Call trace 找到等待的资源
3. 追踪该资源的提供者是否完成或死锁

**调整阈值**：
```bash
# 临时调整
echo 30 > /proc/sys/kernel/hung_task_timeout_secs
# 永久调整：/etc/sysctl.conf
kernel.hung_task_timeout_secs = 30
```
