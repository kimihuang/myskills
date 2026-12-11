# uefi-edk2

> 来源：原始 `SKILL.md`。范围：UEFI 启动阶段、EDK2 源码结构、ACPI vs FDT（Secure Boot 见 secure-boot.md）。

## 四、UEFI/EDK2 深度分析

### 4.1 UEFI 启动阶段

```
UEFI 启动阶段 (PI - Platform Initialization):

SEC (Security)
├── 处理器初始化 (设置缓存为 No-Eviction Mode)
├── 切换到保护模式/长模式
├── 设置临时栈
└── 找到并跳转到 PEI

PEI (Pre-EFI Initialization)
├── 最小硬件初始化 (CPU、芯片组、内存)
├── PEIM (PEI Modules) 执行
├── 内存初始化 (DDR 训练和配置)
├── 初始化 Permanent Memory (HOB 列表传递)
└── 找到并跳转到 DXE

DXE (Driver Execution Environment)
├── DXE 核心初始化
├── DXE 驱动加载和执行
│   ├── 总线驱动 (PCI/USB/SATA)
│   ├── 设备驱动
│   └── 协议安装 (Protocol Install)
├── 系统管理模式 (SMM) 初始化
├── 控制台初始化 (ConIn/ConOut/StdErr)
├── ACPI 表构建
├── SMBIOS 表构建
└── 跳转到 BDS

BDS (Boot Device Selection)
├── 初始化控制台设备
├── 加载启动选项 (Boot#### 变量)
├── 尝试每个启动选项:
│   ├── 检查设备路径
│   ├── 加载引导程序 (如 GRUB/U-Boot)
│   └── 传递 Loaded Image Protocol
└── 启动 OS Loader

RT (Runtime)
├── UEFI Runtime Services 保持可用
│   ├── GetTime/SetTime
│   ├── GetVariable/SetVariable
│   └── ResetSystem
└── OS 调用 ExitBootServices()
    └── UEFI 固件释放大部分资源，OS 接管硬件

AL (After Life)
└── 仅在 ResetSystem() 或关机时执行
```

### 4.2 EDK2 源码结构

```
edk2/
├── MdePkg/               # 模块开发环境包 (基础库)
│   ├── Include/           # UEFI 标准头文件
│   └── Library/           # 基础库实现
├── MdeModulePkg/          # 模块开发环境模块包
│   ├── Core/              # DXE 核心
│   ├── Universal/         # 通用驱动
│   └── Bus/               # 总线驱动
├── ArmPkg/                # ARM 架构包
│   ├── Library/           # ARM 特定库
│   └── Drivers/           # ARM 驱动
├── ArmPlatformPkg/        # ARM 平台包
├── ArmVirtPkg/            # ARM 虚拟化包
├── EmbeddedPkg/           # 嵌入式平台包
├── SecurityPkg/           # 安全包 (Secure Boot)
├── OvmfPkg/               # QEMU/KVM 虚拟化包
├── UefiCpuPkg/            # CPU 特定包
├── BaseTools/             # 构建工具
│   ├── Source/C/          # C 语言工具
│   └── Source/Python/     # Python 工具
└── edk2-platforms/        # 平台代码 (独立仓库)
    └── Platform/          # 各平台实现
```

### 4.4 ACPI vs FDT

| 特性 | ACPI | FDT (Device Tree) |
|------|------|-------------------|
| 用途 | 服务器/桌面系统硬件描述 | 嵌入式/移动系统硬件描述 |
| 格式 | AML 字节码 (编译自 ASL) | DTB 二进制 (编译自 DTS) |
| 解析器 | OS 内建 ACPI 解释器 | OS 内建 FDT 解析器 |
| 动态性 | 运行时 AML 方法可动态修改 | 静态描述 (overlay 可部分动态) |
| 热插拔 | 原生支持 (_OST, _EJ0 方法) | 有限支持 |
| 电源管理 | 原生支持 (_PTS/_WAK) | 依赖 PSCI |
| ARM64 使用 | SBBR 合规服务器 | 嵌入式/移动/IoT |
| 表结构 | RSDT/XSDT → FADT/DSDT/MADT/... | 单棵树 (/) |

---
