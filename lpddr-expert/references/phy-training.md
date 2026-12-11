# PHY 与训练参考

> 遵守 SKILL.md 的输出语言规范与文档溯源铁律。

## 六、PHY（物理层）设计

### 6.1 PHY 架构

PHY 负责 MC 逻辑域到 DRAM 物理接口的转换：

```
PHY 内部架构：
┌─────────────────────────────────────────────────────────┐
│                    PHY                                    │
│                                                          │
│  DFI 接口 ←→ CMU (Clock Management Unit)               │
│              │                                            │
│              ├─ PLL / DLL  →  CK_t/CK_c                 │
│              ├─ WCK PLL    →  WCK_t/WCK_c               │
│              └─ Clock Tree → 分发时钟到各 IO            │
│                                                          │
│  DFI 接口 ←→ 数据路径 (Data Path)                       │
│              │                                            │
│              ├─ Write FIFO → Write Serializer → DQ IO     │
│              ├─ Read FIFO  ← Read Deserializer  ← DQ IO  │
│              ├─ DQS Tx    → DQS_t/DQS_c                   │
│              └─ DQS Rx    ← DQS_t/DQS_c                   │
│                                                          │
│  DFI 接口 ←→ CA 路径 (Command Address Path)              │
│              │                                            │
│              └─ CA Serializer → CA[6:0]                 │
│                                                          │
│  DFI 接口 ←→ 辅助控制                                    │
│              │                                            │
│              ├─ ODT Control → ODT 值                     │
│              ├─ Reset Control → RESET_n                   │
│              ├─ CKE Control → CKE                        │
│              └─ ZQ Calibration Engine                     │
│                                                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │        Training Engine (训练引擎)                  │    │
│  │  - Write Leveling (写平衡)                       │    │
│  │  - Read Leveling (读平衡)                        │    │
│  │  - Write Deskew (写偏移校正)                     │    │
│  │  - Read Deskew (读偏移校正)                      │    │
│  │  - VrefDQ Training                               │    │
│  │  - VrefCA Training                               │    │
│  │  - CA Training (LPDDR5)                          │    │
│  │  - WCK2CK Training (LPDDR5)                      │    │
│  │  - Gate Training                                 │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### 6.2 CMU（Clock Management Unit）

| 模块 | 功能 | 说明 |
|------|------|------|
| PLL | 锁相环 | 生成高速 CK/WCK 时钟 |
| DLL | 延迟锁定环 | 调节 DQS 与 CK 的相位关系 |
| Clock Divider | 时钟分频 | WCK:CK = 2:1 |
| Clock Tree | 时钟树 | 均衡分发时钟到各 IO |
| Clock Gating | 时钟门控 | 低功耗时钟控制 |

### 6.3 数据路径（Data Path）

**写入路径**：
```
MC 写数据 → DFI WRDATA → Write FIFO → Write Serializer → DQ IO Pad
                                                ↑
                                        DQS Tx（数据对齐发送）
```

**读取路径**：
```
DQ IO Pad → Read Deserializer → Read FIFO → DFI RDDATA → MC
     ↑
DQS Rx（数据采样窗口对齐）
```

关键参数：
- **SerDes Ratio**：LPDDR4 为 4:1（DDR），LPDDR5 为 8:1（DDR）或 16:1（WCK DDR）
- **FIFO 深度**：取决于 RL/WL 和 DQSCK 容限
- **数据位宽**：匹配 DRAM 数据宽度（×16/×32），内部可能有 ECC 通道

### 6.4 IO 电路设计

| IO 类型 | 发送端 (Tx) | 接收端 (Rx) | 特殊电路 |
|---------|-------------|-------------|----------|
| CK/WCK | CML 驱动 | 差分接收 | 100Ω 片端终止 |
| DQS | SSTL/PSEUDO-Diff | 差分接收 | ODT 可控 |
| DQ | SSTL 推挽 | 单端接收 | ODT 可控 |
| CA | SSTL 推挽 | — | — |

**ODT（On-Die Termination）**：
- LPDDR5 支持动态 ODT（通过 MR3[8:6] 读 ODT / MR3[5:3] 写 ODT）
- ODT 值：RZQ/1=240Ω, RZQ/2=120Ω, RZQ/3=80Ω, RZQ/4=60Ω, RZQ/6=40Ω, RZQ/8=30Ω, RZQ/12=20Ω
- ODT 切换时机需满足 tODTon/tODToff

## 七、训练（Training）流程

### 7.1 LPDDR5 完整训练序列

```
上电/复位
    │
    ▼
1. Reset Initialization
    │  RESET_n 拉低 → 释放 → DRAM 初始化
    │  等待 tINIT1, tINIT2
    ▼
2. ZQ Calibration (Long)
    │  ZQ Long Calibration
    │  等待 tZQINIT
    ▼
3. MR Programming
    │  通过 MRS 配置所有 Mode Register
    ▼
4. CA Training (Link Training)
    │  LPDDR5 独有：校准 CA 信号与 CK 的对齐
    ▼
5. WCK2CK Training
    │  LPDDR5 独有：校准 WCK 与 CK 的相位关系
    ▼
6. Write Leveling
    │  调整每个 DQS 相对于 WCK/CK 的相位
    ▼
7. Read Gate Training
    │  确定 DQS 读选通窗口
    ▼
8. Read Centering / Read Deskew
    │  调整 DQ 采样相位，居中数据眼
    ▼
9. Write Centering / Write Deskew
    │  调整 DQ 发送相位，居中数据眼
    ▼
10. VrefDQ Training
    │  优化 DQ 参考电压
    ▼
11. VrefCA Training（可选）
    │  优化 CA 参考电压
    ▼
12. DFEOE Training / DFE Training（可选）
    │  LPDDR5X 特有：DFE 均衡器训练
    ▼
完成 → 进入 Normal Operation
```

### 7.2 各训练阶段详解

#### CA Training（LPDDR5 独有）

目的：校准 CA[6:0] 信号相对于 CK 的采样窗口

流程：
1. MC 发送 CA Training 命令（MR21[3:0] = 0110）
2. PHY 遍历不同延迟值，发送训练模式
3. DRAM 反馈 CA 校验结果（通过 DQ 信号）
4. PHY 确定最佳 CA 延迟设置

```
MC → DRAM: CA Training Pattern (MR15/21)
PHY 扫描 delay tap:
  - 对每个 delay tap，发送已知 CA pattern
  - DRAM 回复比较结果 (Pass/Fail)
  - 收集所有 Pass 的 delay range
  - 计算中心点作为最优 delay
```

#### WCK2CK Training（LPDDR5 独有）

目的：校准 WCK_t/WCK_c 相对于 CK_t/CK_c 的相位偏移

过程：
1. DRAM 通过 MR18 设置 WCK2CK 同步模式
2. PHY 调整 WCK 相对于 CK 的延迟
3. 通过 DQ 反馈通道获取同步结果
4. 确定最优 WCK2CK 延迟值

WCK2CK 偏移存储在 MR18[6:4]（可编程 0-7 步进）。

#### Write Leveling

目的：使所有 DQS Strobe 的边沿与 WCK（LPDDR5）或 CK（LPDDR4）对齐

方法：
- PHY 调整每个 DQS Lane 的输出延迟
- 逐个 Lane 调整，直到 WCK 和 DQS 边沿对齐

```
对每个 DQS Lane:
  PHY 发送 Write Leveling pattern (训练命令)
  PHY 扫描 delay tap (0 到 max)
  收集每个 tap 的通过/失败结果
  确定最佳延迟值
```

#### Read Leveling (Read Gate Training)

目的：确定 DQS Read Gate 的开启时机

方法：
- PHY 发送 Read 命令到 DRAM
- PHY 扫描 DQS Gate 开启延迟
- 确定数据有效窗口

#### Read Centering / Deskew

目的：将每个 DQ 位的采样点置于数据眼的中心

方法：
- PHY 逐位扫描（per-bit sweep）
- 收集每个 DQ 位的数据有效窗口（left edge / right edge）
- 计算中心点
- 考虑电压/温度变化留 margin

```
对每个 DQ bit:
  扫描 delay tap:
    发送已知读 pattern
    检查每个 tap 的正确性
    记录 left_edge 和 right_edge
  计算 center = (left_edge + right_edge) / 2
  设置最优 delay
```

#### Write Centering / Write Deskew

目的：确保 MC 写出的数据在 DRAM 接收端采样窗口中心

方法：
- PHY 逐位调整 DQ 发送延迟
- 通过 Write-Read-Back 校验确认

#### VrefDQ Training

目的：优化 DQ 接收端的参考电压

方法：
- 扫描 VrefDQ 电压值
- 在每个电压值下执行 Read 测试
- 选择最大数据眼对应的 VrefDQ

VrefDQ 通过 MR6[6:0]（7-bit 控制）设置，范围由 MR7[2:0] 选择。

### 7.3 训练失败分析

| 训练阶段 | 失败表现 | 可能原因 | 调试方向 |
|----------|----------|----------|----------|
| CA Training | 无 Pass window | 信号完整性差、SI 问题、CK 抖动 | 检查 SI 仿真、PCB 布线、CK PLL |
| WCK2CK | 无法同步 | WCK 频率偏差、PCB 延迟不匹配 | 检查 WCK PLL、PCB 等长 |
| Write Leveling | 延迟超出范围 | 走线延迟差大、ODT 不匹配 | 检查 Fly-by 拓扑、DQS-DQ Skew |
| Read Gate | 无有效窗口 | DQSCK 过大、信号衰减 | 检查 Vref、信号质量 |
| Read Centering | 窗口过窄/为0 | SI 问题、 Crosstalk、ISI | 检查 PCB 串扰、终端电阻 |
| VrefDQ | 无最优值 | 温度/电压条件差 | 调整 Vref 范围、检查电源完整性 |

### 8.2 PHY RTL 设计

#### DFI 接口 Wrapper

```verilog
// DFI 命令接口（简化）
module dfi_cmd_if (
    input  logic        dfi_clk,
    input  logic        dfi_clk_en,
    input  logic [7:0]  dfi_cs_n,       // 每芯片选择
    input  logic [6:0]  dfi_ca,
    input  logic        dfi_rst_n,
    input  logic [1:0]  dfi_cke,
    input  logic        dfi_odt,
    // DFI 写数据
    input  logic [DW-1:0] dfi_wrdata,
    input  logic        dfi_wrdata_en,
    input  logic [DW/8-1:0] dfi_wrdata_mask,
    // DFI 读数据
    output logic [DW-1:0] dfi_rddata,
    output logic        dfi_rddata_valid,
    output logic [DW/8-1:0] dfi_rddata_dbi,
    // LPDDR5 WCK
    input  logic        dfi_wck,
    input  logic [1:0]  dfi_wck_cs,
    // 状态信号
    output logic        dfi_init_complete,
    input  logic        dfi_init_start,
    output logic [1:0]  dfi_freq_ratio,
    // Alert
    output logic        dfi_alert_n,
    // PHY 状态
    output logic [15:0] dfi_status,
    // Low Power
    input  logic [1:0]  dfi_lp_wakeup,
    input  logic [1:0]  dfi_lp_req,
    output logic [1:0]  dfi_lp_ack,
);
```

#### 训练引擎状态机

```verilog
typedef enum logic [3:0] {
    TRAIN_IDLE,
    TRAIN_RESET_INIT,
    TRAIN_ZQ_CAL,
    TRAIN_MR_PROGRAM,
    TRAIN_CA_TRAIN,       // LPDDR5
    TRAIN_WCK2CK,         // LPDDR5
    TRAIN_WRITE_LEVEL,
    TRAIN_READ_GATE,
    TRAIN_READ_CENTER,
    TRAIN_WRITE_CENTER,
    TRAIN_VREF_DQ,
    TRAIN_VREF_CA,
    TRAIN_DFE,            // LPDDR5X
    TRAIN_COMPLETE
} train_state_e;
```

