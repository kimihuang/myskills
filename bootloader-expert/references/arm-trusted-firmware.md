# arm-trusted-firmware

> 来源：原始 `SKILL.md`。范围：ATF/TF-A 源码结构、BL1、BL2、BL31 详细分析（安全启动链见 secure-boot.md）。

## 二、ATF (TF-A) 深度分析

### 2.1 ATF 源码结构

```
arm-trusted-firmware/
├── bl1/                    # BL1 阶段
│   ├── bl1_main.c          # BL1 主逻辑
│   ├── bl1_private.h       # BL1 内部头文件
│   └── aarch64/bl1_entrypoint.S  # BL1 入口
├── bl2/                    # BL2 阶段
│   ├── bl2_main.c          # BL2 主逻辑
│   ├── bl2_private.h
│   └── aarch64/bl2_entrypoint.S
├── bl31/                   # BL31 (EL3 Runtime) 阶段
│   ├── bl31_main.c         # BL31 主逻辑
│   ├── bl31.ld.S           # 链接脚本
│   ├── bl31_context_mgmt.c # 上下文管理
│   └── aarch64/runtime_exceptions.S  # EL3 异常处理
├── bl32/                   # BL32 (Secure Payload) 接口
│   ├── tsp/                # 测试 Secure Payload (TSP)
│   └── ...
├── common/                 # 通用代码
│   ├── bl_common.c         # BL 阶段通用函数
│   ├── fdt_fixup.c         # 设备树修复
│   └── tf_log.c            # 日志系统
├── drivers/                # 驱动
│   ├── arm/gic/            # GIC 驱动
│   ├── console/            # 串口驱动
│   ├── io/                 # IO 框架
│   ├── mmc/                # eMMC/SD 驱动
│   └── nand/               # NAND 驱动
├── include/                # 公共头文件
│   ├── common/bl_common.h
│   ├── lib/                # 库头文件
│   └── plat/               # 平台头文件
├── lib/                    # 库
│   ├── cpus/               # CPU 相关库
│   ├── el3_runtime/        # EL3 运行时库
│   ├── psci/               # PSCI 实现
│   ├── xlat_tables_v2/     # 页表库 (v2)
│   └── fconf/              # 固件配置框架
├── plat/                   # 平台特定代码
│   ├── arm/                # ARM 参考平台
│   │   ├── board/          # 板级配置
│   │   └── common/         # ARM 平台通用代码
│   └── <vendor>/<soc>/     # 厂商平台代码
├── services/               # 运行时服务
│   ├── spd/                # Secure Payload Dispatcher
│   │   ├── opteed/         # OP-TEE 分发器
│   │   └── tspd/           # TSP 分发器
│   └── std_svc/            # 标准服务 (PSCI/SDEI)
├── tools/                  # 工具
│   ├── fiptool/            # FIP 打包工具
│   └── cert_create/        # 证书创建工具 (安全启动)
├── docs/                   # 文档
└── Makefile                # 顶层构建文件
```

### 2.2 BL1 详细分析

**BL1 是信任根 (Root of Trust)**，存储在 ROM 或受保护的 Flash 中。

```
BL1 启动流程 (arch/aarch64):

1. 入口: bl1_entrypoint.S (_start)
   ├── CPU 复位: 异常向量表设置
   ├── 栈设置: 设置 BL1 专用栈
   ├── CPU 初始化: 缓存使能、MMU 禁用（BL1 通常运行在物理地址）
   └── 跳转到 bl1_main()

2. bl1_main() (bl1/bl1_main.c)
   ├── bl1_arch_setup()
   │   ├── 配置 MMU (identity mapping)
   │   └── 使能缓存
   ├── bl1_platform_setup()
   │   ├── 初始化控制台 (UART)
   │   ├── 初始化存储介质 (eMMC/SD/SPI Flash)
   │   └── 初始化 IO 框架
   ├── bl1_load_bl2()
   │   ├── 从存储介质加载 BL2 镜像
   │   ├── 验证 BL2 签名（安全启动）
   │   └── 加载到 BL2_BASE 地址
   └── bl1_run_bl2()
       └── 跳转到 BL2 入口

关键设计:
- BL1 代码量极小 (通常 < 32KB)
- 运行在 ROM 中，使用最小内存
- 仅做必要的硬件初始化
- 安全启动的信任根: BL1 持有公钥哈希
```

**BL1 内存布局**：

```
BL1 ROM 内存布局 (示例):
+------------------+
| BL1 向量表       | 0x0000_0000 (或 SoC 特定基址)
| BL1 代码         |
| BL1 只读数据     |
| BL1 栈           |
| BL2 加载地址     | BL2_BASE (如 0x0400_0000)
+------------------+
```

### 2.3 BL2 详细分析

**BL2 是可信启动固件**，负责加载和验证所有后续固件。

```
BL2 启动流程:

1. 入口: bl2_entrypoint.S
   └── 跳转到 bl2_main()

2. bl2_main() (bl2/bl2_main.c)
   ├── bl2_arch_setup()
   │   ├── 配置 MMU (启用 DDR 映射)
   │   └── 使能数据和指令缓存
   ├── bl2_plat_preload_setup()
   │   ├── 初始化 DDR 控制器
   │   └── 初始化存储控制器
   ├── bl2_plat_handle_pre_image_load()
   │   └── 加载镜像列表 (image_desc)
   │       ├── BL31_IMAGE_ID    (EL3 Runtime)
   │       ├── BL32_IMAGE_ID    (OP-TEE)
   │       ├── BL33_IMAGE_ID    (U-Boot)
   │       └── HW_CONFIG_ID     (硬件配置)
   ├── bl2_load_images()
   │   ├── 遍历 image_desc 列表
   │   ├── 从 FIP 或独立分区加载每个镜像
   │   ├── 验证每个镜像的签名/哈希
   │   └── 记录镜像在内存中的位置
   └── bl2_run_next_image(BL31_IMAGE_ID)
       └── 跳转到 BL31 入口，传递镜像列表信息

关键设计:
- BL2 是安全启动链的核心验证点
- FIP (Firmware Image Package): 将所有固件打包成一个文件
- 镜像描述符 (image_desc): 描述每个镜像的位置、大小、入口
- BL2 可以将控制权传递给 BL31 (EL3) 或 BL33 (EL2/EL1)
```

**FIP (Firmware Image Package) 格式**：

```
FIP 结构:
+------------------+
| FIP Header       |  魔法数、版本、条目数
+------------------+
| ToC Entry 1      |  UUID + 偏移 + 大小 + 标志
| ToC Entry 2      |  (如 BL31, BL32, BL33 等)
| ToC Entry N      |
+------------------+
| Image Data 1     |  BL31 镜像二进制
+------------------+
| Image Data 2     |  BL32 镜像二进制
+------------------+
| Image Data N     |  BL33 镜像二进制
+------------------+

UUID 映射:
  BL31:  47ec4084-...  BL32:  05d0e189-...
  BL33:  d6d0eea7-...  SOC_FW: 4b3c9d1e-...
  TOS_FW: 8a7b3c9d-...  NT_FW: 2f3a5b8c-...
```

### 2.4 BL31 (EL3 Runtime) 详细分析

**BL31 是常驻 EL3 的运行时固件**，提供 PSCI 服务。

```
BL31 启动流程:

1. 入口: bl31_entrypoint.S
   ├── 设置 EL3 异常向量表
   ├── 配置 EL3 页表
   └── 跳转到 bl31_main()

2. bl31_main() (bl31/bl31_main.c)
   ├── bl31_early_platform_setup2()
   │   ├── 解析 BL2 传递的镜像信息
   │   ├── 初始化控制台
   │   └── 初始化平台特定硬件
   ├── bl31_plat_arch_setup()
   │   ├── 配置 EL3 MMU 页表
   │   ├── 启用 MMU 和缓存
   │   └── 配置 xlat 表 (映射 BL31 代码和数据)
   ├── bl31_platform_setup()
   │   ├── 初始化 GIC (Generic Interrupt Controller)
   │   ├── 初始化 Generic Timer
   │   └── 初始化 PSCI 硬件
   ├── bl31_lib_init()
   │   ├── 初始化 EL3 中断管理
   │   └── 初始化 PSCI 库
   ├── 初始化运行时服务
   │   ├── 标准服务: PSCI、SDEI
   │   └── 安全分发器: OP-TEE SPD (Secure Payload Dispatcher)
   ├── bl31_prepare_next_image_entry()
   │   ├── 准备 BL33 的入口上下文
   │   └── 设置 EL2/EL1 的 SPSR、入口地址
   ├── 启动 BL32 (OP-TEE)
   │   └── 跳转到 BL32 入口 (S-EL1)
   └── 启动 BL33 (U-Boot)
       └── ERET 到 BL33 入口 (EL2 或 EL1)

BL31 运行时服务:
  ├── PSCI (Power State Coordination Interface)
  │   ├── CPU_ON: 启动 secondary CPU
  │   ├── CPU_OFF: 关闭 CPU
  │   ├── CPU_SUSPEND: CPU 挂起
  │   ├── SYSTEM_RESET: 系统复位
  │   ├── SYSTEM_OFF: 系统关机
  │   └── 通过 SMC 调用访问 (Linux 内核 PSCI 客户端)
  ├── SDEI (Software Delegated Exception Interface)
  └── 安全监控调用 (SMC) 分发

BL31 内存布局:
+------------------+
| BL31 代码        | BL31_BASE
| BL31 只读数据    |
| BL31 读写数据    |
| BL31 栈          |
| BL31 页表        |
+------------------+
```

**PSCI 服务实现**：

```c
/* lib/psci/psci_main.c */
int psci_cpu_on(u_register_t target_cpu,
                uintptr_t entrypoint,
                u_register_t context_id)
{
    /* 1. 验证目标 CPU 是否有效 */
    /* 2. 保存 entrypoint 和 context_id */
    /* 3. 调用平台特定实现 (plat_psci_ops.cpu_on) */
    /* 4. 返回 PSCI_SUCCESS 或错误码 */
}

/* 平台特定实现: plat/<vendor>/<soc>/plat_psci.c */
static int soc_pwr_domain_on(u_register_t mpidr)
{
    /* 1. 上电目标 CPU 的电源域 */
    /* 2. 释放目标 CPU 的复位 */
    /* 3. 目标 CPU 从 secondary_entry 开始执行 */
    return PSCI_E_SUCCESS;
}
```
