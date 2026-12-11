# JEDEC 协议参考

> 遵守 SKILL.md 的输出语言规范与文档溯源铁律。

## 一、LPDDR 协议演进与对比

### 1.1 LPDDR 系列演进

| 特性 | LPDDR4 | LPDDR4X | LPDDR5 | LPDDR5X | LPDDR5T |
|------|--------|---------|--------|---------|---------|
| JEDEC 标准 | JESD209-4 | JESD209-4B | JESD209-5B | JESD209-5E | JESD209-5F |
| 发布年份 | 2014 | 2017 | 2019 | 2021 | 2024 |
| VDDQ (V) | 1.1 | 1.1 | 1.1 | 1.1 | 1.1 |
| VDD2 (V) | 1.1 | — | 1.05 | 1.05 | 1.05 |
| I/O 电压 (V) | 1.1 | 1.1 | — | — | — |
| 数据速率 | 3200/4266 Mbps | 4266 Mbps | 6400 Mbps | 8533 Mbps | 9600 Mbps |
| 通道数 | 2 (×16/×32) | 2 (×16/×32) | 2 (×16/×32) | 2 (×16/×32) | 2 (×16/×32) |
| Bank 结构 | 8 Bank × 2 BG | 8 Bank × 2 BG | 8 Bank × 4 BG | 8 Bank × 4 BG | 8 Bank × 4 BG |
| Burst Length | 16 (BL8×2) | 16 | 16 / 32 | 16 / 32 | 16 / 32 |
| Bank Group 交替 | ✓ | ✓ | ✓ | ✓ | ✓ |
| DQS 信号 | 差分 | 差分 | 差分 | 差分 | 差分 |
| WCK 信号 | 无 | 无 | 差分 | 差分 | 差分 |
| VREF 调整 | ✓ | ✓ | ✓ | ✓ | ✓ |
| DVFSA | — | — | ✓ | ✓ | ✓ |
| Link Training | — | — | ✓（CA Training） | ✓ | ✓ |
| Write Preamble | 2 tCK | 2 tCK | 2 tCK（可配） | 2 tCK | 2 tCK |
| Read Preamble | 2 tCK | 2 tCK | 2 tCK（可配） | 2 tCK | 2 tCK |
| DPC (Device Per Channel) | — | — | ✓ | ✓ | ✓ |
| 带宽 (峰值/16bit) | 12.8 GB/s | 17 GB/s | 25.6 GB/s | 34.1 GB/s | 38.4 GB/s |
| 低功耗特性 | — | — | SDO、VDDQ/VDD2 独立电源 | SDO、超低电压 VDDQH | 更高速低功耗优化 |

### 1.2 LPDDR5 关键架构变化（vs LPDDR4/4X）

1. **WCK（Write Clock）引入**：数据速率超过 6400 Mbps 后，需要独立 WCK 时钟源，WCK:CK = 2:1
2. **命令地址（CA）信号架构变化**：LPDDR5 命令通过两个周期发送，支持更丰富的命令集
3. **Bank Group 扩展**：从 2 Bank Group 扩展到 4 Bank Group，提升并发能力
4. **突发长度选择**：支持 BL16 和 BL32，BL32 适用于深度流水线应用
5. **DFS（Data Frequency Scaling）**：数据速率与 CK 频率独立切换，支持从高速切换到低速节能
6. **Link Training**：上电时 CA/DQS 与 CK 之间的对齐训练
7. **DPC（Device Per Channel）**：一个通道可挂载两个 Rank（DPC=2），提升通道利用率

## 二、LPDDR 信号与引脚定义

### 2.1 LPDDR4/4X 信号列表

| 信号 | 方向 | 描述 | 备注 |
|------|------|------|------|
| CK_t/CK_c | MC→DRAM | 差分时钟 | 速率 = 数据速率/2 |
| CS_n | MC→DRAM | 片选（低有效） | 替代 CS_n 用于命令锁存 |
| CA[5:0] | MC→DRAM | 命令地址复用 | 双周期命令编码 |
| CKE | MC→DRAM | 时钟使能 | — |
| ACT_n | MC→DRAM | 激活命令 | 独立 ACT 信号（LPDDR4 特有） |
| DQ[n:0] | 双向 | 数据总线 | ×16 或 ×32 |
| DQS_t/DQS_c | 双向 | 差分数据选通 | 每字节一对 |
| DM_n | MC→DRAM | 数据掩码 | 写操作时有效 |
| DMI_n | MC→DRAM | 数据掩码反相 | LPDDR5 特有 |
| RESET_n | MC→DRAM | 异步复位 | — |
| ZQ | MC→DRAM | 阻抗校准 | 连接外部电阻 |
| VREF_CA | DRAM→MC | CA 参考电压 | DRAM 输出 |
| VREF_DQ | DRAM→MC | DQ 参考电压 | DRAM 输出 |

### 2.2 LPDDR5/5X 信号列表（新增信号）

| 信号 | 方向 | 描述 | 备注 |
|------|------|------|------|
| WCK_t/WCK_c | MC→DRAM | 差分写入时钟 | WCK:CK = 2:1，用于写数据采样 |
| CA[6:0] | MC→DRAM | 命令地址复用 | 从 6 位扩展到 7 位 |
| DMI_n | MC→DRAM | 数据掩码指示 | LPDDR5 新增 |
| RESET_n | MC→DRAM | 异步复位 | — |
| VDDQH | DRAM | I/O 高电压电源 | LPDDR5X 特有，1.2V 供电 |

### 2.3 LPDDR5 双周期命令编码

LPDDR5 的 CA 信号通过 2 个 CS_n 周期传递命令：

```
CS_n 周期 1: CA[6:0]  → 操作码高半部分
CS_n 周期 2: CA[6:0]  → 操作码低半部分 + 地址/ Bank 信息
```

| 命令 | 周期 1 (CA[6:0]) | 周期 2 (CA[6:0]) | 描述 |
|------|-------------------|-------------------|------|
| ACT | 000 0000 | BA[3:0] RA[15:0] | 激活行 |
| PRE | 000 0001 | BA[3:0] | 预充电 |
| READ | 000 0010 | BA[3:0] COL[5:0] | 读命令 |
| WRITE | 000 0100 | BA[3:0] COL[5:0] | 写命令 |
| REF | 000 0101 | — | 刷新 |
| MRS | 000 0110 | MA[6:0] | 模式寄存器设置 |
| MRR | 000 0111 | MA[6:0] | 模式寄存器读取 |
| WRC (Write CRC) | 000 1001 | — | 写 CRC 校验 |
| CAS (CAS before RAS) | 000 1011 | — | CAS 命令 |
| RAS (RAS before CAS) | 000 1100 | — | RAS 命令 |
| PDE (Power-Down Enter) | 000 1110 | — | 进入 Power-Down |
| PDX (Power-Down Exit) | 000 1111 | — | 退出 Power-Down |
| SRE (Self-Refresh Enter) | 001 0000 | — | 进入自刷新 |
| SRX (Self-Refresh Exit) | 001 0001 | — | 退出自刷新 |
| PACA (Precharge All CA) | 001 0010 | — | 预充电所有 Bank |
| PASR (Partial Array SR) | 001 0100 | MA[6:0] | 部分阵列自刷新 |

## 四、Mode Register（模式寄存器）详解

### 4.1 LPDDR5 MR 映射表

| MR | 名称 | 描述 | 可读写 |
|----|------|------|--------|
| MR0 | BL / WR | Burst Length / Write Recovery | R/W |
| MR1 | CL / WL / nWR | CAS Latency / Write Latency / nWR | R/W |
| MR2 | RL / WR_le / RBT | Read Latency / Write Recovery for LPDDR5 | R/W |
| MR3 | ODT / DBI / CRC | ODT / DBI / CRC 设置 | R/W |
| MR4 | FSP-OP / CWL / MRD | Frequency Set Point / CAS Write Latency | R/W |
| MR5 | CA Parity / Alert | CA 校验 / Alert 功能 | R/W |
| MR6 | ODT / VrefDQ Training | ODT 细节 / VrefDQ 训练使能 | R/W |
| MR7 | VrefDQ Range | VrefDQ 范围设置 | R/W |
| MR8 | Read DBI / Write DBI | DBI-DC/DBI-WR 控制 | R/W |
| MR10 | CKE / Refresh Mode | CKE / Refresh 扩展 / 自刷新选项 | R/W |
| MR11 | ODT / VrefCA Training | ODT 细节 / VrefCA 训练使能 | R/W |
| MR12 | VrefCA Range | VrefCA 范围设置 | R/W |
| MR13 | Per-Bank Refresh | Per-Bank Refresh 控制 | R/W |
| MR14 | DRAM Die Info | Die 识别信息 | RO |
| MR15 | CA Training | CA Training 选项 | R/W |
| MR16 | Per-Bank Refresh / MRULA | PB Ref / MRULA 设置 | R/W |
| MR17 | WCK Preamble / WPST | WCK 前导码 / WPST 设置 | R/W |
| MR18 | ODT / WCK2CK / DFS | ODT / WCK2CK 偏移 / DFS 控制 | R/W |
| MR19 | FSP-WR | 写入频率集点 | R/W |
| MR20 | FSP-OP | 操作频率集点 | R/W |
| MR21 | Link Training / MCP | Link Training / MCP 控制 | R/W |
| MR22 | FSP-OP-WR | FSP 操作-写入映射 | R/W |
| MR24 | OP-CSR / WPST / CRC | 操作控制 / WPST / CRC 选项 | R/W |
| MR25 | CK / WCK / ODT 扩展 | 扩展时序参数 | R/W |
| MR26 | MCP Option | MCP 选项 | R/W |
| MR27 | DFE | DFE 训练选项 | R/W |
| MR28 | DQS Receiver Setting | DQS 接收器设置 | R/W |
| MR31 | MCP Option 扩展 | MCP 扩展选项 | R/W |
| MR40-MR63 | 厂商自定义 | Vendor Specific | R/W |

### 4.2 关键 MR 配置

**MR0 — Burst Length & Write Recovery**

| 位域 | 描述 | 取值 |
|------|------|------|
| MR0[1:0] | BL (Burst Length) | 00: Reserved, 01: BL16, 10: BL32, 11: Reserved |
| MR0[6:2] | WR (Write Recovery) | 取决于速度等级 |
| MR0[7] | AP (Auto Precharge) | 0: 禁止, 1: 使能 |

**MR1 — CL / WL / nWR**

| 位域 | 描述 | 取值 |
|------|------|------|
| MR1[2:0] | CL (CAS Latency) | 取决于速度等级 |
| MR1[5:3] | WL (Write Latency) | 取决于速度等级 |
| MR1[7:6] | nWR (Write Recovery) | 取决于速度等级 |

**MR2 — RL / WR_le / RBT**

| 位域 | 描述 | 取值 |
|------|------|------|
| MR2[2:0] | RL (Read Latency) | 取决于速度等级 |
| MR2[4:3] | RBT (Read Burst Type) | 00: Sequential, 01: Interleaved |
| MR2[6:5] | WR_le | Write Recovery LPDDR5 |
| MR2[7] | Reserved | — |

**MR3 — ODT / DBI / CRC**

| 位域 | 描述 | 取值 |
|------|------|------|
| MR3[0] | Read DBI-DC | 0: 禁止, 1: 使能 |
| MR3[1] | Write DBI-WR | 0: 禁止, 1: 使能 |
| MR3[2] | CRC | 0: 禁止, 1: 使能 |
| MR3[5:3] | Write ODT | 取决于速度等级 |
| MR3[8:6] | Read ODT | 取决于速度等级 |

**MR10 — CKE / Refresh Mode**

| 位域 | 描述 | 取值 |
|------|------|------|
| MR10[0] | PPR (Post Package Repair) | — |
| MR10[1] | Extended Refresh | — |
| MR10[2] | Self Refresh Abort | — |
| MR10[3:3] | ODT 阻抗选择 | — |
| MR10[5:4] | CKE 功能 | 00: 正常, 01: 仅 CS_n 使能 |
| MR10[7:6] | Refresh Mode | 00: 全阵列, 01: Per-Bank |

## 十一、JEDEC 标准参考

### 11.1 关键 JEDEC 标准

| 标准编号 | 名称 | 描述 |
|----------|------|------|
| JESD209-4B | LPDDR4/4X SDRAM | LPDDR4/4X 完整协议规范 |
| JESD209-5B | LPDDR5 SDRAM | LPDDR5 完整协议规范 |
| JESD209-5E | LPDDR5X SDRAM | LPDDR5X 完整协议规范 |
| JESD209-5F | LPDDR5T SDRAM | LPDDR5T 完整协议规范 |
| JESD21-C | Configurations for Solid State Memories | 封装与配置 |
| JESD229 | LPDDR5 MCP (Multi-Chip Package) | MCP 规范 |
| JEDEC DFI 5.0 | PHY Interface for LPDDR | MC-PHY 接口协议 |
| JESD8-25 | GDDR5X SGRAM | 参考 GDDR 设计 |
| JESD209-3E | LPDDR3 SDRAM | LPDDR3 规范（参考） |

### 11.2 协议文档关键章节速查

| 需求 | JEDEC 章节 |
|------|-----------|
| 信号定义与描述 | Chapter 2 (Pin Descriptions) |
| 命令真值表 | Chapter 4 (Command Truth Tables) |
| Mode Register 定义 | Chapter 5 (Mode Register Definitions) |
| 时序参数 | Chapter 6 (AC Operating Conditions) |
| 初始化序列 | Chapter 7 (Initialization and Calibration) |
| 电气特性 | Chapter 8 (DC and AC Electrical Characteristics) |
| ODT 规范 | Chapter 9 (On-Die Termination) |
| Training 流程 | Chapter 10 (Link Training) |
| 低功耗模式 | Chapter 11 (Low Power Modes) |
| 刷新规范 | Chapter 12 (Refresh Requirements) |
| 封装与物理 | Chapter 13 (Packages) |

