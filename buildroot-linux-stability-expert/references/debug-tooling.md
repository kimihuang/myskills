# 调试工具速查

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

## 十、调试工具速查

### 10.1 内核调试

| 工具 | 用途 | Buildroot 包 | 常用命令 |
|------|------|-------------|----------|
| `crash` | vmcore 分析 | `BR2_PACKAGE_CRASH=y` | `bt`, `ps`, `kmem -i`, `struct`, `dis` |
| `GDB` | 远程调试 | `BR2_PACKAGE_GDB=y` | `gdb vmlinux`, `target remote :1234` |
| `ftrace` | 函数追踪 | 内核内置 | `trace-cmd record -p function` |
| `trace-cmd` | ftrace 前端 | `BR2_PACKAGE_TRACE_CMD=y` | `trace-cmd record/report` |
| `perf` | 性能分析 | `BR2_PACKAGE_PERF=y` | `perf record -g`, `perf report` |
| `kmemleak` | 内存泄漏 | 内核内置 | `echo scan > /sys/kernel/debug/kmemleak` |
| `pstore` | 崩溃日志持久化 | 内核内置 | `/sys/fs/pstore/` |
| `sysrq` | 紧急调试 | 内核内置 | `echo t > /proc/sysrq-trigger` |

### 10.2 用户态调试

| 工具 | 用途 | Buildroot 包 |
|------|------|-------------|
| `strace` | 系统调用追踪 | `BR2_PACKAGE_STRACE=y` |
| `ltrace` | 库函数追踪 | `BR2_PACKAGE_LTRACE=y` |
| `gdbserver` | 远程 GDB | `BR2_PACKAGE_GDB_SERVER=y` |
| `valgrind` | 内存检测 | `BR2_PACKAGE_VALGRIND=y` |
| `latencytop` | 调度延迟 | `BR2_PACKAGE_LATENCYTOP=y` |
| `iostat` | I/O 统计 | `BR2_PACKAGE_SYSSTAT=y` |
| `netstat` | 网络统计 | `BR2_PACKAGE_NET_TOOLS=y` |

### 10.3 SysRq 快捷键

```bash
# 通过 /proc 接口（串口不可用时）
echo <key> > /proc/sysrq-trigger

# 常用键
# m — 内存信息
# t — 所有任务堆栈
# w — 被阻塞的任务
# c — 触发 crash（测试 kdump）
# b — 立即重启
# o — 立即关机
# s — 同步磁盘
# u — 重新挂载为只读
# p — 打印当前寄存器和堆栈
# l — 打印所有 CPU 堆栈
# f — 调用 oom_kill
# q — 打印所有 CPU 的定时器和时钟
```

### 10.4 GDB 远程调试内核

```bash
# 目标板（通过 KGDB 串口）
# 启动参数添加 kgdboc=ttyS0,115200 kgdbwait
# 或运行时
echo ttyS0 > /sys/module/kgdboc/parameters/kgdboc
echo g > /proc/sysrq-trigger   # 进入 KGDB

# 开发主机
aarch64-linux-gnu-gdb output/build/linux-custom/vmlinux
(gdb) target remote /dev/ttyUSB0
(gdb) bt
(gdb) continue
```

### 10.5 eBPF/bcc 工具

```bash
# Buildroot 启用
BR2_PACKAGE_BCC=y
BR2_PACKAGE_BPF_TOOLS=y

# 常用工具
offcputime.py     # 离 CPU 时间分析（阻塞分析）
memleak.py        # 内存泄漏检测
slabratetop.py    # slab 分配速率
biosnoop.py       # 块 I/O 追踪
execsnoop.py      # 进程执行追踪
killsnoop.py      # kill 信号追踪
```
