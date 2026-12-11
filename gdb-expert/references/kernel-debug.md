# GDB 内核调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

### 5.3 KGDB 内核调试

```bash
# 内核配置
CONFIG_KGDB=y
CONFIG_KGDB_SERIAL_CONSOLE=y
CONFIG_KGDB_KDB=y                   # KDB 支持
CONFIG_DEBUG_INFO=y
CONFIG_FRAME_POINTER=y

# 启动参数
kgdboc=ttyS0,115200 kgdbwait        # 启动时等待 KGDB 连接

# 运行时进入 KGDB
echo g > /proc/sysrq-trigger

# 开发主机连接
gdb vmlinux
(gdb) set architecture aarch64
(gdb) target remote /dev/ttyUSB0

# KGDB 常用命令
(gdb) info threads                   # 所有 CPU 的 idle 任务
(gdb) bt                             # 当前 CPU 调用栈
(gdb) ps                             # 进程列表（需内核辅助宏）
```

### 5.4 KDB（内核调试器）

```bash
# 进入 KDB（在目标板串口）
echo g > /proc/sysrq-trigger

# KDB 命令
kdb> help                           # 帮助
kdb> ps                             # 进程列表
kdb> ps A                           # 所有进程
kdb> bt                             # 当前 CPU 堆栈
kdb> btp <pid>                      # 指定进程堆栈
kdb> bta                            # 所有进程堆栈
kdb> md <addr>                      # 内存显示
kdb> mm <addr> <val>                # 内存修改
kdb> rd                             # 寄存器显示
kdb> go                             # 继续执行
kdb> cpu <n>                        # 切换 CPU
kdb> dmesg                          # 内核日志
kdb> lsmod                          # 模块列表
```

## 九、内核调试进阶

### 9.1 内核模块调试

```bash
# 加载模块符号
(gdb) add-symbol-file my_module.ko 0xffffffc00a00000 \
  -s .text 0xffffffc00a00100 \
  -s .data 0xffffffc00a01000 \
  -s .bss  0xffffffc00a02000

# 获取模块加载地址
# 方法 1：目标板执行
cat /proc/modules | grep my_module
# my_module 16384 0 - Live 0xffffffc00a00000 (O)

# 方法 2：在 /sys 中查看
cat /sys/module/my_module/sections/.text
cat /sys/module/my_module/sections/.data
cat /sys/module/my_module/sections/.bss

# 方法 3：GDB 脚本自动加载
# kgdb 加载模块时自动加载符号
set debug-file-directory /path/to/debug/files
```

### 9.2 内核数据结构查看

```bash
# 常用内核结构体
print init_task                      # init 进程 task_struct
print init_task.pid
print init_task.comm

# 遍历进程链表
# 使用 GDB Python 或手动计算 container_of

# 查看当前进程
print *(struct task_struct *)$sp     # 从栈获取

# 查看页表
print *(struct mm_struct *)init_task.mm
print init_task.mm->pgd

# 查看设备树
print *(struct device_node *)0xffffffc00a123456

# 常用内核辅助宏（需定义 GDB 宏）
define container_of
  set $type = $arg0
  set $member = $arg1
  set $ptr = $arg2
  # 计算偏移并转换
end
```

### 9.3 vmcore 分析

```bash
# 使用 crash 工具（更强大）
crash vmlinux vmcore

# 使用 GDB 直接分析 vmcore
gdb vmlinux vmcore
(gdb) bt                              # 崩溃 CPU 堆栈
(gdb) info threads                    # 所有 CPU
(gdb) thread apply all bt             # 所有 CPU 堆栈
(gdb) print panic_msg                 # panic 信息
(gdb) print log_buf                   # 内核日志缓冲区
```

---

