# TRACE32 脚本与自动化

> 遵守 SKILL.md 的输出语言规范与注意事项。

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

