# 启动链故障参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

## 二、启动链稳定性分析

### 2.1 启动流程与故障点

```
ROM Code → U-Boot SPL → U-Boot Proper → Linux Kernel → init → 用户态
   │            │              │               │           │         │
   │            │              │               │           │         ├─ 服务启动失败
   │            │              │               │           ├─ rootfs 挂载失败
   │            │              │               ├─ 设备树/驱动异常
   │            │              ├─ 内核加载失败
   │            ├─ DDR 初始化失败
   ├─ 启动介质不可访问
```

### 2.2 U-Boot 阶段问题

#### DDR 初始化失败

- **症状**：SPL 阶段死机、随机崩溃、数据损坏
- **日志特征**：
  - `DDR: training failed`
  - `DRAM: xxx MiB`（容量不正确）
  - 无输出（串口无任何打印）
- **排查**：
  1. 检查 `dts` 中 `memory` 节点的 `reg` 值是否与实际 DDR 配置匹配
  2. 检查 `U-Boot` 的 `dram_init`/`dram_init_banksize` 实现
  3. 使用 `memtest` 验证 DDR 可靠性：`mtest <start> <end> <pattern>`
  4. 检查 DDR 频率、时序参数是否在芯片规格范围内
  5. 检查电源纹波（DDR 电源域 VDDQ/VREF）

#### 内核加载失败

- **症状**：`Starting kernel ...` 后无输出或立即重启
- **原因**：
  - 内核镜像损坏或格式错误（Image/zImage/uImage 不匹配）
  - 设备树（FDT）加载地址与内核冲突
  - `bootargs` 参数错误（`root=`、`console=` 等）
  - 内核与 U-Boot 的 ARM 架构配置不匹配（MMU/缓存状态）
- **排查**：
  ```bash
  # U-Boot 中检查内核镜像
  iminfo ${kernel_addr}
  # 检查设备树
  fdt addr ${fdt_addr}
  fdt print /
  # 检查启动参数
  printenv bootargs
  # 启用早期打印
  setenv bootargs 'console=ttyS0,115200 earlyprintk debug loglevel=10'
  ```

### 2.3 内核启动阶段问题

#### 早期启动失败（early boot）

- **`earlycon`/`earlyprintk`**：在正式 console 注册前的内核日志
  ```bash
  # U-Boot bootargs 添加
  earlycon=uart8250,mmio32,0xFF010000,115200
  # 或
  earlyprintk
  ```
- **常见失败点**：

| 阶段 | 函数 | 典型原因 |
|------|------|----------|
| MMU 启用 | `__mmap_switched` | 页表配置错误 |
| 设备树解析 | `unflatten_device_tree` | FDT 格式错误/不兼容 |
| 内存初始化 | `mem_init` | memblock 配置错误、内存节点错误 |
| 中断控制器 | `irqchip_init` | GIC 驱动不匹配、设备树中断节点错误 |
| 时钟初始化 | `of_clk_init` | 时钟驱动缺失或配置错误 |
| 定时器 | `timer_probe` | 系统定时器未注册 |
| SMP 启动 | `secondary_start_kernel` | PSCI/Spin-table 配置错误 |

#### 驱动 probe 失败

- **日志特征**：
  - `<driver> <device>: probe failed: -<errno>`
  - `<driver>: probe of <device> failed with error <errno>`
- **常见错误码**：

| errno | 含义 | 典型原因 |
|-------|------|----------|
| -ENOMEM | 内存不足 | kmalloc 失败、DMA coherent 区域不足 |
| -EPROBE_DEFER | 延迟探测 | 依赖的时钟/电源/GPIO/regulator 未就绪 |
| -EINVAL | 参数无效 | 设备树属性缺失或值不合法 |
| -ENODEV | 无设备 | 硬件不存在、ID 匹配失败 |
| -ETIMEDOUT | 超时 | 硬件不响应、时钟未使能 |
| -EIO | I/O 错误 | 寄存器读取异常、总线错误 |
| -EBUSY | 资源忙 | 资源已被其他驱动占用（IRQ、内存区域） |
| -ENOSYS | 未实现 | 调用了未实现的回调 |

- **EPROBE_DEFER 分析**：
  - 持续打印 `probe deferred` 日志 → 某个依赖永远无法满足
  - 检查 `devm_clk_get`/`devm_regulator_get`/`devm_gpiod_get` 的返回值
  - 检查设备树中 `clocks`/`power-domains`/`resets` 属性引用的提供者是否已注册

### 2.4 rootfs 挂载失败

- **日志特征**：
  - `VFS: Cannot open root device "<dev>" or unknown-block`
  - `List of all partitions:` 后无匹配分区
  - `No filesystem could mount root`
  - `Kernel panic - not syncing: VFS: Unable to mount root fs`

- **排查**：

| 原因 | 检查方法 | 解决 |
|------|----------|------|
| root 设备路径错误 | 检查 `bootargs` 中 `root=` | 使用正确的设备路径或 UUID/PARTUUID |
| 文件系统模块未编译 | `grep <fs> /proc/filesystems` | 编译内核时包含对应 FS（`CONFIG_EXT4_FS`、`CONFIG_SQUASHFS`） |
| 存储设备未就绪 | 检查 `rootdelay=` 参数 | 添加 `rootdelay=5` 等待设备就绪 |
| 分区表错误 | `cat /proc/partitions` | 检查分区布局与 `bootargs` 中 `root=` 是否一致 |
| NAND/eMMC 坏块 | `nanddump`/`mmc extcsd read` | 更换存储或标注坏块 |
| 加密分区密钥错误 | 检查 dm-crypt/LUKS 配置 | 确认密钥管理方案 |

- **Buildroot 文件系统类型与稳定性**：

| 文件系统类型 | 只读 | 写入支持 | 掉电安全 | 典型用途 |
|-------------|------|---------|---------|---------|
| squashfs | 是 | 否 | 是 | rootfs 只读分区 |
| ext4 | 否 | 是 | 日志模式可选 | 读写数据分区 |
| f2fs | 否 | 是 | 是 | flash 友好 |
| ubifs | 否 | 是 | 是 | raw NAND |
| jffs2 | 否 | 是 | 是 | raw NOR |
| tmpfs | 是(RAM) | 是 | 不持久 | /tmp、/run |

**嵌入式最佳实践**：rootfs 使用 squashfs 只读 + overlayfs 写入层，避免掉电损坏
