# 时序与信号验证参考

> 遵守 SKILL.md 的输出语言规范与文档溯源铁律。

## 三、时序参数体系

### 3.1 核心时序参数

| 参数 | 全称 | LPDDR4 | LPDDR5 | LPDDR5X | 单位 |
|------|------|--------|--------|---------|------|
| **tRCD** | Row to Column Delay | 18 | 16/18 | 14/16 | nCK |
| **tRP** | Row Precharge | 21 | 18/21 | 16/18 | nCK |
| **tRAS** | Row Active Time | 42 | 32/35 | 30/33 | nCK |
| **tRC** | Row Cycle | 60 | 48/52 | 46/50 | nCK |
| **tFAW** | Four Activate Window | 50 | 28/30 | 24/28 | nCK |
| **tRRD** | Row to Row Delay | 10 | 6 | 6 | nCK |
| **tCCD** | Column to Column Delay | 4 | 4/BL | 4/BL | nCK |
| **WL** | Write Latency | — | — | — | nCK |
| **RL** | Read Latency | — | — | — | nCK |
| **CL** | CAS Latency | — | — | — | nCK |
| **WTR** | Write to Read | 10 | — | — | nCK |
| **tWTR_L** | Write to Read (long) | 8 | — | — | nCK |
| **tWTR_S** | Write to Read (short) | 4 | — | — | nCK |
| **tRTP** | Read to Precharge | 8 | — | — | nCK |
| **tBURST** | Burst Length | 16 | 16/32 | 16/32 | nCK |

### 3.2 LPDDR5/5X 特有时序

| 参数 | 描述 | 说明 |
|------|------|------|
| **WL** | Write Latency | ACT 到首个写数据的延迟（WCK 周期） |
| **RL** | Read Latency | READ 命令到首个读数据的延迟（WCK 周期） |
| **DQSCK** | DQS 到 CK 偏移 | 读数据 DQS 相对于 CK 的偏移 |
| **DQSCKE** | DQSCK 误差容限 | DQSCK 采样窗口要求 |
| **tCKDQS_L** | CK 到 WCK 建立 | 长模式下 CK 到 WCK 的建立时间 |
| **tCKDQS_T** | CK 到 WCK 建立 | 短模式下 CK 到 WCK 的建立时间 |
| **tLCKSR** | Link Training CK 间隔 | CA Training 期间 CK 脉冲间距 |

### 3.3 速度等级与时序关系

LPDDR5 以 nCK 为单位定义时序，但不同速度等级对应不同的 tCK：

| 速度等级 | 数据速率 | CK 频率 | WCK 频率 | tCK |
|----------|----------|---------|----------|-----|
| 6400 | 6400 Mbps | 3200 MHz | 6400 MHz | 312.5 ps |
| 6400-3200 | 6400/3200 | — | — | — |
| 5500-2750 | 5500/2750 | — | — | — |
| 4800-2400 | 4800/2400 | — | — | — |
| 4266-2133 | 4266/2133 | — | — | — |
| 4267-2133 | 4267/2133 | — | — | — |

### 3.4 刷新时序

| 参数 | 描述 | 典型值 |
|------|------|--------|
| **tREFI** | 刷新间隔 | ~7.8 μs（JEDEC 标准 85°C） |
| **tRFC** | 刷新周期 | 350-510 ns |
| **tRFCab** | 全阵列刷新周期 | 350-510 ns |
| **tRFCpb** | 每个 Bank 刷新周期 | 160-260 ns |
| **REFI_Max** | 最大刷新间隔 | 9× tREFI |
| **REFI_MPB** | 多 Purpose Bank 刷新 | — |
| **tREFI_pb** | Per-Bank 刷新间隔 | — |

### 3.5 LPDDR5 DFS（Data Frequency Scaling）

DFS 允许在不关闭 CK 的情况下，切换数据速率以节省功耗：

| DFS 模式 | 描述 | 切换时间 |
|----------|------|----------|
| DFS-R | Read DFS，仅改变读频率 | ~100 ns |
| DFS-W | Write DFS，仅改变写频率 | ~100 ns |
| DFS-RW | 同时改变读写频率 | ~150 ns |
| DFS-Sync | 同步切换 | — |

DFS 流程：
1. MC 发送 PDE 进入 Power-Down
2. 切换 PLL 频率
3. MC 发送 PDX 退出 Power-Down
4. DRAM 同步到新频率

### 8.3 验证策略

| 验证层级 | 方法 | 工具 | 覆盖目标 |
|----------|------|------|----------|
| 单元验证 | UVM/Verilator | VCS/Xcelium/Verilator | 控制器各子模块 |
| 集成验证 | MC+PHY 联合仿真 | VCS/Xcelium | DFI 接口协议、训练流程 |
| 系统验证 | MC+PHY+DRAM 模型 | VCS+DRAM 模型 | 端到端数据通路 |
| 性能验证 | 带宽/延迟测试 | 自定义 Scoreboard | QoS、带宽利用率 |
| SI 仿真 | 信号完整性 | ADS/HSPICE/Q3D | 信号质量、ISI、串扰 |
| 门级仿真 | GLS + SDF | VCS + SDF | 时序收敛验证 |
| FPGA 原型 | 实际 DRAM 芯片 | Xilinx/Intel FPGA | 真实训练收敛 |

#### 关键验证场景

- 正常读写操作（各种 Burst Length、Auto Precharge）
- Bank 交替读写（tCCD_S / tCCD_L 约束）
- 刷新操作（tREFI、tRFC 约束）
- DFS 切换（全流程：PDE → 频率切换 → PDX）
- Self-Refresh 进出
- Power-Down 进出
- Per-Bank Refresh
- DPC 双 Rank 操作
- ZQ 校准（Long / Short）
- 训练全流程（上电 → 正常操作）
- 温度变化训练容限
- 错误注入与恢复（DFI Alert、Parity Error）
- 背压场景（下游反压）

### 10.1 PCB 布局与 SI 约束

| 信号 | 阻抗 | 等长容差 | 差分耦合 | 备注 |
|------|------|----------|----------|------|
| CK_t/CK_c | 40-60Ω (diff) | ±5 mil | 紧耦合 | 最关键信号 |
| WCK_t/WCK_c | 40-60Ω (diff) | ±10 mil | 紧耦合 | LPDDR5 |
| DQS_t/DQS_c | 40-60Ω (diff) | ±10 mil | 紧耦合 | 每 DQ Byte 一对 |
| CA[6:0] | 40-60Ω (SE) | ±50 mil | — | 与 CK 匹配组 |
| DQ[n:0] | 40-60Ω (SE) | ±50 mil | — | 与 DQS 匹配组 |
| CS_n | 40-60Ω (SE) | ±50 mil | — | 与 CK 匹配组 |
| CKE | 40-60Ω (SE) | ±50 mil | — | 与 CK 匹配组 |

SI 仿真要点：
- **IBIS/AMI 模型**：使用 DRAM 芯片厂商提供的 IBIS 模型
- **眼图分析**：在接收端仿真数据眼，确认 margin
- **ISI（码间干扰）**：连续翻转模式的信号质量
- **串扰分析**：相邻信号间的耦合
- **S 参数提取**：PCB 走线、过孔、连接器的 S 参数

