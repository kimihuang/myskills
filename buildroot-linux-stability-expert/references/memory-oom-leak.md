# OOM 与内存泄漏参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

### 5.1 OOM 分析

#### 嵌入式典型 OOM 场景

| 场景 | 原因 | 解决 |
|------|------|------|
| DMA coherent 内存不足 | `dma_alloc_coherent` 失败 | 增大 `CMA` 区域或减少 DMA 分配 |
| CMA 分配失败 | 连续物理内存不足 | 增大 `cma=` 启动参数、减少碎片化 |
| 内核栈溢出 | 递归过深、大局部变量 | 减小栈使用、增大 `THREAD_SIZE` |
| slab 内存耗尽 | 对象泄漏或过度缓存 | `kmemleak` 检测、调整 `slab_max_order` |
| 用户态进程 OOM | 进程内存超限 | 调整 `ulimit`/`cgroup` 限制、优化内存使用 |

#### CMA 配置

```bash
# 启动参数
cma=64M                    # 全局 CMA 大小
cma=64M@0x30000000         # 指定物理地址

# 内核配置
CONFIG_CMA=y
CONFIG_CMA_DEBUG=y         # CMA 调试
CONFIG_CMA_DEBUGFS=y       # CMA debugfs 接口

# 运行时查看
cat /proc/meminfo | grep Cma
cat /sys/kernel/debug/cma/cma_heap/
```

#### OOM 日志分析

```
Out of memory: Kill process 123 (my_app) score 800 or sacrifice child
Killed process 123 (my_app) total-vm:102400kB, anon-rss:81920kB, file-rss:0kB, shmem-rss:0kB
```

**关键信息**：
- `score` — OOM score（越高越容易被杀）
- `total-vm` — 总虚拟内存
- `anon-rss` — 匿名页（实际物理内存占用）
- `file-rss` — 文件映射页

**排查**：
```bash
# 内存使用趋势
cat /proc/meminfo
# 进程内存排名
ps aux --sort=-%mem | head -20
# CMA 使用
cat /sys/kernel/debug/cma/reserved/
# Slab 使用
slabtop -o -s c
```

### 5.2 内存泄漏

#### kmemleak

```bash
# 启用扫描
echo scan > /sys/kernel/debug/kmemleak

# 查看泄漏
cat /sys/kernel/debug/kmemleak

# 清除已有记录（排除已知非泄漏）
echo clear > /sys/kernel/debug/kmemleak

# 触发扫描后查看新增
echo scan > /sys/kernel/debug/kmemleak
cat /sys/kernel/debug/kmemleak
```

**输出格式**：
```
unreferenced object 0xffffffc00a123456 (size 64):
  comm "my_app", pid 123, jiffies 4294912345 (age 120.000s)
  hex dump (first 32 bytes):
    00 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00  ................
  backtrace:
    [<ffff800010123456>] my_driver_alloc+0x34/0x80
    [<ffff800010abcdef0>] my_driver_probe+0x48/0x120
```

#### slab 统计

```bash
# slab 总览
cat /proc/slabinfo

# 具体 slab cache 信息
cat /sys/kernel/slab/<cache_name>/objects
cat /sys/kernel/slab/<cache_name>/order
cat /sys/kernel/slab/<cache_name>/slab_size

# 持续监控 slab 增长
watch -n 5 "cat /proc/slabinfo | grep my_cache"
```

#### 使用 ftrace 追踪分配

```bash
# 追踪 kmalloc/kfree
echo 1 > /sys/kernel/debug/tracing/events/kmem/kmalloc/enable
echo 1 > /sys/kernel/debug/tracing/events/kmem/kfree/enable
echo 1 > /sys/kernel/debug/tracing/tracing_on

# 等待一段时间后
cat /sys/kernel/debug/tracing/trace
```
