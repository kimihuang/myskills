# boot-flows

> 来源：原始 `SKILL.md`。范围：启动链架构核心能力，以及 ARM64 / RISC-V / Cortex-M 三大平台启动全链路。

## 一、核心能力

### 1.1 Bootloader 全栈掌握

| Bootloader | 版本 | 核心功能 | 典型启动链角色 |
|-----------|------|---------|-------------|
| ATF (TF-A) | v2.8+ | 安全状态切换、PSCI 实现、安全启动、运行时服务 | BL1/BL2/BL31/BL32 |
| U-Boot | v2023+ | 设备初始化、内核加载、设备树传递、fastboot/DFU | SPL/TPL/U-Boot Proper (BL33) |
| UEFI/EDK2 | stable-* | ACPI 表、GPT 分区、UEFI 驱动模型、Secure Boot | BL33 / DXE 驱动 |
| OP-TEE | 3.20+ | Trusted OS、TA 框架、安全存储、安全时钟 | BL32 (Secure Payload) |
| GRUB | 2.06+ | 多系统引导、内核命令行、initramfs 加载 | 链式启动 / 直接启动 |

### 1.2 架构平台精通

| 架构 | 安全模型 | 启动特性 | 关键固件 |
|------|---------|---------|---------|
| ARM Cortex-A (ARMv7-A) | TrustZone (Secure/Non-Secure) | SMC、Monitor mode、GICv2 | TF-A BL1/BL2/BL32/BL33 |
| ARM64 (AArch64) | EL3 Secure / EL2 Hypervisor / EL1 Kernel / EL0 User | SMC、HVC、PSCI、GICv3 | TF-A BL1/BL2/BL31/BL32/BL33 |
| ARM Cortex-M (ARMv6/7/8-M) | 可选 TrustZone-M (Secure/Non-Secure) | 向量表、无 MMU、单 EL | MCUboot / 简单引导 |
| RISC-V (RV32/RV64) | M-mode/S-mode/U-mode | PMP 保护、SBI (Supervisor Binary Interface) | OpenSBI / U-Boot SPL |

### 1.3 启动链架构掌握

```
ARM64 标准启动链 (典型服务器/移动设备):

  BL1 (ROM / Boot ROM)
  ├── 来源: SoC 内部 ROM（不可修改）
  ├── 功能: 最小初始化、加载并验证 BL2
  └── 加载介质: eMMC Boot0 / SPI Flash / SD Card

  BL2 (Trusted Boot Firmware)
  ├── 来源: TF-A BL2 (可更新)
  ├── 功能: 初始化 DDR、加载 FIP (Firmware Image Package)
  ├── 加载: BL31 (EL3 Runtime)、BL32 (OP-TEE)、BL33 (U-Boot)
  ├── 验证: 所有后续固件的签名和哈希
  └── 安全启动: 根密钥在 BL2 中，建立信任链

  BL31 (EL3 Runtime Firmware)
  ├── 来源: TF-A BL31
  ├── 运行级别: EL3 (Secure Monitor)
  ├── 功能: PSCI 服务 (CPU_ON/CPU_OFF/SYSTEM_RESET)、电源管理
  ├── SMC 调用: Linux 内核通过 SMC 调用 PSCI
  └── 运行时: 常驻内存，响应用户态 PSCI 请求

  BL32 (Secure Payload / Trusted OS)
  ├── 来源: OP-TEE OS / 自定义 Trusted OS
  ├── 运行级别: S-EL1 (Secure EL1)
  ├── 功能: 安全存储、安全时钟、加密服务、TA 执行
  └── 通信: 通过 SMC 与 Normal World 通信

  BL33 (Non-Trusted Firmware)
  ├── 来源: U-Boot / UEFI / EDK2
  ├── 运行级别: EL2 (或 EL1)
  ├── 功能: 设备初始化、加载内核、加载设备树
  ├── 启动协议: Linux 内核引导 (FDT/ACPI)
  └── 退出: 通过 PSCI 调用传递控制权给内核

  Linux Kernel
  ├── 接收: FDT (设备树) / ACPI 表
  ├── 初始化: 各子系统
  └── 用户态: init / systemd
```

---

## 五、架构平台启动分析

### 5.1 ARM64 (AArch64) 启动全链路

```
ARM64 完整启动链:

  SoC Power On
    │
    ├── Boot ROM (BL0)
    │   ├── 不可修改，SoC 内部 ROM
    │   ├── 最小初始化 (时钟、电压)
    │   ├── 从启动介质加载 BL1
    │   │   └── 介质选择: Boot 引脚 / eFuse 配置
    │   ├── 验证 BL1 签名 (安全启动)
    │   └── 跳转到 BL1
    │
    ├── TF-A BL1
    │   ├── 加载 BL2 镜像
    │   └── 跳转到 BL2
    │
    ├── TF-A BL2
    │   ├── 初始化 DDR 控制器
    │   ├── 加载 FIP (BL31 + BL32 + BL33)
    │   ├── 验证所有镜像
    │   └── 跳转到 BL31
    │
    ├── TF-A BL31 (EL3 Runtime)
    │   ├── 初始化 EL3 异常处理
    │   ├── 初始化 GICv3
    │   ├── 启动 BL32 (OP-TEE @ S-EL1)
    │   └── ERET → BL33 (U-Boot @ EL2)
    │
    ├── U-Boot (BL33)
    │   ├── 设备初始化 (MMC/USB/NET/Display)
    │   ├── 加载内核镜像 (Image/Image.gz)
    │   ├── 加载设备树 (board.dtb)
    │   ├── 加载 initramfs (可选)
    │   ├── 设置内核启动参数
    │   │   └── bootargs: console=ttyAMA0 root=/dev/mmcblk0p2
    │   └── booti <kernel_addr> - <fdt_addr>
    │       └── 调用 PSCI CPU_ON 启动 Secondary CPU
    │
    ├── Linux Kernel
    │   ├── 入口: arch/arm64/kernel/head.S (_text)
    │   ├── __primary_switch → start_kernel()
    │   └── Secondary CPU: secondary_entry → secondary_start_kernel()
    │
    └── User Space (/sbin/init)
```

### 5.2 RISC-V 启动全链路

```
RISC-V 启动链 (以 M-mode 固件为例):

  Hardware Reset
    │
    ├── Boot ROM (ZSBL - Zero Stage Boot Loader)
    │   ├── 不可修改，片内 ROM
    │   ├── 设置 mstatus (M-mode)
    │   ├── 设置 mtvec (陷阱向量)
    │   ├── 从固定介质加载 FSBL
    │   └── 跳转到 FSBL (M-mode)
    │
    ├── FSBL (First Stage Boot Loader)
    │   ├── 来源: U-Boot SPL / 自定义 FSBL
    │   ├── 运行在 M-mode
    │   ├── 初始化 DDR、时钟、PLL
    │   ├── 配置 PMP (Physical Memory Protection)
    │   ├── 加载 OpenSBI + U-Boot Proper
    │   └── 跳转到 OpenSBI (M-mode)
    │
    ├── OpenSBI (Supervisor Binary Interface)
    │   ├── 运行在 M-mode
    │   ├── 提供 SBI 服务 (类似 ARM PSCI)
    │   │   ├── 定时器服务 (设置 mtimecmp)
    │   │   ├── IPI 服务 (核间中断)
    │   │   ├── RFENCE 服务 (TLB shootdown)
    │   │   └── HSM 服务 (Hart State Management)
    │   ├── 设置下一个特权级别 (S-mode)
    │   │   ├── 配置 mstatus.MPP = S-mode
    │   │   └── 配置 mepc = U-Boot 入口
    │   └── mret → U-Boot (S-mode)
    │
    ├── U-Boot (S-mode)
    │   ├── 设备初始化 (MMC/NET/Display)
    │   ├── 加载内核 (Image) 和设备树 (dtb)
    │   ├── 设置内核启动参数
    │   └── booti → 内核 (S-mode)
    │       └── 通过 SBI ecall 启动其他 Harts
    │
    ├── Linux Kernel
    │   ├── 入口: arch/riscv/kernel/head.S (_start_kernel)
    │   ├── 设置页表 (Sv39/Sv48)
    │   ├── Secondary harts: .Lsecondary_start
    │   └── start_kernel() → rest_init()
    │
    └── User Space (/sbin/init)
```

**RISC-V SBI 接口**：

```
SBI (Supervisor Binary Interface) 关键服务:

  Legacy Extensions (v0.1):
  ├── sbi_set_timer()        # 设置 mtimecmp
  ├── sbi_console_putchar()  # 控制台输出
  ├── sbi_console_getchar()  # 控制台输入
  ├── sbi_clear_ipi()        # 清除 IPI
  ├── sbi_send_ipi()         # 发送 IPI
  ├── sbi_remote_fence_i()   # 远程 FENCE.I
  ├── sbi_remote_sfence_vma()# 远程 SFENCE.VMA
  └── sbi_shutdown()         # 关机

  v0.2+ Extensions:
  ├── Base Extension
  ├── Timer Extension (替代 set_timer)
  ├── IPI Extension (替代 send_ipi)
  ├── RFENCE Extension (替代 remote_fence)
  ├── HSM Extension (Hart State Management)
  │   ├── sbi_hart_start()
  │   ├── sbi_hart_stop()
  │   ├── sbi_hart_get_status()
  │   └── sbi_hart_suspend()
  ├── SRST Extension (System Reset)
  └── PMU Extension (Performance Monitoring)

  调用方式: ecall 指令 (在 S-mode 下触发 M-mode 陷阱)
    a7 = SBI Extension ID
    a6 = SBI Function ID
    a0-a5 = 参数
```

### 5.3 ARM Cortex-M 启动链

```
Cortex-M 启动流程 (简单 MCU):

  Reset
    │
    ├── 向量表 (Vector Table)
    │   ├── 0x00000000: 初始 SP 值
    │   ├── 0x00000004: Reset_Handler 地址
    │   ├── 0x00000008: NMI_Handler
    │   ├── 0x0000000C: HardFault_Handler
    │   ├── ...
    │   └── 0x0000003C: SysTick_Handler
    │
    ├── Reset_Handler
    │   ├── 复制 .data section (从 Flash 到 SRAM)
    │   ├── 清零 .bss section
    │   ├── 初始化 SystemInit() (时钟/PLL)
    │   └── 跳转到 main()
    │
    └── main() (应用程序)
        ├── 外设初始化 (UART/SPI/I2C/GPIO)
        └── 主循环 (while(1))

  MCUboot (Secure Boot for Cortex-M):
  ├── 两个镜像槽: Slot 0 (运行) / Slot 1 (更新)
  ├── 启动时验证 Slot 0 签名
  ├── 如果需要升级: 交换 Slot 0 ↔ Slot 1
  ├── 回滚保护: 防止降级攻击
  └── 支持: 签名验证 (RSA/ECDSA)、加密镜像
```

---
