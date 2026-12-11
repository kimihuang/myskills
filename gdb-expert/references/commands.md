# GDB 命令速查

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 一、GDB 基础操作速查

### 1.1 启动与退出

```bash
# 调试本地程序
gdb ./my_app
gdb ./my_app core.dump              # 加载 core dump
gdb ./my_app <pid>                  # attach 到运行中进程

# 交叉调试
aarch64-linux-gnu-gdb ./my_app
arm-none-eabi-gdb ./firmware.elf

# 远程调试
gdb ./my_app
(gdb) target remote 192.168.1.100:1234      # TCP
(gdb) target remote /dev/ttyUSB0             # 串口
(gdb) target remote | adb shell gdbserver ... # ADB 管道

# 退出
(gdb) quit          # 或简写 q
(gdb) detach        # 脱离进程（不终止）
```

### 1.2 执行控制

| 命令 | 缩写 | 用途 |
|------|------|------|
| `run [args]` | `r` | 启动程序 |
| `run < input.txt` | | 重定向输入 |
| `set args arg1 arg2` | | 设置运行参数 |
| `set environment VAR=val` | | 设置环境变量 |
| `attach <pid>` | | 附加到进程 |
| `detach` | | 脱离进程 |
| `continue [N]` | `c` | 继续执行（跳过 N 次断点） |
| `step [N]` | `s` | 单步进入（N 次） |
| `next [N]` | `n` | 单步跳过（N 次） |
| `stepi [N]` | `si` | 汇编级单步进入 |
| `nexti [N]` | `ni` | 汇编级单步跳过 |
| `finish` | `fin` | 执行到当前函数返回 |
| `until [line]` | `u` | 执行到指定行（跳出循环） |
| `advance <loc>` | | 执行到指定位置 |
| `reverse-continue` | | 反向继续（需开启记录） |
| `reverse-step` | | 反向单步 |
| `reverse-next` | | 反向跳过 |
| `set pagination off` | | 关闭分页 |
| `set confirm off` | | 关闭确认提示 |

### 1.3 断点管理

```bash
# 设置断点
break main                          # 函数断点
break file.c:123                    # 行号断点
break file.c:123 if x > 10         # 条件断点
break *0x400800                     # 地址断点
break +3                            # 当前位置往后 3 行

# 临时断点（命中一次后自动删除）
tbreak main

# 硬件断点
hbreak *0x400800                    # 用于 Flash 中的代码

# 观察点
watch global_var                    # 写观察点（变量变化时暂停）
rwatch global_var                   # 读观察点
awatch global_var                   # 读/写观察点

# 观察点表达式
watch *(int*)0x7fff1234             # 监视指定地址
watch my_struct.field               # 监视结构体字段

# 断点操作
info breakpoints                    # 查看所有断点
delete 1                            # 删除断点 1
delete                              # 删除所有断点
enable 1                            # 启用断点 1
disable 1                           # 禁用断点 1
enable once 1                       # 启用一次后自动禁用
enable delete 1                     # 启用一次后自动删除
clear main                          # 清除 main 处的断点
clear file.c:123                    # 清除指定行的断点

# 条件断点
condition 1 x > 10                 # 给断点 1 加条件
condition 1                         # 清除断点 1 的条件

# 忽略断点 N 次
ignore 1 100                        # 忽略断点 1 共 100 次

# 断点命令（命中时自动执行）
commands 1
  printf "x = %d\n", x
  continue
end

# 追踪点（tracepoint，不暂停执行，仅收集数据）
trace file.c:123
actions
  collect x, y, *ptr
end
```

### 1.4 堆栈与帧

```bash
backtrace                            # 或 bt，显示调用栈
backtrace full                       # 或 bt full，显示所有局部变量
backtrace N                          # 只显示顶部 N 帧
backtrace -N                         # 只显示底部 N 帧

frame 3                              # 切换到第 3 帧
frame                                # 显示当前帧信息
up [N]                               # 向上 N 帧（调用者方向）
down [N]                             # 向下 N 帧（被调用者方向）

info frame                           # 当前帧详细信息
info locals                          # 当前帧局部变量
info args                            # 当前帧函数参数
info catch                           # 当前帧异常处理

select-frame 3                       # 切换帧但不打印信息（脚本用）
```

### 1.5 变量与表达式

```bash
# 打印
print x                              # 打印变量
print/x x                            # 十六进制
print/d x                            # 十进制
print/t x                            # 二进制
print/c x                            # 字符
print/s (char*)ptr                   # 字符串
print *ptr                           # 解引用指针
print array[0]@10                    # 打印数组前 10 个元素
print my_struct                      # 打印结构体
print {int}0x12345678                # 将地址当 int 读取

# 格式化打印
printf "x=%d, y=%s\n", x, str       # C 风格格式化

# 内存检查
x/10xw 0x400800                      # 检查内存：10个，十六进制，4字节(word)
x/20i $pc                            # 反汇编 20 条指令
x/s (char*)ptr                       # 打印字符串
x/10hg &float_array                  # 半字(2字节)，十六进制

# x 命令格式：x/NFU addr
# N - 重复次数
# F - 格式：x(十六进制) d(十进制) t(二进制) o(八进制) u(无符号) f(浮点) a(地址) i(指令) c(字符) s(字符串)
# U - 单位：b(1字节) h(2字节) w(4字节) g(8字节)

# 设置变量
set x = 10
set *0x400800 = 0xFF
set {int}0x400800 = 42
set my_struct.field = 3.14

# 便捷变量
set $my_var = x + 1
print $my_var
set $_ = $pc                         # $_ 为 GDB 内部便捷变量

# 历史值
print $                              # 上一次 print 的值
print $$                             # 上上次 print 的值
```

### 1.6 反汇编

```bash
disassemble                          # 当前函数反汇编
disassemble main                     # 指定函数反汇编
disassemble 0x400800,0x400900        # 地址范围反汇编
disassemble /m main                  # 混合源码和汇编
disassemble /r main                  # 显示原始字节

# 指令级单步
stepi                                # 单步一条机器指令（进入）
nexti                                # 单步一条机器指令（跳过）

# 寄存器
info registers                       # 所有寄存器
info registers x0 x1                 # 指定寄存器
info all-registers                   # 包含浮点/向量寄存器
print $pc                            # 程序计数器
print $sp                            # 栈指针
print $lr                            # 链接寄存器（ARM）
set $x0 = 0                          # 修改寄存器
```

---
### 4.3 catch 命令

```bash
catch fork                           # fork 时暂停
catch vfork                          # vfork 时暂停
catch exec                           # exec 时暂停
catch syscall open                   # open 系统调用时暂停
catch syscall write                  # write 系统调用时暂停
catch signal SIGUSR1                 # 指定信号时暂停
catch throw                          # C++ 异常抛出
catch rethrow                        # C++ 异常重新抛出
catch catch                          # C++ 异常捕获
```

---

## 十三、GDB 命令速查表

### 13.1 按场景速查

| 场景 | 命令序列 |
|------|----------|
| 分析 core dump | `gdb app core` → `bt full` → `info threads` → `thread apply all bt` |
| 找死锁 | `thread apply all bt` → 搜索 `__lll_lock_wait`/`pthread_mutex_lock` |
| 找内存越界 | `watch *ptr` 或 `break memcpy` + 条件检查长度 |
| 找空指针 | `print $_siginfo` → 确认 `si_addr` → `frame N` 回溯 |
| 找竞态 | `watch shared_var` + `set scheduler-locking step` |
| 调试子进程 | `set follow-fork-mode child` 或 `catch fork` |
| 调试共享库 | `set solib-search-path` → `sharedlibrary` → `bt` |
| 查看内存内容 | `x/NFU addr`（如 `x/16xw 0x400800`） |
| 反汇编 | `disassemble /m func` 或 `x/20i $pc` |
| 远程调试 | `target remote host:port` + `set sysroot` |
| 内核调试 | `gdb vmlinux` → `target remote /dev/ttyUSB0` → `bt` |

### 13.2 常用 GDB 选项

```bash
gdb -q ./app                        # 安静模式（不显示版本信息）
gdb -tui ./app                       # TUI 文本界面
gdb -d /src/path ./app               # 添加源码搜索路径
gdb -x init.gdb ./app                # 执行初始化脚本
gdb -ex "b main" -ex r ./app         # 命令行指定命令
gdb -batch -ex "bt" ./app core       # 批处理模式
gdb --write ./app                    # 可写模式（修改可执行文件）
gdb --readnow ./app                  # 立即读取完整符号表
```

### 13.3 TUI 模式

```bash
# 进入 TUI
gdb -tui ./app
# 或在 GDB 中
tui enable                            # 启用 TUI
tui disable                           # 禁用 TUI
layout src                            # 源码窗口
layout asm                            # 汇编窗口
layout split                          # 源码+汇编
layout regs                           # 寄存器窗口
focus cmd                             # 焦点切到命令窗口
focus src                             # 焦点切到源码窗口
Ctrl+L                                # 刷新屏幕
Ctrl+X+A                              # 切换 TUI 模式
Ctrl+X+2                              # 双窗口模式
```

---
