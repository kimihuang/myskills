# 文件系统、看门狗与实时性参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

## 七、文件系统稳定性

### 7.1 Flash 存储问题

#### eMMC 问题

| 问题 | 日志特征 | 原因 | 解决 |
|------|----------|------|------|
| 写入超时 | `mmc0: error -110 transferring data` | eMMC 内部 GC/SLC 缓存耗尽 | 保留更多 OP 空间、降低写入频率 |
| 读写错误 | `mmc0: uncorrectable error` | 坏块增多 | 更换 eMMC、启用 eMMC 内部 ECC |
| 总线错误 | `mmc0: Command timeout` | 时序/信号完整性 | 调整驱动强度、降低时钟频率 |
| 掉电损坏 | `EXT4-fs error: journal commit I/O error` | 掉电时正在写入 | 使用 F2FS / 启用日志 / 只读 rootfs |

#### NAND 问题

| 问题 | 日志特征 | 解决 |
|------|----------|------|
| 位翻转 | `UBI: bit-flip detected` | 增大 ECC 强度 |
| 坏块 | `nand: factory bad block` | UBI 自动处理，监控可用空间 |
| UBI 卷损坏 | `UBI error: corrupted volume` | `ubiattach -m <mtd>` 重建 |
| JFFS2 空间不足 | `jffs2: No space left on device` | GC 延迟，需保留 20%+ 空间 |

### 7.2 只读 rootfs + overlayfs 方案

**Buildroot 配置**：
```
BR2_TARGET_ROOTFS_SQUASHFS=y
BR2_PACKAGE_OVERRIDE=y
```

**启动参数**：
```bash
bootargs=root=/dev/mmcblk0p2 rootfstype=squashfs ro \
         overlay_rootdev=/dev/mmcblk0p3 overlay_rootfstype=ext4
```

**好处**：
- rootfs 只读，掉电安全
- overlay 层可随时清除恢复出厂
- 固件升级只需替换 squashfs 分区

---

## 八、看门狗与重启

### 8.1 硬件看门狗

```dts
/* 设备树配置 */
watchdog: watchdog@ff100000 {
    compatible = "arm,sp805", "arm,primecell";
    reg = <0x0 0xff100000 0x0 0x1000>;
    clocks = <&clk_apb>, <&clk_ref>;
    clock-names = "apb_pclk", "wdog_clk";
    timeout-sec = <10>;    /* 超时时间 */
};
```

```bash
# 查看看门狗状态
cat /dev/watchdog
# 喂狗（应用层）
echo 1 > /dev/watchdog
```

**常见问题**：
- 喂狗线程优先级太低，CPU 忙时无法及时喂狗
- 喂狗周期和看门狗超时比例不合理（应 < 50%）
- 系统挂起但喂狗仍由硬件定时器触发（应使用需要软件主动喂的看门狗）

### 8.2 内核 panic 重启配置

```bash
# panic 后自动重启（秒数）
echo 5 > /proc/sys/kernel/panic

# 永久配置
# /etc/sysctl.conf
kernel.panic = 5

# 启动参数
panic=5

# Buildroot 中通过 post-build 脚本写入
echo "kernel.panic = 5" >> ${TARGET_DIR}/etc/sysctl.conf
```

---

## 九、实时性能

### 9.1 PREEMPT_RT 补丁

**Buildroot 中启用**：
```
BR2_LINUX_KERNEL_CUSTOM_REPO_URL="https://git.kernel.org/pub/scm/linux/kernel/git/rt/linux-rt-devel.git"
BR2_LINUX_KERNEL_CUSTOM_REPO_VERSION="v5.10-rt"
```

或应用 RT patch：
```bash
cd output/build/linux-custom/
patch -p1 < ../../../dl/patch-5.10.xx-rtYY.patch
```

**内核配置**：
```kconfig
CONFIG_PREEMPT_RT=y
CONFIG_HIGH_RES_TIMERS=y
CONFIG_NO_HZ_FULL=y
CONFIG_CPU_ISOLATION=y
```

### 9.2 实时性指标

| 指标 | 含义 | 测量方法 | 典型要求 |
|------|------|----------|----------|
| 中断延迟 | IRQ 到 ISR 入口 | GPIO + 示波器 | < 50μs |
| 调度延迟 | 唤醒到运行 | `cyclictest` | < 100μs |
| 抢占延迟 | 高优先级就绪到运行 | `latency_top` | < 100μs |
| 最坏情况延迟 | 所有场景最大值 | `cyclictest -m -Sp90` | 因应用而异 |

### 9.3 cyclictest

```bash
# Buildroot 中启用
BR2_PACKAGE_CYCLICTEST=y

# 基本测试
cyclictest -m -Sp90 -n -l 1000000

# 参数说明
# -m      : 锁定内存（避免 page fault）
# -S      : SMP 测试
# -p90    : 优先级 90
# -n      : 使用 clock_nanosleep
# -l N    : 循环次数
# -h N    : 直方图模式，N 个桶
# -i N    : 间隔（默认 1000μs）

# 结果解读
# Max     : 最大延迟（关键指标）
# Act     : 实际延迟
# Avg     : 平均延迟
```
