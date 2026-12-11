# 驱动崩溃参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

### 6.1 驱动崩溃常见模式

#### 模式 1：空指针解引用（最常见）

```c
/* 典型代码模式 */
static int my_driver_probe(struct platform_device *pdev)
{
    struct my_dev *dev = dev_get_drvdata(&pdev->dev);
    /* dev 可能为 NULL（probe 被多次调用或 devm_kzalloc 失败） */
    dev->reg = readl(dev->base + CTRL);  /* panic if dev == NULL */
}
```

**防护**：
```c
if (!dev)
    return -EINVAL;
```

#### 模式 2：释放后使用（UAF）

```c
/* 典型代码模式 */
static void my_driver_remove(struct platform_device *pdev)
{
    struct my_dev *dev = dev_get_drvdata(&pdev->dev);
    free_irq(dev->irq, dev);
    kfree(dev);          /* 释放 */
    /* 但 IRQ 可能还在处理中或 work 还在队列中 */
}

static irqreturn_t my_irq_handler(int irq, void *data)
{
    struct my_dev *dev = data;
    schedule_work(&dev->work);  /* UAF: dev 已被 kfree */
}
```

**修复**：使用 `devm_*` 资源管理或确保释放前取消所有异步操作

#### 模式 3：竞态条件

```c
/* 典型：open/release 与中断的竞态 */
static int my_driver_open(struct inode *inode, struct file *filp)
{
    /* 开中断后再设置数据，中断可能在设置前触发 */
    enable_irq(dev->irq);
    dev->opened = 1;    /* IRQ handler 可能已执行并检查 dev->opened */
}
```

**修复**：先设置状态再开中断，或使用锁保护

#### 模式 4：DMA 缓冲区一致性

```c
/* 错误：DMA 缓冲区在栈上 */
int my_driver_transfer(struct my_dev *dev)
{
    u32 buf[16];                              /* 栈上，DMA 不安全 */
    dma_map_single(dev->dev, buf, 64, DMA_TO_DEVICE);
    /* 问题：栈可能不在 DMA 可访问区域、缓存不一致 */
}

/* 修复：使用 dma_alloc_coherent 或 dma_map_single + 正确的同步 */
u32 *buf = dma_alloc_coherent(dev->dev, 64, &dma_addr, GFP_KERNEL);
```
