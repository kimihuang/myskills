# Core Dump 分析

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 二、Core Dump 分析

### 2.1 Core Dump 配置

```bash
# 启用 core dump
ulimit -c unlimited                  # 当前 shell
echo "ulimit -c unlimited" >> ~/.bashrc  # 永久

# core 文件位置
cat /proc/sys/kernel/core_pattern
# 示例输出：
# /var/core/core.%e.%p.%t         # 程序名.PID.时间戳
# |/usr/sbin/apport %p %s %c %d %P  # 管道到程序
# core                             # 当前目录

# 修改 core_pattern
echo "/var/core/core.%e.%p.%t" > /proc/sys/kernel/core_pattern
# 或 /etc/sysctl.conf
kernel.core_pattern = /var/core/core.%e.%p.%t

# 占位符说明
# %e - 可执行文件名
# %p - PID
# %t - 时间戳（Unix 时间）
# %s - 触发信号
# %u - UID
# %g - GID
# %h - 主机名
# %E - 可执行文件路径（/ 替换为 !）

# 检查进程 core dump 设置
cat /proc/<pid>/limits | grep "core file size"
```

### 2.2 加载与分析 Core Dump

```bash
gdb ./my_app core.1234

# 或指定符号文件和库路径
gdb -e ./my_app -c core.1234 -s ./my_app.debug

# 设置 solib-search-path（共享库符号）
set solib-search-path /path/to/libs/
set solib-absolute-prefix /path/to/sysroot/    # 交叉调试

# 基本分析流程
(gdb) bt                              # 崩溃调用栈
(gdb) bt full                         # 带局部变量的调用栈
(gdb) info threads                    # 所有线程
(gdb) thread apply all bt             # 所有线程的调用栈
(gdb) info registers                  # 寄存器
(gdb) info signals                    # 信号处理
(gdb) print $_siginfo                 # 信号详细信息
```

### 2.3 崩溃信号与 $_siginfo

```bash
# 获取崩溃信号信息
print $_siginfo

# SIGSEGV 详细信息
# si_signo = 11 (SIGSEGV)
# si_code = 1 (SEGV_MAPERR - 地址未映射) 或 2 (SEGV_ACCERR - 权限不足)
# si_addr = 0x0                       ← 故障地址

# SIGABRT 详细信息
# si_signo = 6 (SIGABRT)

# SIGBUS 详细信息
# si_signo = 7 (SIGBUS)
# si_code = 1 (BUS_ADRALN - 未对齐) 或 2 (BUS_ADRERR)

# 使用 $_siginfo 判断崩溃原因
if $_siginfo.si_signo == 11 && $_siginfo.si_code == 1
  printf "NULL pointer dereference at %p\n", $_siginfo.si_addr
end
```

### 2.4 Core Dump 中的常见问题定位

#### 空指针解引用

```
Program terminated with signal SIGSEGV, Segmentation fault.
#0  0x0000000000400567 in process_data (data=0x0) at main.c:42
42	    int value = data->field;
```

**分析**：`data=0x0`，直接访问 `data->field` 导致 SIGSEGV
**追踪**：`frame 1` 查看调用者为何传入了 NULL

#### 内存越界

```
#0  0x0000000000400789 in __memcpy_avx2 () from /lib/x86_64-linux-gnu/libc.so.6
#1  0x0000000000400567 in copy_data (buf=0x7fffffffde00, len=1024) at main.c:30
```

**分析**：`memcpy` 中崩溃，可能是 `len` 超过 `buf` 大小
**追踪**：检查 `buf` 的分配大小和 `len` 的值

#### 栈溢出

```
#0  0x0000000000400567 in recursive_func (depth=98765) at main.c:15
#1  0x0000000000400567 in recursive_func (depth=98764) at main.c:15
#2  0x0000000000400567 in recursive_func (depth=98763) at main.c:15
...（重复数千帧）
```

**分析**：递归调用导致栈溢出
**确认**：`info proc mappings` 检查栈区域大小

#### Use-After-Free

```
#0  0x0000000000400567 in use_data (ptr=0x602010) at main.c:50
50	    printf("%d\n", ptr->value);
```

**分析**：`ptr` 指向已释放的内存，内容可能已被篡改
**确认**：
```bash
# 检查 ptr 指向的内存区域
x/16xw ptr
# 如果看到 0xdeadbeef 或 0x00000000 等模式，可能是已释放
# 启用 MALLOC_CHECK_ 或 ASan 可更精确定位
```

---

## 十一、调试场景实战

### 11.1 场景：段错误但调用栈不完整

```bash
# 现象
#0  0x0000000000400567 in ?? ()
#1  0x0000007b12345678 in ?? ()

# 步骤 1：检查是否有符号
info files                           # 查看加载的段
info sharedlibrary                   # 查看共享库

# 步骤 2：手动反汇编崩溃点
x/20i $pc                            # 查看崩溃点指令
x/20i $pc-40                         # 查看前面的指令

# 步骤 3：检查寄存器推断调用
print $lr                            # ARM 链接寄存器
print $ra                            # MIPS 返回地址
info registers x30                   # ARM64 LR

# 步骤 4：检查栈帧
x/40a $sp                            # 栈上可能有保存的返回地址

# 步骤 5：使用帧指针回溯（如果 frame pointer 未优化）
# ARM64: x29 为帧指针
x/2a $fp                             # fp[0]=上一级fp, fp[1]=返回地址
```

### 11.2 场景：共享库中崩溃

```bash
# 现象
#0  0x0000007b12345678 in ?? ()

# 步骤 1：确认崩溃地址所属的库
info proc mappings                   # 查看内存映射
# 或
info sharedlibrary

# 步骤 2：加载符号
set solib-search-path /path/to/debug/libs/
sharedlibrary libmy

# 步骤 3：如果没有调试符号，手动映射
# 计算偏移 = 崩溃地址 - 库加载基地址
# 使用 addr2line 解析偏移
# addr2line -e libmy.so.debug -f -C <offset>
```

