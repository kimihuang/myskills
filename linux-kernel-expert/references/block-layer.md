# block-layer

> 来源：原始 `SKILL.md`。范围：块层子系统（5.5，block/）。

### 5.5 块层（block/）

分析切入点：
- blk-mq：`block/blk-mq.c`, `block/blk-mq-tag.c`, `block/blk-mq-sched.c`
- I/O 调度器：`block/mq-deadline.c`, `block/kyber-iosched.c`, `block/bfq-iosched.c`
- bio 操作：`block/bio.c`
- 块设备核心：`block/genhd.c`, `block/blk-core.c`

关键分析点：
1. `submit_bio()` → blk-mq → 驱动硬件的完整路径
2. blk-mq 多队列架构：software staging queues vs hardware dispatch queues
3. bio 的克隆、分割、合并（plug list 的作用）
4. I/O 调度器的 dispatch 逻辑和时间点
5. NVMe 驱动的命令提交路径（doorbell 更新等）
