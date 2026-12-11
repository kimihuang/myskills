# 内存控制器架构参考

> 遵守 SKILL.md 的输出语言规范与文档溯源铁律。

## 五、内存控制器（MC）架构设计

### 5.1 MC 整体架构

```
                    ┌──────────────────────────────────────────┐
                    │              Memory Controller            │
                    │                                          │
  AXI/ACE ────────→│  ┌────────┐  ┌──────────┐  ┌─────────┐ │
  (或 CHI 总线)     │  │ CMD    │  │  SCHED   │  │   QOS   │ │
                    │  │ Parser │→ │  Engine   │→ │ Manager │ │
                    │  └────────┘  └──────────┘  └─────────┘ │
                    │       ↓              ↓                    │
                    │  ┌────────┐  ┌──────────┐  ┌─────────┐ │
                    │  │ Timing │  │  Bank    │  │ Refresh │ │
                    │  │ Control│  │  Manager │  │ Manager │ │
                    │  └────────┘  └──────────┘  └─────────┘ │
                    │       ↓              ↓                    │
                    │  ┌────────────────────────────────────┐  │
                    │  │         Command Queue              │  │
                    │  │  (Read Queue / Write Queue /       │  │
                    │  │   Act Queue / Ref Queue)           │  │
                    │  └────────────────────────────────────┘  │
                    │       ↓                                   │
                    │  ┌────────────────────────────────────┐  │
                    │  │         PHY Interface (DFI)         │  │
                    │  └────────────────────────────────────┘  │
                    └─────────────┬────────────────────────────┘
                                  │ DFI (PHY Interface)
                                  ↓
                    ┌──────────────────────────────────────────┐
                    │              PHY Layer                   │
                    │  ┌────────┐  ┌────────┐  ┌───────────┐ │
                    │  │  CK/   │  │  DQS   │  │   DQ      │ │
                    │  │  WCK   │  │  Tx/Rx │  │   Tx/Rx   │ │
                    │  └────────┘  └────────┘  └───────────┘ │
                    │  ┌────────┐  ┌────────┐  ┌───────────┐ │
                    │  │  CA    │  │  ODT   │  │  ZQ Cal   │ │
                    │  │  Tx    │  │  Ctrl  │  │           │ │
                    │  └────────┘  └────────┘  └───────────┘ │
                    │  ┌────────────────────────────────────┐  │
                    │  │    Training Engine (HW State Machine)│  │
                    │  └────────────────────────────────────┘  │
                    └─────────────┬────────────────────────────┘
                                  │
                                  ↓
                           LPDDR DRAM
```

### 5.2 MC 核心子模块

#### 命令调度器（Command Scheduler）

职责：将前端请求转换为满足 DRAM 时序约束的命令序列

关键设计考量：
- **行激活调度**：追踪每个 Bank 的打开/关闭状态，避免 tFAW 违例
- **Bank 交替**：利用 Bank Group 交替（tCCD_S）提升吞吐
- **Read/Write 排序**：满足 tWTR、tRTP 转换约束
- **刷新调度**：按时插入 REF 命令，不阻塞关键路径
- **QoS 优先级**：高优先级请求可抢占低优先级

调度规则优先级：
1. **刷新请求**：必须在 tREFI 超时前执行
2. **恢复请求**：tRAS 最小保持时间到期后的 PRECHARGE
3. **读请求**：RL 决定的读延迟时间敏感
4. **写请求**：缓冲后可延迟发送
5. **激活请求**：行打开操作

#### 时序控制器（Timing Controller）

职责：跟踪和维护所有 DRAM 时序约束

```
每个 Bank 维护状态：
- bank_state: { IDLE, ACTIVE, PRECHARGING, REFRESHING, POWER_DOWN, SELF_REFRESH }
- activate_time: 上次 ACT 命令时间戳
- read_time: 上次 READ 命令时间戳
- write_time: 上次 WRITE 命令时间戳
- precharge_time: 上次 PRE 命令时间戳
- refresh_time: 上次 REF 命令时间戳

全局时序追踪：
- last_act_times[4]: 最近 4 次 ACT 时间 → tFAW 约束
- last_refresh_time: 上次 REF 时间 → tREFI 约束
- dfs_in_progress: DFS 状态标记
```

#### 刷新管理器（Refresh Manager）

- **ZQ 校准周期**：Long Calibration (tZQINIT, tZQCL) / Short Calibration (tZQCS)
- **自动刷新**：定时发送 REF / REFpb
- **温度感知刷新**：根据 MR4[2:0] 温度范围调整 tREFI
- **Per-Bank Refresh**：减少刷新对带宽的影响

#### 带宽优化

- **Write Bypass**：写数据缓存在 MC，读请求优先
- **Write Bunching**：合并连续写操作减少 tWTR 切换
- **Read Bunching**：合并连续读操作减少 tRTP
- **Address Interleaving**：跨 Rank/Bank Group 交错寻址

### 5.3 DFI（DRAM PHY Interface）

DFI 是 MC 与 PHY 之间的标准化接口协议（由 JEDEC DFI 委员会制定）：

| 信号组 | 方向 | 描述 |
|--------|------|------|
| **dfi_cs_n** | MC→PHY | 片选信号 |
| **dfi_ca** | MC→PHY | 命令地址 |
| **dfi_act_n** | MC→PHY | 激活信号（LPDDR4） |
| **dfi_wrdata** | MC→PHY | 写数据 |
| **dfi_wrdata_en** | MC→PHY | 写数据有效 |
| **dfi_wrdata_mask** | MC→PHY | 写数据掩码 |
| **dfi_rddata** | PHY→MC | 读数据 |
| **dfi_rddata_valid** | PHY→MC | 读数据有效 |
| **dfi_rddata_dbi** | PHY→MC | DBI 数据 |
| **dfi_rddata_dbi_en** | MC→PHY | DBI 使能 |
| **dfi_wck** | MC→PHY | WCK 信号（LPDDR5） |
| **dfi_cke** | MC→PHY | 时钟使能 |
| **dfi_odt** | MC→PHY | ODT 控制 |
| **dfi_reset_n** | MC→PHY | 复位 |
| **dfi_freq_ratio** | MC↔PHY | 频率比通知（LPDDR5 DFS） |
| **dfi_alert_n** | PHY→MC | DRAM Alert（温度/错误） |
| **dfi_status** | PHY→MC | PHY 状态报告 |
| **dfi_init_start/complete** | 双向 | 初始化握手 |
| **dfi_phymstr_ack** | PHY→MC | PHY Master 应答 |
| **dfi_lp_ctrl** | MC→PHY | 低功耗控制 |

**DFI 版本**：
- DFI 3.0：支持 LPDDR4
- DFI 4.0：支持 LPDDR5，新增 WCK、DPC、DFS 信号
- DFI 5.0：支持 LPDDR5X/5T，增强训练接口

### 8.1 MC RTL 设计

#### 命令队列设计

```verilog
// 命令队列项（每个 Bank 或每个 Bank Group 一个队列）
typedef struct packed {
    logic        valid;
    cmd_type_e   cmd_type;    // ACT, READ, WRITE, PRE, REF
    logic [3:0]  bank;
    logic [15:0] row;
    logic [5:0]  col;
    logic        auto_pre;   // Auto Precharge
    logic [1:0]  burst_len;  // BL16 / BL32
    logic [7:0]  qos;        // QoS 优先级
    logic [31:0] timestamp;  // 时间戳（用于时序仲裁）
} cmd_entry_t;

// 命令仲裁器
// 优先级仲裁：
// 1. Refresh 请求（必须保证）
// 2. 当前 Bank 的 ACT（tRCD 等待中）
// 3. 当前 Bank 的 READ/WRITE
// 4. 其他 Bank 的 ACT
// 5. 其他 Bank 的 READ/WRITE
// 6. PRECHARGE
```

#### 时序检查逻辑

```verilog
// 时序检查：发送命令前验证所有相关时序约束
function automatic logic can_issue_cmd(
    input cmd_type_e       cmd,
    input bank_state_e     bank_state,
    input logic [15:0]     time_since_act,   // tRAS, tRCD check
    input logic [15:0]     time_since_read,  // tCCD, tWTR check
    input logic [15:0]     time_since_write, // tCCD, tRTP check
    input logic [15:0]     time_since_pre,   // tRP check
    input logic [31:0]     act_times[4],    // tFAW check (最近4次ACT)
    input logic [31:0]     current_time
);
    // 检查所有适用的时序约束
    case (cmd)
        ACT: begin
            // tRCD: 同一 Bank 两次 ACT 间需 tRCD + tRAS
            // tFAW: 任意 4 次 ACT 窗口
        end
        READ: begin
            // tRCD: ACT 之后需等待 tRCD
            // tCCD: 同 Bank Group 上次读/写后需 tCCD
            // tWTR: 上次写之后需等待 tWTR
        end
        WRITE: begin
            // tRCD: ACT 之后需等待 tRCD
            // tCCD: 同 Bank Group 上次读/写后需 tCCD
        end
        PRE: begin
            // tRAS: ACT 之后最少保持 tRAS
            // tRTP: 上次读之后需 tRTP
        end
        REF: begin
            // 所有 Bank 必须处于 IDLE 或 Precharged 状态
            // 距上次 REF 需 tREFI
        end
    endcase
endfunction
```

#### 刷新控制器

```verilog
// 刷新控制器状态机
typedef enum logic [2:0] {
    REF_IDLE,
    REF_PRECHARGE_ALL,  // 发送 PRE 给所有 Active Bank
    REF_WAIT_PRE,        // 等待 PRE 完成
    REF_ISSUE,           // 发送 REF 命令
    REF_WAIT_REF,        // 等待 REF 完成（tRFC）
    REF_ZQ_CAL,          // 可选：ZQ 校准
    REF_DONE
} ref_state_e;
```

