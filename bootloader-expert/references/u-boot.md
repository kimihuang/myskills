# u-boot

> 来源：原始 `SKILL.md`。范围：U-Boot 源码结构、ARM64 启动流程、SPL、FIT 镜像与 FDT 支持。

## 三、U-Boot 深度分析

### 3.1 U-Boot 源码结构

```
u-boot/
├── arch/                  # 架构相关代码
│   ├── arm/               # ARM 架构
│   │   ├── cpu/           # CPU 特定代码
│   │   │   ├── armv8/     # ARMv8 (AArch64)
│   │   │   │   ├── start.S       # 入口汇编
│   │   │   │   ├── cache_v8.c    # 缓存管理
│   │   │   │   └── tlb.S         # TLB 管理
│   │   │   └── armv7/     # ARMv7
│   │   ├── dts/           # 设备树
│   │   ├── include/       # 架构头文件
│   │   ├── lib/           # 架构库函数
│   │   ├── mach-<soc>/    # SoC 特定代码
│   │   └── Kconfig
│   └── riscv/             # RISC-V 架构
│       ├── cpu/
│       ├── dts/
│       └── lib/
├── board/                 # 板级代码
│   └── <vendor>/<board>/
│       ├── board.c        # 板级初始化
│       ├── Kconfig
│       └── Makefile
├── cmd/                   # 命令实现
├── common/                # 通用代码
│   ├── board_f.c          # 前置初始化 (board_init_f)
│   ├── board_r.c          # 后置初始化 (board_init_r)
│   ├── main.c             # 主入口
│   └── spl.c              # SPL 框架
├── configs/               # defconfig 文件
├── doc/                   # 文档
├── drivers/               # 驱动
│   ├── clk/               # 时钟驱动
│   ├── gpio/              # GPIO 驱动
│   ├── i2c/               # I2C 驱动
│   ├── mmc/               # MMC/SD 驱动
│   ├── mtd/               # MTD/Flash 驱动
│   ├── net/               # 网络驱动
│   ├── pinctrl/           # 引脚控制
│   ├── serial/            # 串口驱动
│   ├── spi/               # SPI 驱动
│   └── usb/               # USB 驱动
├── dts/                   # 设备树源文件
├── fs/                    # 文件系统支持
├── include/               # 全局头文件
│   └── configs/           # 板级配置头文件
├── lib/                   # 通用库
│   ├── fdtdec.c           # 设备树解码
│   └── lmb.c              # 逻辑内存块管理
├── net/                   # 网络协议栈
├── tools/                 # 工具
│   └── mkimage            # 镜像创建工具
└── Kconfig                # 顶层配置
```

### 3.2 U-Boot 启动流程 (ARM64)

```
U-Boot 启动流程 (ARM64 架构):

1. 入口: arch/arm/cpu/armv8/start.S (_start)
   ├── 保存启动参数 (x0 = FDT 地址)
   ├── 设置异常向量表
   ├── 设置栈指针
   ├── 初始化 GIC (如果需要)
   ├── 启用 MMU 和缓存
   └── 跳转到 board_init_f()

2. board_init_f() (common/board_f.c)
   ├── init_sequence_f[] 函数数组
   │   ├── initf_malloc()        # 早期 malloc
   │   ├── initf_dm()            # 驱动模型早期初始化
   │   ├── arch_cpu_init()       # CPU 初始化
   │   ├── board_early_init_f()  # 板级早期初始化
   │   ├── timer_init()          # 定时器初始化
   │   ├── env_init()            # 环境变量初始化
   │   ├── init_baud_rate()      # 波特率设置
   │   ├── serial_init()         # 串口初始化
   │   ├── dram_init()           # DDR 大小探测
   │   ├── reserve_mmu()         # MMU 页表预留
   │   ├── reserve_fdt()         # FDT 预留
   │   ├── reserve_uboot()       # U-Boot 自身预留
   │   ├── reserve_malloc()      # malloc 区域预留
   │   ├── reserve_board()       # 板级预留
   │   ├── setup_dest_addr()     # 计算重定位地址
   │   ├── reserve_global_data() # 全局数据预留
   │   └── announce_dram_init()  # 打印 DDR 大小
   ├── 计算 gd (global_data) 地址
   └── relocate_code() → 重定位到 DDR 顶端
       └── 跳转到 board_init_r()

3. board_init_r() (common/board_r.c)
   ├── init_sequence_r[] 函数数组
   │   ├── initr_caches()        # 缓存使能
   │   ├── initr_reloc()         # 重定位调整
   │   ├── initr_malloc()        # 完整 malloc
   │   ├── initr_dm()            # 驱动模型完整初始化
   │   ├── initr_mmc()           # MMC/SD 初始化
   │   ├── initr_net()           # 网络初始化
   │   ├── initr_env()           # 环境变量加载
   │   ├── stdio_init()          # 标准 I/O 初始化
   │   ├── console_init_r()      # 控制台初始化
   │   ├── interrupt_init()      # 中断初始化
   │   ├── run_main_loop()       # 进入主循环
   │   │   ├── cli_init()        # CLI 初始化
   │   │   ├── autoboot_command() # 自动启动
   │   │   │   ├── 读取 bootcmd 环境变量
   │   │   │   ├── 倒计时等待按键
   │   │   │   └── 执行启动命令
   │   │   └── cli_loop()        # 交互式命令行
   │   └── ...
   └── 进入命令循环

4. 自动启动 (autoboot)
   ├── 检查 bootdelay (启动延迟秒数)
   ├── 如果无按键中断:
   │   ├── 执行 bootcmd (如: bootm / booti / bootz)
   │   ├── 加载内核镜像 (从 eMMC/SD/NAND/网络)
   │   ├── 加载设备树 (FDT)
   │   ├── 加载 initramfs (可选)
   │   ├── 设置内核启动参数 (bootargs)
   │   └── 跳转到内核入口
   └── 如果有按键:
       └── 进入 U-Boot 命令行
```

### 3.3 U-Boot SPL (Secondary Program Loader)

**SPL 是 U-Boot 的轻量级版本**，用于资源受限的启动阶段。

```
SPL 启动流程:

1. SPL 入口 (TPL 后或直接从 ROM)
   ├── 代码量极小 (< 32KB 或 < 128KB)
   ├── 运行在内部 SRAM 中
   └── 主要职责: 初始化 DDR 并加载 U-Boot Proper

2. SPL 初始化序列
   ├── board_init_f() (SPL 版本)
   │   ├── 基本 CPU 初始化
   │   ├── 时钟初始化
   │   ├── DDR 初始化 (最关键的步骤)
   │   ├── 串口初始化
   │   └── 设置栈
   └── spl_board_init() → 板级特定初始化

3. SPL 启动介质选择
   ├── spl_boot_device()
   │   ├── BOOT_DEVICE_MMC1/2   (eMMC/SD)
   │   ├── BOOT_DEVICE_NAND     (NAND Flash)
   │   ├── BOOT_DEVICE_SPI      (SPI Flash)
   │   ├── BOOT_DEVICE_UART     (UART/YMODEM)
   │   ├── BOOT_DEVICE_USB      (USB/DFU)
   │   └── BOOT_DEVICE_NET      (网络/TFTP)
   └── 加载 U-Boot Proper 到 DDR

4. 启动介质加载函数
   ├── spl_mmc_load_image()     # eMMC/SD
   │   ├── mmc_init()
   │   ├── mmc->block_read()    # 读取 U-Boot 镜像
   │   └── 验证镜像 (可选)
   ├── spl_spi_load_image()     # SPI Flash
   ├── spl_nand_load_image()    # NAND Flash
   └── spl_net_load_image()     # 网络 (Falcon mode)

5. 跳转到 U-Boot Proper
   └── jump_to_image_no_args()
       └── 设置入口地址 → 跳转

SPL 配置 (defconfig):
  CONFIG_SPL=y
  CONFIG_SPL_SERIAL=y
  CONFIG_SPL_MMC=y
  CONFIG_SPL_FS_FAT=y        # 支持 FAT 文件系统
  CONFIG_SPL_FS_EXT4=y       # 支持 EXT4 文件系统
  CONFIG_SPL_LOAD_FIT=y      # 支持 FIT 镜像
```

### 3.4 U-Boot FIT 镜像 (Flattened Image Tree)

**FIT 是 U-Boot 的通用镜像格式**，支持多镜像打包、签名验证。

```
FIT 镜像结构 (.its 源文件 → .itb 镜像):

/dts-v1/;
/ {
    description = "U-Boot FIT Image";
    #address-cells = <1>;

    images {
        kernel@1 {
            description = "Linux Kernel";
            data = /incbin/("Image.gz");
            type = "kernel";
            arch = "arm64";
            os = "linux";
            compression = "gzip";
            load = <0x80080000>;
            entry = <0x80080000>;
            hash@1 {
                algo = "sha256";
            };
        };
        fdt@1 {
            description = "Device Tree";
            data = /incbin/("board.dtb");
            type = "flat_dt";
            arch = "arm64";
            hash@1 {
                algo = "sha256";
            };
        };
        ramdisk@1 {
            description = "Initial RAM Disk";
            data = /incbin/("initramfs.cpio.gz");
            type = "ramdisk";
            arch = "arm64";
            os = "linux";
            compression = "gzip";
            hash@1 {
                algo = "sha256";
            };
        };
    };

    configurations {
        default = "conf@1";
        conf@1 {
            description = "Standard Boot";
            kernel = "kernel@1";
            fdt = "fdt@1";
            ramdisk = "ramdisk@1";
            signature@1 {
                algo = "sha256,rsa2048";
                key-name-hint = "dev";
                sign-images = "kernel", "fdt", "ramdisk";
            };
        };
    };
};

生成命令:
  mkimage -f image.its image.itb

加载和验证:
  bootm 0x80000000#conf@1
```

### 3.5 U-Boot 设备树 (FDT) 支持

```
U-Boot 中的设备树处理:

1. 设备树来源
   ├── 编译时嵌入 (CONFIG_OF_EMBED)
   ├── 从存储介质加载 (CONFIG_OF_SEPARATE)
   ├── 由启动链前级传递 (BL2 → U-Boot via x0 寄存器)
   └── 通过 fdtcontroladdr 环境变量指定

2. U-Boot 设备树修复 (fixup)
   ├── fdt_fixup_memory()       # 修正 /memory 节点
   │   └── 根据实际 DDR 大小更新 reg 属性
   ├── fdt_fixup_reserved_memory() # 标记保留内存
   ├── fdt_fixup_ethernet()     # 修正 MAC 地址
   ├── fdt_fixup_stdout()       # 设置 stdout-path
   └── 板级 fixup 函数

3. 传递给内核
   ├── U-Boot 将修复后的设备树地址通过 x0 传递给内核
   ├── 内核通过 r2/x0 接收设备树地址
   └── 内核 start_kernel() → setup_arch() → setup_machine_fdt()

4. U-Boot 中使用设备树
   ├── fdtdec 库: lib/fdtdec.c
   │   ├── fdtdec_get_int()     # 读取整数属性
   │   ├── fdtdec_get_addr()    # 读取地址属性
   │   └── fdtdec_get_bool()    # 读取布尔属性
   └── 驱动模型 (DM) 自动匹配 compatible
```

---
