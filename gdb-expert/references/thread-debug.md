# GDB 多线程与多进程调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 三、多线程调试

### 3.1 线程管理

```bash
info threads                          # 列出所有线程
thread 3                              # 切换到线程 3
thread apply all bt                   # 所有线程调用栈
thread apply all info locals          # 所有线程局部变量
thread apply all print x              # 所有线程打印 x

# 线程创建/退出时停止
set print thread-events on

# 线程名显示
set print thread-events on

# 锁定线程调度
set scheduler-locking on              # 仅当前线程执行
set scheduler-locking off             # 所有线程执行（默认）
set scheduler-locking step            # 单步时锁定，continue 时解锁

# 线程特定断点
break file.c:123 thread 3            # 仅线程 3 触发
break file.c:123 thread 3 if x > 10  # 线程 3 + 条件
```

### 3.2 死锁分析

**步骤 1：获取所有线程堆栈**

```bash
thread apply all bt
```

**步骤 2：寻找 WAITING/BLOCKED 线程**

```
Thread 1 (Thread 0x7ffff7fc1740):
#0  __lll_lock_wait () from /lib/x86_64-linux-gnu/libpthread.so.0
#1  pthread_mutex_lock (mutex=0x6020c0) at main.c:20
#2  func_a () at main.c:45

Thread 2 (Thread 0x7ffff73f6700):
#0  __lll_lock_wait () from /lib/x86_64-linux-gnu/libpthread.so.0
#1  pthread_mutex_lock (mutex=0x602100) at main.c:21
#2  func_b () at main.c:67
```

**步骤 3：确认锁链**

```
# Thread 1 持有 mutex=0x602100，等待 mutex=0x6020c0
# Thread 2 持有 mutex=0x6020c0，等待 mutex=0x602100
# → ABBA 死锁
```

**步骤 4：检查锁状态**

```bash
# 打印 mutex 内部状态
print (pthread_mutex_t)*0x6020c0
# __owner 字段显示持有线程的 LWP ID

# 或使用便捷函数
call pthread_mutex_trylock(0x6020c0)  # 返回 EBUSY 表示被锁
```

### 3.3 条件变量问题

```bash
# 检查条件变量状态
print (pthread_cond_t)*cond_ptr

# 追踪 wait/signal
break pthread_cond_wait
break pthread_cond_signal
break pthread_cond_broadcast

# 常见问题：
# 1. signal 在 wait 之前发出 → 丢失唤醒
# 2. 虚假唤醒 → 未用 while 循环检查条件
# 3. 关联的 mutex 不正确
```

---

## 四、多进程调试

### 4.1 follow-fork 模式

```bash
# fork 后跟踪父进程（默认）
set follow-fork-mode parent

# fork 后跟踪子进程
set follow-fork-mode child

# 分离模式
set detach-on-fork on                 # 不跟踪的进程自由运行（默认）
set detach-on-fork off                # 两个进程都在 GDB 控制下

# 查看被 GDB 挂起的进程
info inferiors

# 切换 inferior
inferior 2
```

### 4.2 调试子进程技巧

```bash
# 方法 1：follow-fork-mode
set follow-fork-mode child
run

# 方法 2：在子进程代码中延迟 + attach
# 子进程代码中：
# sleep(30);  // 等待 attach
# 然后：gdb -p <child_pid>

# 方法 3：使用 wrapper 脚本
# gdb --args ./wrapper.sh ./child_program

# 方法 4：catch fork
catch fork                           # fork 时暂停
# 单步到 fork 返回
# 切换到子进程
```

### 11.3 场景：概率性崩溃

```bash
# 策略 1：条件断点 + 自动继续
break critical_section
commands
  silent
  printf "entered critical_section: x=%d, ptr=%p\n", x, ptr
  continue
end

# 策略 2：观察点捕获数据变化
watch global_counter
commands
  silent
  printf "global_counter changed: %d -> %d\n", old_val, global_counter
  set old_val = global_counter
  continue
end

# 策略 3：反向调试
# 在崩溃点暂停后反向追踪
record                               # 开始记录
continue                             # 运行到崩溃
# 崩溃后
reverse-step                         # 回溯操作步骤
reverse-step
reverse-step

# 策略 4：GDB Python 持续监控
python
import gdb
import time

class PeriodicCheck(gdb.Command):
    def __init__(self):
        super().__init__("check-leak", gdb.COMMAND_USER)

    def invoke(self, arg, from_tty):
        for i in range(100):
            val = gdb.parse_and_eval("allocation_count")
            print("allocation_count = %d" % val)
            gdb.execute("continue", to_string=True)
            time.sleep(0.1)

PeriodicCheck()
end
```

