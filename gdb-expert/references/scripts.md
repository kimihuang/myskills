# GDB 脚本与自动化

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 七、GDB 脚本与自动化

### 7.1 .gdbinit 配置文件

```bash
# ~/.gdbinit 或项目根目录 .gdbinit
# 项目级 .gdbinit 需要添加安全路径：
# set auto-load safe-path /path/to/project

# 基本设置
set print pretty on                  # 美化结构体输出
set print object on                  # C++ 虚函数类型信息
set print vtbl on                    # C++ 虚表
set print static-members on          # 静态成员
set pagination off
set confirm off
set print sevenbit-strings off       # 显示中文等非 ASCII

# 历史
set history filename ~/.gdb_history
set history save on
set history size 10000

# 自动加载
set auto-load safe-path /

# 自定义提示符
set prompt (gdb)
```

### 7.2 自定义命令（define）

```bash
# 定义快捷命令
define btf
  thread apply all bt
end
document btf
  Print backtrace of all threads.
end

define hl
  set $addr = $arg0
  set $size = $arg1
  x/$size xw $addr
end
document hl
  Hex dump: hl <addr> <size_in_words>
end

# 常用自定义命令
define reset
  kill
  run
end

define show_mutex
  printf "mutex at %p: owner=%d, type=%d, lock=%d\n", \
    $arg0, ((pthread_mutex_t*)$arg0)->__data.__owner, \
    ((pthread_mutex_t*)$arg0)->__data.__kind, \
    ((pthread_mutex_t*)$arg0)->__data.__lock
end

# 条件断点模板
define break_on_change
  break $arg0 if $arg1 != $arg2
end
```

### 7.3 Python 脚本扩展

```python
# 在 .gdbinit 或 GDB 中使用
# python
# ... Python 代码 ...
# end

# 示例 1：打印 Linux 内核的 task_struct 链表
python
import gdb

def list_tasks():
    init_task = gdb.parse_and_eval("init_task")
    task = init_task["tasks"]["next"]
    while task != init_task["tasks"]["address"]:
        task_struct = gdb.parse_and_eval("(struct task_struct *)((char *)%d - %d)" % (int(task), int(gdb.parse_and_eval("&((struct task_struct *)0)->tasks"))))
        pid = int(task_struct["pid"])
        comm = task_struct["comm"].string()
        print("PID=%d COMM=%s" % (pid, comm))
        task = task_struct["tasks"]["next"]
end

# 示例 2：自定义 pretty-printer
python
class MyStructPrinter:
    """Print struct my_dev"""
    def __init__(self, val):
        self.val = val

    def to_string(self):
        return "my_dev(status=%d, count=%d)" % (
            int(self.val['status']),
            int(self.val['count']))

    def children(self):
        yield 'status', self.val['status']
        yield 'count', self.val['count']
        yield 'name', self.val['name']

def my_struct_lookup(val):
    if str(val.type) == 'struct my_dev':
        return MyStructPrinter(val)
    return None

gdb.pretty_printers.append(my_struct_lookup)
end

# 示例 3：自动断点 + 日志
python
import gdb

class LogBreakpoint(gdb.Breakpoint):
    def __init__(self, spec, expr):
        super().__init__(spec)
        self.expr = expr

    def stop(self):
        val = gdb.parse_and_eval(self.expr)
        print("[LOG] %s = %s" % (self.expr, val))
        return False  # 不暂停

LogBreakpoint("main.c:42", "x")
LogBreakpoint("main.c:100", "data->len")
end

# 示例 4：遍历链表
python
import gdb

def walk_list(head_addr, node_type, next_field):
    """遍历内核链表"""
    head = gdb.parse_and_eval("(struct list_head *)%d" % head_addr)
    current = head["next"]
    while current != head:
        # container_of 宏
        offset = gdb.parse_and_eval(
            "(size_t)&((%s *)0)->%s" % (node_type, next_field))
        obj = gdb.parse_and_eval(
            "(%s *)((char *)%d - %d)" % (node_type, int(current), int(offset)))
        print("  obj at %s: pid=%d" % (obj, int(obj["pid"])))
        current = current["next"]

walk_list(0xffffffc00a123456, "struct task_struct", "tasks")
end
```

### 7.4 GDB 命令行脚本

```bash
# -batch 模式（无交互）
gdb -batch \
  -ex "set sysroot /opt/sysroot" \
  -ex "file ./my_app" \
  -ex "core-file core.1234" \
  -ex "bt full" \
  -ex "info threads" \
  -ex "thread apply all bt" \
  -ex "quit"

# -x 执行脚本文件
gdb -x gdb_script.gdb ./my_app core.1234

# gdb_script.gdb 示例
set pagination off
set print pretty on
bt full
info threads
thread apply all bt full
info registers
x/20i $pc
quit

# -command 与 -ex 组合
gdb -command=init.gdb \
  -ex "break main" \
  -ex "run" \
  -ex "bt" \
  ./my_app
```

---

