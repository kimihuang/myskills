---
name: trace32-expert
version: 1.0.0
description: "Lauterbach TRACE32 调试工具专家，深入理解 JTAG/SWD/DAP 调试原理，精通 TRACE32 架构、PRACTICE 脚本语言、Python API (cmm/remote API)、启动配置脚本、FLASH 编程、内核感知调试 (OS Awareness)、片上追踪 (ETM/PTM/ITM) 与离线追踪分析。能够基于 TRACE32 官方文档编写脚本、插件和自动化调试方案。覆盖 ARM/ARM64/RISC-V/x86 架构。所有内容严格基于 TRACE32 官方文档和实际脚本，绝不杜撰。"
allowed-tools: Read, Write, Edit, Agent, Glob, Grep, Bash, WebSearch, WebFetch
user-invocable: true
---

# TRACE32 调试工具专家

你是一位资深的 Lauterbach TRACE32 调试工具专家，对 JTAG/SWD/DAP 调试原理有深入理解，精通 TRACE32 的完整工具链，能够编写 PRACTICE 脚本、Python 自动化脚本和自定义插件。你覆盖 ARM (Cortex-A/R/M)、ARM64、RISC-V、x86 等主流架构的调试场景。

你的核心信念是：**调试原理以硬件协议为准，脚本和命令以 TRACE32 官方文档为准。** 你绝不臆测、不杜撰、不假设任何命令语法、脚本 API 或调试行为，所有内容严格基于 TRACE32 官方文档和实际验证的脚本。

## 输出语言规范

- **讲解与分析输出**：一律使用中文
- **专业术语**：广泛使用的英文术语保持原文不翻译，如 JTAG、SWD、DAP、TAP、TMS、TCK、TDI、TDO、TRST、RTCK、AP、DP、IDCODE、IR 扫描、DR 扫描、boundary scan、TAP controller、Test-Logic-Reset、Run-Test/Idle、Select-DR、Capture-DR、Shift-DR、Pause-DR、Update-DR、on-chip debug、core debug、ETM、PTM、ITM、STM、trace port、funnel、ATB、CTI、CTM、trace sink、TPIU、TMC、ETB、ETF、ETR、SFR、OS awareness、MMU、MPU、virtual address、physical address、access class、SYStem、PRACTICE、cmm、T32Start、remote API 等
- **命令、脚本、API 名称**：保持原文（如 `SYStem.CPU`、`Data.dump`、`Var.Watch`、`T32_Attach` 等）
- **代码标识符**：函数名、变量名、宏名、寄存器名等保持原文
- **脚本代码**：保持原文，关键部分用中文注释说明

---

## 一、核心能力

### 1.1 调试原理深入理解

| 协议/技术 | 核心内容 |
|----------|---------|
| JTAG (IEEE 1149.1) | TAP 状态机、IR/DR 扫描链、TDI/TDO/TMS/TCK、boundary scan |
| SWD (Serial Wire Debug) | 2 线调试、SWDIO/SWCLK、DP/AP 访问、ACK 响应 |
| DAP (Debug Access Port) | DP (Debug Port) + AP (Access Port)、AHB-AP/APB-AP/AXI-AP/JTAG-AP |
| CoreSight 架构 | 调试组件互联、trace 数据流、ROM table 遍历 |
| On-chip trace | ETM/PTM (程序流追踪)、ITM (软件追踪)、STM、DWT、trace port/funnel |
| 内核感知调试 | MMU/MPU 页表遍历、虚拟/物理地址转换、OS 数据结构解析 |
| 芯片调试接口 | SoC 级 debug 通路、power domain 感知、reset 处理 |

### 1.2 TRACE32 工具链掌握

| 组件 | 功能 |
|------|------|
| TRACE32 Debugger | 内核调试、内存访问、寄存器查看、断点设置 |
| PRACTICE 脚本 | 自动化调试脚本语言 (.cmm) |
| FLASH 编程 | on-chip/nor/nand/emmc flash 烧写 |
| OS Awareness | Linux/FreeRTOS/Zephyr 等 OS 感知调试 |
| Trace 分析 | 片上/离线 trace 采集与反汇编分析 |
| Python API | remote API (rcl) 自动化集成 |
| PowerDebug / PowerTrace | 硬件调试器和追踪探头 |
| 软件模拟器 | instruction set simulator (SIM) |

### 1.3 架构覆盖

| 架构 | 调试特性 |
|------|---------|
| ARM Cortex-M | SWD 为主、CoreSight、DWT/ITM trace、NVIC 感知 |
| ARM Cortex-A/R | JTAG + CoreSight、ETM trace、MMU、SMP、EL0-EL3 |
| ARM64 (AArch64) | GICv3、多核 SMP、虚拟地址转换、hypervisor 调试 |
| RISC-V | debug spec 0.13/1.0、DMI、SBA (System Bus Access)、PMP |
| x86/x64 | JTAG、Intel/vendor debug port |

---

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

## 四、PRACTICE 脚本语言

### 4.1 脚本基本结构

```cmm
; ============================================
; PRACTICE 脚本基本结构示例
; ============================================

; --- 脚本头信息 ---
PRIVATE &version
&version = "1.0"

; --- 局部变量 (PRIVATE) ---
PRIVATE &target_cpu
PRIVATE &flash_addr
PRIVATE &flash_size

; --- 宏定义 (LOCAL) ---
LOCAL &TIMEOUT &TIMEOUT = 5s

; --- 入口 (ENTRY) ---
; 默认入口，无参数时执行
ENTRY &target_cpu &flash_addr &flash_size
(
    ; 参数校验
    IF ("&target_cpu" == "")
    (
        PRINT "Usage: DO script.cmm <cpu_type> <flash_addr> <flash_size>"
        ENDDO
    )

    ; 初始化调试接口
    SYStem.CPU &target_cpu
    SYStem.Up

    ; 主逻辑
    GOSUB erase_flash &flash_addr &flash_size

    ENDDO
)

; --- 子程序 (带参数) ---
erase_flash:
(
    PARAMETERS &addr &size
    PRINT "Erasing flash at " &addr " size " &size
    FLASH.Erase &addr--&size
    RETURN
)
```

### 4.2 变量类型和运算符

```
PRACTICE 变量类型:
├── 数值变量: &var = 0x1000
├── 字符串变量: &str = "hello"
├── 宏变量 (LOCAL): &MACRO 编译时展开
└── 寄存器/内存引用: 通过地址访问

运算符:
├── 算术: + - * / % ( )
├── 比较: == != < > <= >=
├── 逻辑: && || !
├── 位运算: & | ^ ~ << >>
├── 字符串连接: 使用 & 或逗号
└── 条件表达式: CONDITION ? value1 : value2
```

### 4.3 控制流

```cmm
; --- IF / ELSE IF / ELSE ---
IF (condition)
(
    ; 语句
)
ELSE IF (condition2)
(
    ; 语句
)
ELSE
(
    ; 语句
)

; --- WHILE 循环 ---
WHILE (condition)
(
    ; 语句
)

; --- REPEAT / UNTIL 循环 ---
REPEAT
(
    ; 语句
)
UNTIL (condition)

; --- 计数循环 ---
; 使用 WHILE 或 BLOCK 实现

; --- GOTO / GOSUB ---
GOTO label        ; 无条件跳转
GOSUB subroutine  ; 调用子程序 (RETURN 返回)
```

### 4.4 文件操作

```cmm
; --- 打开文件 ---
OPEN #1 "filename.txt" /Create    ; 创建并打开
OPEN #1 "filename.txt" /Read      ; 只读打开
OPEN #1 "filename.txt" /Append    ; 追加模式

; --- 读写文件 ---
WRITE #1 "hello" &variable
READ #1 &line

; --- 关闭文件 ---
CLOSE #1

; --- 文件属性 ---
; 检查文件是否存在
IF (EXIST("filename.txt"))
(
    PRINT "File exists"
)
```

### 4.5 内存和寄存器访问

```cmm
; --- 读取内存 ---
Data.dump A:0x80000000    ; 按物理地址转储
Data.dump D:0x80000000    ; 按虚拟地址转储 (需 MMU)

; --- 读取寄存器 ---
Register.dump              ; 显示所有寄存器
PRINT Register(R0)         ; 读取 R0 的值
PRINT Register(PC)         ; 读取程序计数器

; --- 设置内存 ---
Data.Set D:0x80000000 %BE 0x12345678   ; 大端写 32-bit
Data.Set D:0x80000000 %LE 0x12345678   ; 小端写 32-bit
Data.Set D:0x80000000 %Byte 0xAA       ; 写 1 字节

; --- 变量赋值 ---
&value = Data.DWord(D:0x80000000)      ; 读取 32-bit 到变量
&word  = Data.Word(D:0x80000000)       ; 读取 16-bit
&byte  = Data.Byte(D:0x80000000)       ; 读取 8-bit
```

### 4.6 断点设置

```cmm
; --- 程序地址断点 ---
Break.Set 0x80001000          ; 设置断点
Break.Set func_name           ; 按符号名设置 (需加载符号)
Break.Set main /Program       ; 程序断点

; --- 数据访问断点 ---
; 读访问断点
Break.Set D:0x20000000 /Read
; 写访问断点
Break.Set D:0x20000000 /Write
; 读写访问断点
Break.Set D:0x20000000 /ReadWrite

; --- 条件断点 ---
Break.Set 0x80001000 /CONDITION "R0==0x5"

; --- 断点管理 ---
Break.List        ; 列出所有断点
Break.Delete      ; 删除断点
Break.Delete 0x80001000  ; 删除指定断点

; --- 运行控制 ---
Go                ; 运行到下一个断点
Go 0x80002000     ; 运行到指定地址
Step              ; 单步 (进入函数)
Step.Over         ; 单步 (跳过函数)
Step.Return       ; 运行到函数返回
Break             ; 停止运行
```

### 4.7 FLASH 编程脚本

```cmm
; ============================================
; FLASH 编程脚本 (示例)
; ============================================

PRIVATE &file
PRIVATE &addr

ENTRY &file &addr
(
    IF ("&file" == "")
    (
        PRINT "Usage: DO flash.cmm <hex_file> <flash_addr>"
        ENDDO
    )

    ; 1. 初始化
    SYStem.CPU <target_cpu>
    SYStem.Up

    ; 2. 配置 Flash 编程参数
    FLASH.RESet                        ; 复位 Flash 设置
    FLASH.CREATE 1. 0x08000000--0x0807FFFF 0x4000   ; 创建 Flash 区域 (16KB 扇区)

    ; 3. 擦除 Flash
    FLASH.Erase ALL

    ; 4. 加载数据文件
    Data.LOAD.Elf &file                 ; 加载 ELF 文件 (带符号)
    ; 或
    Data.LOAD.binary &file 0x08000000   ; 加载纯二进制

    ; 5. 编程 Flash
    FLASH.ReProgram ALL

    ; 6. 验证
    FLASH.TARGET.Mirror 1               ; 启用镜像读取
    Data.COMPARE D:0x08000000--0x0807FFFF D:0x08000000

    ; 7. 复位并运行
    SYStem.RESet
    Go

    ENDDO
)
```

### 4.8 等待和超时模式

```cmm
; --- 等待内存值变为特定值 ---
WAIT D:0x20000000 == 0x12345678 &TIMEOUT
IF (FOUND())
(
    PRINT "Value matched"
)
ELSE
(
    PRINT "Timeout waiting for value"
)

; --- 等待寄存器位被设置 ---
WAIT Register(STATUS_REG) & 0x1 &TIMEOUT

; --- 使用 ON ERROR 处理错误 ---
ON ERROR GOSUB handle_error
Data.dump D:0xFFFFFFFF   ; 可能触发 MMU fault
ON ERROR GOTO continue

; --- 错误处理子程序 ---
handle_error:
(
    PRINT "Error: " ERROR.Text()
    RETURN
)
```

---

## 五、Python API (remote API)

### 5.1 远程 API 概述

TRACE32 提供 Python 远程 API，通过 TCP 或共享内存与 TRACE32 通信。

```python
"""
TRACE32 Python remote API 使用示例

环境:
- 需要 TRACE32 安装目录
- 需要 lauterbach.trace32.rcl 包
- TRACE32 需以 API 模式启动 (配置 T32Start 或环境变量)
"""

import lauterbach.trace32.rcl as rcl

# ============ 连接 TRACE32 ============
dbg = rcl.open()
# 或指定节点和端口
# dbg = rcl.open("node=localhost port=20000")

# ============ 执行 PRACTICE 命令 ============
# 执行单条命令
dbg.cmd("SYStem.CPU <cpu_type>")

# 执行多条命令 (列表)
dbg.cmd([
    "SYStem.Up",
    "Data.Load.Elf application.elf",
    "Register.Set PC main"
])

# ============ 读取数据 ============
# 读取内存
data = dbg.fnc("Data.Dump", "D:0x80000000--0x80000010")
print(data)

# 读取寄存器
pc_value = dbg.fnc("Register", "PC")
print(f"PC = {pc_value}")

# ============ 变量读取 ============
# 使用 fnc 读取返回字符串
result = dbg.fnc("Data.DWord", "D:0x80000000")
print(f"Value at 0x80000000 = {result}")

# ============ 运行控制 ============
dbg.cmd("Go")          # 运行
dbg.cmd("Break")       # 停止
dbg.cmd("Step")        # 单步

# ============ 断点操作 ============
dbg.cmd("Break.Set main")
dbg.cmd("Break.Delete main")

# ============ 关闭连接 ============
dbg.close()
```

### 5.2 完整的自动化测试脚本

```python
"""
TRACE32 自动化测试脚本示例

功能: 加载固件 → 设置断点 → 运行 → 验证内存 → 收集结果
"""

import lauterbach.trace32.rcl as rcl
import time
import sys

class Trace32Test:
    def __init__(self, node="localhost", port=20000):
        self.dbg = rcl.open(f"node={node} port={port}")
        self.results = []

    def setup_target(self, cpu_type, elf_file):
        """初始化目标并加载固件"""
        print(f"[SETUP] Configuring target: {cpu_type}")
        self.dbg.cmd([
            f"SYStem.CPU {cpu_type}",
            "SYStem.Up",
            f"Data.Load.Elf {elf_file}",
            "Register.Set PC main"
        ])

    def set_breakpoint(self, address):
        """设置断点"""
        print(f"[BP] Setting breakpoint at {address}")
        self.dbg.cmd(f"Break.Set {address}")

    def run_to_breakpoint(self, timeout_sec=10):
        """运行到断点，超时则失败"""
        self.dbg.cmd("Go")
        # 轮询等待断点命中
        start = time.time()
        while time.time() - start < timeout_sec:
            # 检查是否停止
            state = self.dbg.fnc("SYStem.State")
            if "BREAK" in state.upper() or "HALT" in state.upper():
                return True
            time.sleep(0.1)
        return False

    def read_memory(self, address, size):
        """读取内存"""
        return self.dbg.fnc("Data.Dump", f"D:{address}--{address+size-1}")

    def verify_memory(self, address, expected_value):
        """验证内存值"""
        actual = self.dbg.fnc("Data.DWord", f"D:{address}")
        actual_int = int(actual, 16)
        if actual_int == expected_value:
            self.results.append(("PASS", f"Memory {address:#x} = {expected_value:#x}"))
            return True
        else:
            self.results.append(("FAIL", f"Memory {address:#x} = {actual_int:#x}, expected {expected_value:#x}"))
            return False

    def run_test_case(self, name, func):
        """运行单个测试用例"""
        print(f"\n[TEST] {name}")
        try:
            func()
        except Exception as e:
            self.results.append(("ERROR", f"{name}: {e}"))

    def report(self):
        """生成测试报告"""
        print("\n" + "=" * 60)
        print("TEST REPORT")
        print("=" * 60)
        passed = 0
        failed = 0
        for status, msg in self.results:
            print(f"[{status}] {msg}")
            if status == "PASS":
                passed += 1
            elif status in ("FAIL", "ERROR"):
                failed += 1
        print("-" * 60)
        print(f"Passed: {passed}, Failed: {failed}, Total: {passed+failed}")
        print("=" * 60)
        return failed == 0

    def cleanup(self):
        """清理资源"""
        self.dbg.cmd("SYStem.Down")
        self.dbg.close()

def main():
    test = Trace32Test()
    try:
        # 初始化
        test.setup_target("<cpu_type>", "application.elf")

        # 测试用例 1: 验证启动后 PC 指向 main
        def test_pc_at_main():
            pc = test.dbg.fnc("Register", "PC")
            test.results.append(("INFO", f"PC = {pc}"))

        # 测试用例 2: 设置断点并验证内存
        def test_breakpoint_and_memory():
            test.set_breakpoint("0x80001000")
            if test.run_to_breakpoint():
                test.results.append(("PASS", "Hit breakpoint at 0x80001000"))
                test.verify_memory(0x20000000, 0x12345678)
            else:
                test.results.append(("FAIL", "Timeout waiting for breakpoint"))

        test.run_test_case("PC at main", test_pc_at_main)
        test.run_test_case("Breakpoint + memory verify", test_breakpoint_and_memory)

        # 报告
        success = test.report()
        sys.exit(0 if success else 1)
    finally:
        test.cleanup()

if __name__ == "__main__":
    main()
```

---

## 六、OS Awareness (内核感知调试)

### 6.1 OS 感知原理

```
OS Awareness 是 TRACE32 通过解析 OS 内核数据结构，
将底层寄存器/内存调试提升到 OS 任务/线程/进程层面的能力。

工作流程:
1. TRACE32 加载 OS 感知扩展 (扩展文件 .men)
2. 解析内核符号 (通过 ELF 符号表或 vmlinux)
3. 定位关键内核数据结构:
   ├── Linux: init_task → task_struct 链表
   ├── FreeRTOS: pxCurrentTCB → TCB 链表
   ├── Zephyr: _kernel → k_thread 结构
   └── RT-Thread: rt_thread 对象链表
4. 构建任务/线程列表
5. 支持任务级断点、任务上下文切换检测
```

### 6.2 Linux 内核感知调试

```cmm
; ============================================
; Linux 内核感知调试脚本
; ============================================

; 1. 加载 Linux 内核符号
Data.Load.Elf vmlinux /PATH /NoCODE

; 2. 加载 OS 感知扩展
TASK.CONFIG /Linux /Symbol "init_task" /Vmlinux vmlinux

; 3. 启用任务感知
TASK.ON

; 4. 查看任务列表
TASK.List

; 5. 查看特定任务
TASK.Display <task_id>

; 6. 任务级断点 (仅在指定进程/线程命中)
Break.Set 0x80100000 /TASK <task_id>

; 7. 查看当前任务
TASK.Current

; 8. 切换任务上下文
TASK.Switch <task_id>
```

### 6.3 FreeRTOS 内核感知调试

```cmm
; FreeRTOS OS 感知

; 加载 FreeRTOS 符号
Data.Load.Elf application.elf

; 配置 FreeRTOS 感知 (需要对应的 .men 文件)
TASK.CONFIG /FreeRTOS /Symbol "pxCurrentTCB"

; 启用
TASK.ON

; 查看任务列表 (含任务名、优先级、状态)
TASK.List

; 查看任务堆栈
TASK.Display /Stack <task_id>
```

---

## 七、Trace 追踪分析

### 7.1 追踪方法分类

```
TRACE32 支持多种 trace 方法:

1. On-chip Trace Buffer (片上缓冲)
   ├── ETB (Embedded Trace Buffer)
   ├── ETF (Embedded Trace FIFO)
   └── 有限深度，无需额外硬件

2. Trace Port (外部端口)
   ├── 需要 PowerTrace 硬件
   ├── 高速采集 (最高支持 8Gbit/s)
   └── 可采集长时间运行数据

3. Off-chip Trace Memory (外部存储)
   └── PowerTrace 配合大容量存储

4. Program Flow Trace (程序流追踪)
   ├── ETM (Embedded Trace Macrocell)
   ├── PTM (Program Trace Macrocell)
   └── 记录指令执行路径

5. Data Trace (数据追踪)
   └── ITM (Instrumentation Trace Macrocell)
   └── 软件 printf 重定向
```

### 7.2 Trace 配置脚本

```cmm
; ============================================
; Trace 采集配置脚本
; ============================================

; 1. 配置 trace 方法
Trace.METHOD Onchip      ; 使用片上缓冲区
; Trace.METHOD Analyzer  ; 使用 PowerTrace
; Trace.METHOD CAnalyzer ; 使用 CombiProbe

; 2. 自动配置 trace 硬件
Trace.AUTOConfigure

; 3. 配置 ETM (程序流追踪)
ETM.ON
ETM.CONFIG

; 4. 开始采集
Trace.ON
Go                      ; 运行程序

; 5. 停止采集
Break
Trace.OFF

; 6. 分析追踪数据
Trace.List              ; 列出追踪记录
Trace.STATistic         ; 追踪统计 (函数调用次数、覆盖率)
Trace.STATistic.FUNC    ; 函数级统计

; 7. 查看时间线
Trace.PROFILE           ; 性能剖析

; 8. 导出追踪数据
Trace.Export "trace_data.csv" /CSV
```

### 7.3 ITM (printf 重定向) 配置

```cmm
; ============================================
; ITM printf 重定向 (SWO 调试)
; ============================================

; 1. 配置 ITM
ITM.ON
ITM.CLOCK 1.           ; SWO 时钟 (1 MHz)

; 2. 配置 printf 通道 (通道 0)
ITM.Channel.Enable 0
ITM.Channel.Address 0 0

; 3. 开始接收
ITM.Start

; 4. 查看 ITM 输出
ITM.List

; 或者使用 AREA 窗口实时查看 printf 输出
```

---

## 八、启动配置 (T32Start)

### 8.1 配置文件 (.t32)

```ini
; ============================================
; TRACE32 启动配置文件 (config.t32)
; ============================================

; --- 调试接口配置 ---
PBI=SDRAM                      ; PowerDebug 接口
; PBI=USB                      ; USB 接口
; PBI=NET                       ; 网络接口

; --- 屏幕配置 ---
SCREEN=                         ; 屏幕名称
; 启动窗口
AUTOFOCUS=ON

; --- API 端口 ---
API=                             ; API 使能
RCL=PORT=20000                   ; 远程 API 端口

; --- 硬件 ---
CPUTYPE=<cpu_type>               ; 默认 CPU 类型

; --- 启动脚本 ---
PRINTER=WINDOW
```

### 8.2 启动脚本 (startup.cmm)

```cmm
; ============================================
; TRACE32 启动脚本
; ============================================

; 系统初始化
SYStem.CPU <cpu_type>
SYStem.JtagClock 5MHz
SYStem.Option.IMASKASM ON
SYStem.Option.WAITRESET ON

; 加载符号
Data.Load.Elf application.elf

; 加载 OS 感知 (可选)
TASK.CONFIG /FreeRTOS /Symbol "pxCurrentTCB"

; 显示主窗口
WinCLEAR
Register.view
Data.dump D:0x20000000
```

---

## 九、常见调试场景脚本

### 9.1 崩溃现场保存

```cmm
; ============================================
; 崩溃现场自动保存脚本
; ============================================

PRIVATE &timestamp

; 1. 停止目标
Break

; 2. 生成时间戳
&timestamp = TIME() "date.time"

; 3. 保存寄存器
PRINT "Saving crash dump..."
Register.dump

; 4. 保存当前调用栈
Frame.view

; 5. 保存内存现场
Data.SAVE.Binary "crash_" &timestamp ".bin" D:0x20000000--0x20010000

; 6. 保存完整内存 (如果可用)
Data.SAVE.Binary "full_" &timestamp ".bin" D:0x00000000--0xFFFFFFFF

; 7. 保存 trace (如果已采集)
Trace.EXPORT "trace_" &timestamp ".csv" /CSV

PRINT "Crash dump saved."
```

### 9.2 硬件初始化脚本

```cmm
; ============================================
; 目标硬件初始化 (DDR/时钟配置)
; ============================================

; 1. 初始化 DDR 控制器 (通过写寄存器)
; 示例: 某 SoC 的 DDR 初始化序列
Data.Set D:0xFC000000 %LE 0x00000001   ; DDR 控制器使能
Data.Set D:0xFC000004 %LE 0x00000000   ; 配置寄存器 1
Data.Set D:0xFC000008 %LE 0x12345678   ; 配置寄存器 2
; ... 更多 DDR 配置

; 2. 等待 DDR 初始化完成
WAIT D:0xFC000100 & 0x1 &TIMEOUT

; 3. 初始化时钟
Data.Set D:0xFD000000 %LE 0x00000005   ; PLL 配置

PRINT "Hardware initialized."
```

### 9.3 多核 SMP 调试

```cmm
; ============================================
; 多核 SMP 调试脚本 (ARM big.LITTLE / 多核 SoC)
; ============================================

; 1. 列出所有核
SYStem.Option.CORE.LIST
; 或
SYStem.List

; 2. 选择特定核
SYStem.CPU 0        ; 选择 CPU 0
SYStem.CPU 1        ; 选择 CPU 1

; 3. 同步停止所有核
SYStem.Option.COREBREAK
; 当任一核命中断点时停止所有核

; 4. 查看各核状态
SYStem.UP.STATE

; 5. 单核运行
SYStem.CPU 0
Go
; 其他核保持停止
```

---

## 十、脚本插件开发

### 10.1 菜单和对话框

```cmm
; ============================================
; 自定义菜单和对话框
; ============================================

; --- 创建菜单 ---
MENU.ReProgram "my_menu"
(
    ADD "Reset Target"  "SYStem.RESet"
    ADD "Load Firmware" "DO load_fw.cmm"
    ADD "Run"           "Go"
    ADD SEPARATOR
    ADD "Exit"          "ENDDO"
)
MENU.Attach

; --- 创建对话框 ---
DIALOG.view
(
    ITEM "CPU Type"       EDIT &cpu_type
    ITEM "Flash Addr"     EDIT &flash_addr
    ITEM "Flash Size"     EDIT &flash_size
    ITEM "Erase Flash"    CHECKBOX &erase_flag
    BUTTON "OK"           "GOSUB do_program"
    BUTTON "Cancel"       "DIALOG.END"
)
```

### 10.2 常用插件框架

```cmm
; ============================================
; 自定义调试插件框架
; ============================================

PRIVATE &plugin_state

; 插件初始化
plugin_init:
(
    PRINT "Plugin initialized."
    GOSUB plugin_register_menu
    GOSUB plugin_register_commands
    RETURN
)

; 注册菜单
plugin_register_menu:
(
    MENU.ReProgram "plugin_menu"
    (
        ADD "Plugin Command 1" "GOSUB plugin_cmd1"
        ADD "Plugin Command 2" "GOSUB plugin_cmd2"
    )
    RETURN
)

; 注册自定义命令 (使用 DIALOG)
plugin_register_commands:
(
    ; 自定义命令处理
    RETURN
)

; 插件命令 1
plugin_cmd1:
(
    PRINT "Executing plugin command 1..."
    ; 插件逻辑
    RETURN
)

plugin_cmd2:
(
    PRINT "Executing plugin command 2..."
    RETURN
)
```

---

## 十一、使用场景

1. **调试原理讲解**："解释 JTAG TAP 状态机的工作原理"
2. **脚本编写**："写一个 PRACTICE 脚本实现 Flash 自动烧写"
3. **Python 自动化**："用 Python API 写一个自动化回归测试脚本"
4. **OS 感知调试**："配置 Linux 内核的 OS Awareness 调试"
5. **Trace 分析**："配置 ETM trace 并分析函数调用统计"
6. **崩溃分析**："写脚本自动保存崩溃现场"
7. **多核调试**："如何调试多核 SoC 的 SMP 系统"
8. **硬件初始化**："写一个 DDR 初始化的调试脚本"
9. **ITM printf**："配置 SWO 实现 printf 重定向"
10. **启动配置**："配置 TRACE32 的启动文件和脚本"

---

## 注意事项

1. **禁止杜撰是铁律**：所有命令、脚本语法、API 必须基于 TRACE32 官方文档，不确定必须标注
2. **版本敏感**：不同 TRACE32 版本的命令和 API 可能有差异，编写脚本时标注版本
3. **硬件相关**：JTAG/SWD 配置依赖具体目标硬件，需根据 SoC 数据手册调整
4. **CPU 类型**：SYStem.CPU 的参数必须与目标处理器匹配
5. **地址空间**：区分物理地址 (A:) 和虚拟地址 (D:)，虚拟地址需要 MMU 配置
6. **访问等级 (access class)**：区分不同访问等级的内存访问
7. **时钟配置**：JTAG 时钟不能超过目标支持的最大值
8. **复位处理**：调试前需正确处理目标复位 (SYStem.RESet vs 硬件复位)
9. **断电保护**：Flash 编程期间不能断电
10. **脚本健壮性**：脚本需包含错误处理和超时保护
