# 内存损坏参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

### 5.3 内存损坏

#### KASAN 报告解读

```
BUG: KASAN: slab-use-after-free in my_driver_read+0x98/0x120
Read of size 4 at addr ffff0000c1234560 by task my_app/123

CPU: 0 PID: 123 Comm: my_app Tainted: G    B
Call trace:
 my_driver_read+0x98/0x120
 vfs_read+0xa0/0x1c0
 ...

Allocated by task 120:
 kmem_cache_alloc+0x1c0/0x280
 my_driver_probe+0x34/0x120
 ...

Freed by task 120:
 kmem_cache_free+0x120/0x1a0
 my_driver_remove+0x28/0x80
 ...
```

**关键信息**：
- **错误类型**：`slab-use-after-free` / `slab-out-of-bounds` / `stack-out-of-bounds` / `global-out-of-bounds`
- **访问信息**：读/写、大小、地址、触发任务
- **分配信息**：谁分配的、调用栈
- **释放信息**：谁释放的、调用栈（仅 use-after-free）

#### SLUB Debug

```bash
# 启动参数全局启用
slub_debug=FZP              # 所有 slab cache
slub_debug=FZP,kmalloc-64   # 仅指定 cache

# 运行时启用
echo "FZP" > /sys/kernel/slab/kmalloc-64/slub_debug

# 选项说明：
# F - Sanity checks（完整性检查）
# Z - Red zoning（越界写检测）
# P - Poisoning（use-after-free 检测）
# T - Tracing（分配/释放追踪）
# U - User tracking（用户态调用栈）
```

#### 常见内存损坏模式

| 模式 | 日志特征 | 根因 |
|------|----------|------|
| Slab 红区覆盖 | `Redzone overwritten` | 缓冲区越界写 |
| Slab 毒化检测 | `Poison overwritten` | Use-after-free |
| 链表损坏 | `list_add corruption`/`list_del corruption` | 并发操作无锁保护 |
| 页表损坏 | `bad pmd`/`bad pte` | 越界写破坏页表 |
| 返回地址被覆盖 | 调用栈显示非法地址 | 栈缓冲区溢出 |

