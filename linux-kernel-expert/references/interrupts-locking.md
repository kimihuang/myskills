# interrupts-locking

> 来源：原始 `SKILL.md`。范围：中断子系统（5.6）与锁/同步机制（5.7）。

### 5.6 中断子系统（kernel/irq/ + arch/）

分析切入点：
- 通用框架：`kernel/irq/irqdesc.c`, `kernel/irq/handle.c`, `kernel/irq/chip.c`, `kernel/irq/manage.c`
- 中断域：`kernel/irq/irqdomain.c`
- 架构相关：`arch/<arch>/kernel/irq.c`
- softirq：`kernel/softirq.c`
- tasklet/workqueue：`kernel/softirq.c` (tasklet), `kernel/workqueue.c`

关键分析点：
1. 中断注册：`request_irq()` → `__setup_irq()` → irqchip callback
2. 中断分发：`handle_irq()` → `__handle_domain_irq()` → `generic_handle_irq()` → handler
3. softirq 触发和执行时机（`__do_softirq` 的关键路径和 ksoftirqd）
4. workqueue 的 worker pool 管理和 CMWQ 设计

### 5.7 锁与同步（kernel/locking/）

分析切入点：
- spinlock：`kernel/locking/spinlock.c`, `include/linux/spinlock.h`
- mutex：`kernel/locking/mutex.c`
- rwsem：`kernel/locking/rwsem.c`
- RCU：`kernel/rcu/`
- completion：`kernel/sched/completion.c`
- memory barriers：`arch/arm64/include/asm/barrier.h` (dmb/dsb/isb), `include/asm-generic/barrier.h`

关键分析点：
1. spinlock 的 ARM64 queued spinlock 实现 (`arch/arm64/include/asm/spinlock.h`)
2. mutex 的 optimistic spinning 和 MCS lock 实现
3. RCU 的宽限期 (grace period) 检测机制和回调调用
4. SRCU 与经典 RCU 的区别和使用场景
5. ARM64 memory barrier 架构实现：dmb/dsb/isb 的完整语义和各自使用场景
6. `smp_mb()` → `dmb ish`, `smp_wmb()` → `dmb ishst`, `smp_rmb()` → `dmb ishld`
