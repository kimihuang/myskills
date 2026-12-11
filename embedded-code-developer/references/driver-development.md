# 驱动开发参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。

## 二、代码编写方法论

### 2.1 驱动编写前检查清单

编写任何驱动前，必须先确认以下信息（从数据手册/参考手册/原理图中获取）：

```
硬件确认清单:
├── □ 外设的寄存器基地址和映射大小
├── □ 时钟源和时钟频率（哪个 PLL/OSC 提供）
├── □ 复位域和复位默认状态
├── □ 中断号 (IRQ Number) 和中断优先级
├── □ DMA 通道和触发源（如使用 DMA）
├── □ 引脚复用配置（哪个 ALT Function / Pad）
├── □ 电源域（是否需要先使能电源）
├── □ 电压范围和 I/O 电平（1.8V / 3.3V）
├── □ 外设之间的依赖关系（如 SPI 依赖 GPIO 的 CS 引脚）
└── □ 硬件限制（最大时钟频率、FIFO 深度、DMA 对齐要求）

软件确认清单:
├── □ 已有的 BSP/HAL 提供了什么抽象？
├── □ 是否需要中断处理？ISR 的实时性要求？
├── □ 数据的流向和速率（轮询 / 中断 / DMA 的选择依据）
├── □ 是否需要多实例支持？
├── □ 用户态/内核态的 API 边界是什么？
├── □ 并发访问保护策略（spinlock / mutex / 原子操作）？
└── □ 错误恢复策略（超时、重试、复位、fallback）？
```

### 2.2 驱动代码结构模式

**模式一：裸机外设驱动（CMSIS 风格）**

```
文件结构:
├── my_driver.h          # 公共 API、配置结构体、状态枚举
├── my_driver.c          # 驱动实现
└── my_driver_hal.h      # HAL 抽象层（可选：支持多种 SoC）

代码骨架:
  1. 头文件保护 + 包含
  2. 寄存器地址宏定义 (基址 + 偏移)
  3. 配置结构体 + 状态结构体
  4. 初始化函数 (时钟/引脚/中断)
  5. 运行时操作函数 (send/recv/ioctl)
  6. 中断处理函数 (IRQHandler)
  7. 反初始化/低功耗处理
```

**模式二：Linux 平台驱动（platform_driver 风格）**

```
文件结构:
├── my_driver.c          # platform_driver 实现
├── my_driver.yaml       # device tree binding 文档
└── dts 节点 (board.dts) # 设备树中的节点

代码骨架:
  1. compatible 表 (of_device_id)
  2. probe 函数 (资源获取 + 初始化)
  3. remove 函数 (资源释放)
  4. file_operations (如创建字符设备)
  5. 电源管理回调 (suspend/resume/runtime_pm)
  6. module_platform_driver() 宏注册
```

**模式三：RTOS 设备驱动（Zephyr 风格）**

```
文件结构:
├── my_driver.c          # 驱动实现 + DEVICE_DT_DEFINE
├── my_driver.h          # 驱动 API 声明
├── CMakeLists.txt       # 编译规则
└── Kconfig              # 配置选项

代码骨架:
  1. DT_DRV_COMPAT 宏 (devicetree 匹配)
  2. 设备数据结构 (dev_data / dev_config)
  3. 驱动 API 结构体 (ops 函数指针)
  4. 初始化函数 (init_fn)
  5. DEVICE_DT_DEFINE 宏调用 (注册到设备模型)
```

### 2.3 代码健壮性设计模式

```
1. 两层错误处理:
   第一层: API 返回 int (0=成功, 负值=错误码)
   第二层: 关键操作添加 ASSERT/panic（不可恢复错误）

2. 超时保护:
   ├── 所有 while 循环等待硬件的必须有超时计数
   ├── 超时后记录日志 + 返回 -ETIMEDOUT
   └── 必要时尝试硬件复位恢复

3. 参数校验:
   ├── 公开 API 入口处校验指针非空、范围合法
   ├── 内部函数可不校验（调用者保证）
   └── 使用 assert() 检查开发阶段的协议违反

4. 并发保护:
   ├── 单核: 关中断保护临界区（时间 < 10us）
   ├── 单核: spinlock 保护（时间 < 100us）
   ├── 单核: mutex 保护（可阻塞）
   └── 多核: 必须用 spinlock 或原子操作

5. 资源管理:
   ├── 使用 devm_* (Linux) 或 RAII 模式 (C++)
   ├── C 中: goto cleanup 模式释放资源
   └── 每处分配资源的地方必须有对应的释放代码
```
## 三、裸机代码编写指南

### 3.1 启动代码模板 (ARM Cortex-M)

```c
/**
 * @file startup.c
 * @brief ARM Cortex-M 启动代码
 *
 * 功能:
 * 1. 定义异常向量表 (Vector Table)
 * 2. 实现 Reset_Handler (复制 data, 清零 bss, 跳转到 main)
 * 3. 实现默认中断处理函数 (Default_Handler)
 * 4. 实现 HardFault_Handler 和 MemManage_Handler 用于调试
 */

#include <stdint.h>

/* ========== 链接脚本导出的符号 ========== */
extern uint32_t _sidata;   /* Flash 中 .data section 的起始地址 (LMA) */
extern uint32_t _sdata;    /* SRAM 中 .data section 的起始地址 (VMA) */
extern uint32_t _edata;    /* SRAM 中 .data section 的结束地址 */
extern uint32_t _sbss;     /* .bss section 的起始地址 */
extern uint32_t _ebss;     /* .bss section 的结束地址 */
extern uint32_t _estack;   /* 栈顶地址 */

/* ========== 异常类型枚举 ========== */
typedef enum {
    Reset_IRQn            = -15,
    NonMaskableInt_IRQn   = -14,
    HardFault_IRQn        = -13,
    MemoryManagement_IRQn = -12,
    BusFault_IRQn         = -11,
    UsageFault_IRQn       = -10,
    SVCall_IRQn           = -5,
    DebugMonitor_IRQn     = -4,
    PendSV_IRQn           = -2,
    SysTick_IRQn          = -1,
} SystemException_Type;

/* ========== 前向声明 ========== */
void Reset_Handler(void);
void NMI_Handler(void)              __attribute__((weak));
void HardFault_Handler(void)        __attribute__((weak));
void MemManage_Handler(void)        __attribute__((weak));
void BusFault_Handler(void)         __attribute__((weak));
void UsageFault_Handler(void)       __attribute__((weak));
void SVC_Handler(void)              __attribute__((weak));
void DebugMon_Handler(void)         __attribute__((weak));
void PendSV_Handler(void)           __attribute__((weak));
void SysTick_Handler(void)          __attribute__((weak));
void Default_Handler(void); /* 所有未定义的 IRQ 共用此默认处理 */

/* ========== 异常向量表 (位置: 0x0000_0000 或 VTOR 重定位地址) ========== */
__attribute__((section(".isr_vector"), used))
void (* const g_pfnVectors[])(void) = {
    (void (*)(void))(&_estack),     /* [ 0] 初始 SP 值 */
    Reset_Handler,                  /* [ 1] Reset */
    NMI_Handler,                    /* [ 2] NMI */
    HardFault_Handler,              /* [ 3] HardFault */
    MemManage_Handler,              /* [ 4] MPU Fault */
    BusFault_Handler,               /* [ 5] Bus Fault */
    UsageFault_Handler,             /* [ 6] Usage Fault */
    0,                              /* [ 7] Reserved */
    0,                              /* [ 8] Reserved */
    0,                              /* [ 9] Reserved */
    0,                              /* [10] Reserved */
    SVC_Handler,                    /* [11] SVCall */
    DebugMon_Handler,               /* [12] Debug Monitor */
    0,                              /* [13] Reserved */
    PendSV_Handler,                 /* [14] PendSV */
    SysTick_Handler,                /* [15] SysTick */

    /* --- 外设中断向量 (根据实际 SoC 扩展) --- */
    /* 示例: UART0_IRQHandler, SPI0_IRQHandler, ... 由用户填充 */
};

/**
 * @brief 复位处理程序 — 上电后执行的第一段 C 代码
 *
 * 1. 将 .data 段从 Flash 复制到 SRAM（初始化已初始化的全局变量）
 * 2. 将 .bss 段清零（未初始化的全局变量 = 0）
 * 3. 调用 SystemInit() 进行时钟/PLL 配置
 * 4. 调用 main() 进入应用程序
 */
void Reset_Handler(void)
{
    uint32_t *pSrc, *pDest;

    /* 复制 .data 段: Flash(LMA) → SRAM(VMA) */
    pSrc  = &_sidata;
    pDest = &_sdata;
    while (pDest < &_edata) {
        *pDest++ = *pSrc++;
    }

    /* 清零 .bss 段 */
    pDest = &_sbss;
    while (pDest < &_ebss) {
        *pDest++ = 0;
    }

    /* 系统时钟初始化 (用户实现) */
    SystemInit();

    /* 进入应用程序 */
    main();

    /* 不应到达此处 */
    while (1);
}

/**
 * @brief 默认中断处理程序
 *
 * 所有未显式定义的 IRQ 共享此处理。在开发阶段可置断点于此
 * 来发现意外的中断触发。
 */
void Default_Handler(void)
{
    while (1) {
        /* 断点位置: 在此处设置调试断点 */
        __asm volatile("nop");
    }
}

/**
 * @brief HardFault 处理程序 — 调试版本：保存故障信息到保留区域
 *
 * 在 HardFault 中读取寄存器和栈帧信息，帮助定位崩溃根因。
 */
__attribute__((used))
void HardFault_Handler(void)
{
    /* 将故障信息保存到 .noinit 段（复位后保留） */
    __asm volatile(
        "tst lr, #4\n"           /* 检查 EXC_RETURN 的 bit2: MSP/PSP */
        "ite eq\n"
        "mrseq r0, msp\n"        /* 如果使用 MSP */
        "mrsne r0, psp\n"        /* 如果使用 PSP */
        "b HardFault_Handler_C\n"/* 跳转到 C 代码处理 */
    );
}

/* ========== 弱定义: 应用可在自己的文件中覆盖 ========== */
__attribute__((weak)) void NMI_Handler(void)           { while(1); }
__attribute__((weak)) void MemManage_Handler(void)     { while(1); }
__attribute__((weak)) void BusFault_Handler(void)      { while(1); }
__attribute__((weak)) void UsageFault_Handler(void)    { while(1); }
__attribute__((weak)) void SVC_Handler(void)           { }
__attribute__((weak)) void DebugMon_Handler(void)      { }
__attribute__((weak)) void PendSV_Handler(void)        { }
__attribute__((weak)) void SysTick_Handler(void)       { }
```
## 四、Linux 内核驱动编写指南

### 4.1 platform_driver 完整模板

```c
/**
 * @file my_device_driver.c
 * @brief Linux platform driver 完整示例
 *
 * 这是一个标准的 Linux 平台设备驱动模板，演示了:
 * 1. device tree compatible 匹配
 * 2. 时钟、中断、寄存器资源的获取
 * 3. sysfs 属性文件创建
 * 4. 字符设备注册 (用户态 read/write/ioctl)
 * 5. 电源管理 (suspend/resume)
 * 6. devm_* 资源管理 (自动释放)
 */

#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/of.h>
#include <linux/of_device.h>
#include <linux/clk.h>
#include <linux/interrupt.h>
#include <linux/ioport.h>
#include <linux/io.h>
#include <linux/cdev.h>
#include <linux/device.h>
#include <linux/slab.h>
#include <linux/delay.h>
#include <linux/pm_runtime.h>

#define DRIVER_NAME "my_device"

/* ========== 设备私有数据结构 ========== */
struct my_device {
    struct device *dev;
    void __iomem   *regs;        /* 寄存器映射 */
    struct clk     *clk;         /* 时钟 */
    int             irq;         /* 中断号 */
    struct cdev     cdev;        /* 字符设备 */
    dev_t           dev_id;      /* 设备编号 */
    spinlock_t      lock;        /* 自旋锁 */
    bool            suspended;   /* 挂起状态 */
};

/* ========== 寄存器偏移 (根据硬件定义) ========== */
#define REG_CONTROL     0x00
#define REG_STATUS      0x04
#define REG_DATA        0x08
#define REG_INT_ENABLE  0x0C

/* ========== 硬件访问辅助宏 ========== */
#define my_readl(dev, reg)       readl((dev)->regs + (reg))
#define my_writel(dev, reg, val) writel((val), (dev)->regs + (reg))

/* ========== Device Tree 兼容表 ========== */
static const struct of_device_id my_device_of_match[] = {
    { .compatible = "vendor,my-device-v1" },
    { .compatible = "vendor,my-device-v2" },
    { /* sentinel */ }
};
MODULE_DEVICE_TABLE(of, my_device_of_match);

/* ========== 中断处理 ========== */
static irqreturn_t my_device_irq_handler(int irq, void *dev_id)
{
    struct my_device *dev = dev_id;
    uint32_t status;

    /* 读取中断状态寄存器，确认是否是本设备的中断 */
    status = my_readl(dev, REG_STATUS);
    if (!(status & 0x01)) {
        return IRQ_NONE;  /* 非本设备中断 */
    }

    /* 清除中断标志 (写 1 清除) */
    my_writel(dev, REG_STATUS, status & 0x01);

    /* 处理中断: 例如唤醒等待队列、调度 tasklet 等 */
    /* wake_up(&dev->wait_queue); */

    return IRQ_HANDLED;
}

/* ========== 字符设备操作 ========== */
static int my_device_open(struct inode *inode, struct file *filp)
{
    struct my_device *dev = container_of(inode->i_cdev, struct my_device, cdev);
    filp->private_data = dev;

    pm_runtime_get_sync(dev->dev);
    return 0;
}

static int my_device_release(struct inode *inode, struct file *filp)
{
    struct my_device *dev = filp->private_data;
    pm_runtime_put(dev->dev);
    return 0;
}

static ssize_t my_device_read(struct file *filp, char __user *buf,
                               size_t count, loff_t *ppos)
{
    struct my_device *dev = filp->private_data;
    uint32_t value;

    if (count < sizeof(value)) {
        return -EINVAL;
    }

    value = my_readl(dev, REG_DATA);
    if (copy_to_user(buf, &value, sizeof(value))) {
        return -EFAULT;
    }

    return sizeof(value);
}

static ssize_t my_device_write(struct file *filp, const char __user *buf,
                                size_t count, loff_t *ppos)
{
    struct my_device *dev = filp->private_data;
    uint32_t value;

    if (count < sizeof(value)) {
        return -EINVAL;
    }

    if (copy_from_user(&value, buf, sizeof(value))) {
        return -EFAULT;
    }

    my_writel(dev, REG_DATA, value);
    return sizeof(value);
}

static long my_device_ioctl(struct file *filp, unsigned int cmd,
                             unsigned long arg)
{
    struct my_device *dev = filp->private_data;

    switch (cmd) {
    case 0x01:  /* 获取状态 */
        return my_readl(dev, REG_STATUS);
    case 0x02:  /* 复位设备 */
        my_writel(dev, REG_CONTROL, 0x01);
        return 0;
    default:
        return -ENOTTY;
    }
}

static const struct file_operations my_device_fops = {
    .owner          = THIS_MODULE,
    .open           = my_device_open,
    .release        = my_device_release,
    .read           = my_device_read,
    .write          = my_device_write,
    .unlocked_ioctl = my_device_ioctl,
};

/* ========== sysfs 属性 ========== */
static ssize_t status_show(struct device *dev, struct device_attribute *attr,
                           char *buf)
{
    struct my_device *mydev = dev_get_drvdata(dev);
    uint32_t status = my_readl(mydev, REG_STATUS);
    return sysfs_emit(buf, "0x%08x\n", status);
}
static DEVICE_ATTR_RO(status);

static struct attribute *my_device_attrs[] = {
    &dev_attr_status.attr,
    NULL,
};
ATTRIBUTE_GROUPS(my_device);

/* ========== 时钟管理辅助函数 ========== */
static int my_device_clk_enable(struct my_device *dev)
{
    int ret;

    ret = clk_prepare_enable(dev->clk);
    if (ret) {
        dev_err(dev->dev, "failed to enable clock: %d\n", ret);
        return ret;
    }
    return 0;
}

static void my_device_clk_disable(struct my_device *dev)
{
    clk_disable_unprepare(dev->clk);
}

/* ========== 硬件初始化 ========== */
static int my_device_hw_init(struct my_device *dev)
{
    uint32_t ctrl;

    /* 软件复位 */
    my_writel(dev, REG_CONTROL, 0x01);
    usleep_range(1000, 2000);  /* 等待硬件复位完成 */

    /* 使能中断 */
    my_writel(dev, REG_INT_ENABLE, 0x01);

    /* 验证硬件是否正常工作 */
    ctrl = my_readl(dev, REG_CONTROL);
    if (ctrl & 0x80000000) {  /* 错误标志位 */
        dev_err(dev->dev, "hardware error detected: ctrl=0x%08x\n", ctrl);
        return -EIO;
    }

    return 0;
}

/* ========== probe 函数 ========== */
static int my_device_probe(struct platform_device *pdev)
{
    struct device *dev = &pdev->dev;
    struct my_device *mydev;
    struct resource *res;
    int ret;

    /* 1. 分配设备私有数据 */
    mydev = devm_kzalloc(dev, sizeof(*mydev), GFP_KERNEL);
    if (!mydev) {
        return -ENOMEM;
    }
    mydev->dev = dev;
    spin_lock_init(&mydev->lock);
    platform_set_drvdata(pdev, mydev);

    /* 2. 获取寄存器资源 */
    mydev->regs = devm_platform_ioremap_resource(pdev, 0);
    if (IS_ERR(mydev->regs)) {
        return PTR_ERR(mydev->regs);
    }

    /* 3. 获取时钟 */
    mydev->clk = devm_clk_get(dev, NULL);
    if (IS_ERR(mydev->clk)) {
        return dev_err_probe(dev, PTR_ERR(mydev->clk),
                             "failed to get clock\n");
    }

    /* 4. 获取中断 */
    mydev->irq = platform_get_irq(pdev, 0);
    if (mydev->irq < 0) {
        return mydev->irq;
    }

    /* 5. 启用时钟 */
    ret = my_device_clk_enable(mydev);
    if (ret) {
        return ret;
    }

    /* 6. 硬件初始化 */
    ret = my_device_hw_init(mydev);
    if (ret) {
        goto err_clk;
    }

    /* 7. 注册中断处理程序 */
    ret = devm_request_irq(dev, mydev->irq, my_device_irq_handler,
                           0, DRIVER_NAME, mydev);
    if (ret) {
        dev_err(dev, "failed to request IRQ %d: %d\n", mydev->irq, ret);
        goto err_clk;
    }

    /* 8. 创建字符设备 (用户态访问接口) */
    ret = alloc_chrdev_region(&mydev->dev_id, 0, 1, DRIVER_NAME);
    if (ret) {
        dev_err(dev, "failed to alloc chrdev: %d\n", ret);
        goto err_clk;
    }

    cdev_init(&mydev->cdev, &my_device_fops);
    mydev->cdev.owner = THIS_MODULE;
    ret = cdev_add(&mydev->cdev, mydev->dev_id, 1);
    if (ret) {
        dev_err(dev, "failed to add cdev: %d\n", ret);
        goto err_chrdev;
    }

    /* 9. 启用运行时电源管理 */
    pm_runtime_enable(dev);

    dev_info(dev, "probed successfully (regs=%pr, irq=%d)\n",
             mydev->regs, mydev->irq);
    return 0;

err_chrdev:
    unregister_chrdev_region(mydev->dev_id, 1);
err_clk:
    my_device_clk_disable(mydev);
    return ret;
}

/* ========== remove 函数 ========== */
static int my_device_remove(struct platform_device *pdev)
{
    struct my_device *mydev = platform_get_drvdata(pdev);

    pm_runtime_disable(&pdev->dev);
    cdev_del(&mydev->cdev);
    unregister_chrdev_region(mydev->dev_id, 1);
    my_device_clk_disable(mydev);

    dev_info(&pdev->dev, "removed\n");
    return 0;
}

/* ========== 电源管理 ========== */
static int __maybe_unused my_device_suspend(struct device *dev)
{
    struct my_device *mydev = dev_get_drvdata(dev);

    /* 保存关键寄存器状态 */
    my_device_clk_disable(mydev);
    mydev->suspended = true;

    dev_dbg(dev, "suspended\n");
    return 0;
}

static int __maybe_unused my_device_resume(struct device *dev)
{
    struct my_device *mydev = dev_get_drvdata(dev);
    int ret;

    ret = my_device_clk_enable(mydev);
    if (ret) {
        return ret;
    }

    ret = my_device_hw_init(mydev);
    if (ret) {
        my_device_clk_disable(mydev);
        return ret;
    }

    mydev->suspended = false;
    dev_dbg(dev, "resumed\n");
    return 0;
}

static int __maybe_unused my_device_runtime_suspend(struct device *dev)
{
    struct my_device *mydev = dev_get_drvdata(dev);
    my_device_clk_disable(mydev);
    return 0;
}

static int __maybe_unused my_device_runtime_resume(struct device *dev)
{
    struct my_device *mydev = dev_get_drvdata(dev);
    return my_device_clk_enable(mydev);
}

static const struct dev_pm_ops my_device_pm_ops = {
    SET_SYSTEM_SLEEP_PM_OPS(my_device_suspend, my_device_resume)
    SET_RUNTIME_PM_OPS(my_device_runtime_suspend,
                       my_device_runtime_resume, NULL)
};

/* ========== platform_driver 结构 ========== */
static struct platform_driver my_device_driver = {
    .probe  = my_device_probe,
    .remove = my_device_remove,
    .driver = {
        .name           = DRIVER_NAME,
        .of_match_table = my_device_of_match,
        .pm             = &my_device_pm_ops,
        .dev_groups     = my_device_groups,
    },
};
module_platform_driver(my_device_driver);

MODULE_DESCRIPTION("My Device Driver");
MODULE_AUTHOR("Author <author@example.com>");
MODULE_LICENSE("GPL");
```

### 4.2 设备树绑定文档 (YAML)

```yaml
# SPDX-License-Identifier: (GPL-2.0-only OR BSD-2-Clause)
%YAML 1.2
---
$id: http://devicetree.org/schemas/misc/vendor,my-device.yaml#
$schema: http://devicetree.org/meta-schemas/core.yaml#

title: Vendor My Device

maintainers:
  - Author <author@example.com>

description: |
  My Device is a simple peripheral that provides data transfer
  functionality via MMIO.

properties:
  compatible:
    enum:
      - vendor,my-device-v1
      - vendor,my-device-v2

  reg:
    maxItems: 1

  interrupts:
    maxItems: 1

  clocks:
    maxItems: 1

  clock-names:
    const: bus

  resets:
    maxItems: 1

  vendor,burst-size:
    $ref: /schemas/types.yaml#/definitions/uint32
    description: Maximum burst size in bytes (default: 64)
    default: 64
    minimum: 16
    maximum: 256

required:
  - compatible
  - reg
  - interrupts
  - clocks

additionalProperties: false

examples:
  - |
    my_device: device@40000000 {
        compatible = "vendor,my-device-v1";
        reg = <0x40000000 0x1000>;
        interrupts = <0 42 4>;
        clocks = <&clk_bus>;
        clock-names = "bus";
        vendor,burst-size = <128>;
    };
```
