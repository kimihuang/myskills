# GDB 内存问题调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

### 6.1 观察点（Watchpoint）高级用法

```bash
# 监视结构体字段变化
watch ((struct my_dev *)0x602010)->status

# 监视数组元素
watch my_array[42]

# 监视指针指向的内容
watch *ptr                           # ptr 指向的值变化时暂停

# 监视固定地址（硬件寄存器等）
watch *(volatile uint32_t *)0x40080000

# 有限硬件观察点的替代方案
# 如果硬件观察点不足，使用软件断点 + 手动检查
break update_data
commands
  silent
  if old_value != new_value
    printf "value changed from %d to %d\n", old_value, new_value
  end
  continue
end
```

### 6.5 内存泄漏检测

```bash
# glibc 内置检查
set environment MALLOC_CHECK_=3       # 运行时检查（不终止）
set environment MALLOC_TRACE=/tmp/mtrace.log  # mtrace 日志

# 使用 GDB 手动检查堆
# 查找 malloc 返回的内存
call malloc_stats()

# 检查特定地址是否在堆上
call malloc_usable_size(ptr)          # 返回分配大小，0 表示无效

# 检查 malloc 状态
call malloc_info(0, stdout)           # XML 格式输出
```

### 12.1 GDB + Valgrind

```bash
# Valgrind + GDB 联调
valgrind --vgdb=yes --vgdb-error=0 ./my_app

# 另一个终端
gdb ./my_app
(gdb) target remote | vgdb

# Valgrind 发现错误时自动暂停
valgrind --vgdb=yes --vgdb-error=1 ./my_app
```

### 12.2 GDB + AddressSanitizer

```bash
# 编译时启用 ASan
gcc -fsanitize=address -g -O1 -fno-omit-frame-pointer my_app.c

# ASan 发现错误时会调用 abort()
# 在 GDB 中自动捕获
break __asan_report_error
```

