# GDB 高级调试技术

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

### 6.2 条件断点优化

```bash
# 慢速条件断点（每次命中都评估条件）
break file.c:100 if i == 999999

# 优化：使用 ignore 减少命中次数
break file.c:100
ignore 1 999998                      # 跳过前 999998 次
# 第 999999 次命中时暂停

# 优化：使用计数器
set $count = 0
break file.c:100
commands
  silent
  set $count = $count + 1
  if $count == 999999
    printf "Hit after %d iterations\n", $count
  else
    continue
  end
end
```

### 6.3 反向调试（Record/Replay）

```bash
# 开启执行记录
record                               # 开始记录
record btrace                        # 使用分支追踪（更高效）
record full                          # 完整记录（含内存变化）

# 反向执行
reverse-continue                     # 反向继续
reverse-step                         # 反向单步进入
reverse-next                         # 反向单步跳过
reverse-finish                       # 反向执行到调用点

# 记录控制
record stop                          # 暂停记录
record delete                        # 删除记录
info record                          # 查看记录状态
set record insn-number-max 1000000   # 设置最大记录指令数

# 注意：
# - record 会显著降低执行速度（10x~100x）
# - 不支持所有系统调用（如 mmap、clone 可能失败）
# - 适用于短时间段的精细回溯
```

### 6.4 非侵入式调试技巧

```bash
# 使用 call 调用程序函数
call printf("value = %d\n", my_var)   # 调用 printf
call fflush(stdout)                   # 刷新输出
call malloc_stats()                   # glibc malloc 统计
call malloc_trim(0)                   # 释放空闲内存给 OS

# 调用 C++ 方法
call obj->dumpState()

# 注意：call 会执行目标函数，可能有副作用
# 更安全的方式：直接 print 表达式
print my_var
print my_struct.field
```

### 11.4 场景：优化代码调试

```bash
# -O2 优化导致变量被优化掉
# 现象：<optimized out>

# 解决方法 1：使用 -Og 编译调试版本
# GCC -Og：专为调试优化的级别，保留调试信息

# 解决方法 2：查看寄存器
info registers                       # 变量可能在寄存器中
print $x0                            # ARM64 参数寄存器

# 解决方法 3：反汇编分析
disassemble /m                       # 混合源码和汇编
# 从汇编中推断变量位置

# 解决方法 4：强制内存分配
# volatile int x = 0;  # 阻止优化
```

---

