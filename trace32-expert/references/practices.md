# TRACE32 调试实践与架构

> 遵守 SKILL.md 的输出语言规范与注意事项。

## 二、JTAG / SWD 调试原理

### 2.1 JTAG (IEEE 1149.1) TAP 状态机

```
JTAG TAP 状态机 (16 状态):

              +--------+    1    +----------+
       +----->| Test-  |<------->| Run-Test/|
       |      | Logic  |   0     | Idle     |
       |      | Reset  |         +----------+
       |      +--------+              |
       |           | 0                | 0
       |           v                  v
       |      +--------+    0    +----------+    0    +--------+
       |      | Select |<------>| Select   |<------>| Capture|
       |      | DR-Scan|        | IR-Scan  |        | DR     |
       |      +--------+        +----------+        +--------+
       |           | 1               | 1                |
       |           v                 v                  | 1
       |      +--------+        +----------+            v
       |      | Select |        | Capture  |       +--------+
       |      | IR-Scan|<--+    | IR       |       | Shift  |
       |      +--------+   |    +----------+       | DR     |
       |           | 1     |         | 1           +--------+
       |           v       |         v                 |
       |      +--------+   |    +----------+           | 1
       |      | Capture|   |    | Shift    |           v
       |      | IR     |   |    | IR       |      +--------+
       |      +--------+   |    +----------+      | Exit1  |
       |           | 1     |         | 1           | DR     |
       |           v       |         v             +--------+
       |      +--------+   |    +----------+           |
       |      | Shift  |   |    | Exit1    |           | 0
       |      | IR     |   |    | IR       |           v
       |      +--------+   |    +----------+      +--------+
       |           | 1     |         | 0           | Pause  |
       |           v       |         v             | DR     |
       |      +--------+   |    +----------+       +--------+
       |      | Exit1  |   |    | Pause    |           |
       |      | IR     |   |    | IR       |           | 1
       |      +--------+   |    +----------+           v
       |           | 0     |         | 1           +--------+
       |           v       |         v             | Exit2  |
       |      +--------+   |    +----------+       | DR     |
       |      | Pause  |   |    | Exit2    |       +--------+
       |      | IR     |   |    | IR       |           |
       |      +--------+   |    +----------+           |
       |           | 1     |         | 1               | 1
       |           v       |         v                 v
       |      +--------+   |    +----------+      +--------+
       |      | Exit2  |   |    | Update   |      | Update |
       |      | IR     |   |    | IR       |      | DR     |
       |      +--------+   |    +----------+      +--------+
       |           | 1           | 1                     |
       |           v             v                       |
       |      +--------+   +----------+                 |
       |      | Update |   | Select   |                 |
       |      | IR     |   | DR-Scan  |<----------------+
       |      +--------+   +----------+
```

**关键状态说明**：

| 状态 | 功能 |
|------|------|
| Test-Logic-Reset | 复位 TAP 状态机，通电后或 TRST 拉低后进入 |
| Run-Test/Idle | 空闲状态，等待下一条指令 |
| Select-DR-Scan | 选择进入数据寄存器扫描路径 |
| Select-IR-Scan | 选择进入指令寄存器扫描路径 |
| Capture-DR / Capture-IR | 捕获数据/指令寄存器的当前值 |
| Shift-DR / Shift-IR | 串行移入/移出数据/指令位 |
| Update-DR / Update-IR | 将移位后的值锁存到实际寄存器 |

### 2.2 JTAG 指令与 IDCODE

```
常用 JTAG 指令 (IR 寄存器加载):

| 指令 | 功能 |
|------|------|
| IDCODE    | 读取芯片 ID（制造商、部件号、版本） |
| BYPASS    | 旁路当前 TAP，缩短扫描链 |
| SAMPLE/PRELOAD | 采样/预加载 boundary scan 寄存器 |
| EXTEST    | 外部测试，驱动芯片引脚 |
| INTEST    | 内部测试 |
| CLAMP     | 固定引脚状态 |
| HIGHZ     | 引脚高阻态 |
| ARM 专用 | ARM 使用 vendor-specific 指令做调试访问 |

IDCODE 寄存器格式 (32-bit):
+----------+-----------------+------------------+------+
| Version  | Part Number     | Manufacturer ID  |  1   |
| [31:28]  | [27:12]         | [11:1]           | [0]  |
+----------+-----------------+------------------+------+
```

### 2.3 SWD (Serial Wire Debug)

```
SWD 是 ARM 定义的 2 线调试协议，替代 JTAG 节省引脚：

信号:
├── SWDIO  — 双向数据线 (与 TMS 复用)
├── SWCLK  — 时钟线 (与 TCK 复用)
└── 可选 SWO — 串行输出 (trace / printf)

SWD 数据包结构:
+---------+--------+---------+---------+--------+
| Start   | APnDP  | RnW     | Addr[2:3]| Parity |
| (1 bit) | (1 bit)| (1 bit) | (2 bits) | (1 bit)|
+---------+--------+---------+---------+--------+
| 1       | AP/DP  | 读/写   | 寄存器地址 | 奇偶校验 |

SWD 事务流程 (写操作):
  主机发送 8-bit 请求包
  → 翻转数据线 (turnaround, 1 bit)
  → 主机发送 32-bit 数据 + 1-bit 校验
  → 目标响应 ACK (3 bits: OK/WAIT/FAULT)

DP (Debug Port) 寄存器:
├── DPIDR   — Debug Port ID
├── ABORT   — 中止寄存器
├── CTRL/STAT — 控制和状态 (使能调试、上电域)
├── SELECT  — 选择目标 AP 和 bank
└── RDBUFF  — 读缓冲 (上上次读取结果)

AP (Access Port) 寄存器 (以 MEM-AP 为例):
├── CSW     — 控制/状态字 (访问大小、地址自增)
├── TAR     — 传输地址寄存器 (目标内存地址)
├── DRW     — 数据读写寄存器
├── BASE    — ROM table 基地址
└── IDR     — AP ID 寄存器
```

### 2.4 CoreSight 调试架构

```
ARM CoreSight 调试组件互联:

                        +----------------+
                        |  CPU Core      |
                        |  (Cortex-A/M)  |
                        +-------+--------+
                                |
                    +-----------+-----------+
                    | Debug & Trace 逻辑     |
                    +-----------+-----------+
                                |
                 +--------------+--------------+
                 |                             |
          +------+------+              +-------+------+
          | ETM / PTM   |              | ITM / DWT    |
          | (指令追踪)   |              | (软件/数据追踪)|
          +------+------+              +-------+------+
                 |                             |
                 +------+  ATB 总线  +---------+
                        |             |
                 +------+------+      |
                 | Funnel     |<-----+
                 | (汇聚)      |
                 +------+------+
                        |
                 +------+------+
                 | Replicator  |  (复制到多个 sink)
                 +------+------+
                        |
         +--------------+--------------+
         |                             |
  +------+------+              +-------+------+
  | TPIU        |              | ETB / ETF    |
  | (trace port |              | (片上缓冲区)  |
  |  输出引脚)  |              +-------+------+
  +------+------+                      |
         |                     +-------+------+
         |                     | ETR          |
         v                     | (写入内存)    |
  Trace Port (外部探头)        +--------------+

ROM Table 遍历:
  从 AP 的 BASE 寄存器读取 ROM table
  → 遍历每个 component
  → 匹配 Component ID / Peripheral ID
  → 识别组件类型 (ETM/ITM/TPIU/...)
```

---

## 三、TRACE32 架构

### 3.1 系统组成

```
TRACE32 完整系统:

+---------------------+
|  TRACE32 软件       |
|  (PowerView GUI)    |
|  + PRACTICE 脚本    |
|  + Python API       |
|  + FLASH 编程       |
|  + Trace 分析       |
+----------+----------+
           | USB/Ethernet
+----------+----------+
|  调试硬件            |
|  (PowerDebug 模块)   |
|  (PowerTrace 模块)   |
|  (CombiProbe 等)     |
+----------+----------+
           | JTAG/SWD/DAP
+----------+----------+
|  目标系统            |
|  (SoC + JTAG 接口)   |
+---------------------+
```

### 3.2 TRACE32 命令层级

```
命令分类:

1. SYStem 类 — 系统控制和配置
   SYStem.Mode        (调试模式: Attach/Up/Down/StandBy)
   SYStem.CPU         (选择 CPU 类型)
   SYStem.JtagClock   (JTAG 时钟)
   SYStem.Option.*    (调试选项)
   SYStem.Up          (上电/初始化调试)
   SYStem.Down        (关闭调试)
   SYStem.Attach      (连接已运行的目标)

2. Data 类 — 数据访问
   Data.dump          (内存转储)
   Data.Set           (设置内存/寄存器值)
   Data.Load.*        (加载文件)
   Data.Save.*        (保存文件)

3. Register 类 — 寄存器操作
   Register.dump      (寄存器查看)
   Register.Set       (寄存器设置)
   Register.view      (寄存器窗口)

4. Break 类 — 断点
   Break.Set          (软件/硬件断点)
   Break.Delete       (删除断点)
   Break.OnChip       (片上断点)

5. Var 类 — 符号变量 (高级语言调试)
   Var.Watch          (监视变量)
   Var.View           (变量查看)
   Var.AddWatch       (添加监视)

6. MMU 类 — 内存管理单元
   MMU.SCAN           (扫描页表)
   MMU.List           (列出页表项)
   MMU.DUMP           (页表转储)

7. FLASH 类 — Flash 编程
   FLASH.ReProgram    (编程 Flash)
   FLASH.Erase        (擦除 Flash)
   FLASH.AUTO         (自动 Flash 编程)

8. TASK 类 — OS 感知
   TASK.List          (列出任务/线程)
   TASK.Display       (显示任务信息)

9. Trace 类 — 追踪
   Trace.METHOD       (追踪方法)
   Trace.AUTOConfigure
   Trace.STATistic    (追踪统计)
   Trace.List         (追踪列表)
```

### 3.3 调试模式 (SYStem.Mode)

| 模式 | 说明 | 使用场景 |
|------|------|---------|
| Attach | 连接已运行的目标，不复位 | 调试运行中的系统，抓取现场 |
| Up | 上电并初始化调试接口 | 从复位状态开始调试 |
| Down | 断开调试连接 | 释放目标，正常运行 |
| StandBy | 待机模式，保持调试连接 | 低功耗模式调试 |
| NoDebug | 仅通过 JTAG 做 boundary scan | 无内核调试能力时 |

---

