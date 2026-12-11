# GDB 工具配合

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

### 12.3 GDB + strace

```bash
# strace 找到系统调用问题后用 GDB 深入
strace -f -o trace.log ./my_app
# 分析 trace.log 找到异常系统调用
# 在 GDB 中设断点于相关代码
```

---

