# 中断与电源管理稳定性参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

### 6.2 中断问题

#### 中断丢失

- **原因**：
  - 中断被禁用时间过长
  - 中断类型（边沿/电平）配置错误（边沿中断易丢失）
  - 中断控制器优先级配置错误
  - 设备中断状态未清除导致不产生新边沿
- **检测**：
  ```bash
  cat /proc/interrupts          # 中断计数，对比是否增长
  cat /proc/interrupts | grep my_irq  # 反复查看
  ```
- **修复**：
  - 电平触发中断更可靠（设备保持有效直到 ISR 响应）
  - 确保 ISR 中清除中断源

#### 中断延迟过大

- **测量**：
  ```bash
  # ftrace 追踪中断延迟
  echo function_graph > /sys/kernel/debug/tracing/current_tracer
  echo my_irq_handler > /sys/kernel/debug/tracing/set_graph_function

  # 使用 hwlat_detector 测量硬件延迟
  echo 1 > /sys/kernel/tracing/hwlat_detector/enable
  ```

- **常见原因**：
  - 关中断时间过长（`local_irq_save` 区域过大）
  - 其他 ISR 执行时间过长
  - 线程化中断的调度延迟

#### 共享中断误触发

- **症状**：ISR 被频繁调用但非自己的设备中断
- **检测**：ISR 中检查设备中断状态位，若非自己则返回 `IRQ_NONE`
- **风险**：`IRQ_NONE` 返回过多会导致内核禁用该中断线（`irq XX: nobody cared`）

### 6.3 电源管理稳定性

#### Runtime PM 问题

```c
/* 典型问题：get/put 不配对 */
pm_runtime_get_sync(dev);    // 引用计数 +1
do_something(dev);
/* 异常退出忘记 put */
if (error)
    return error;            // 引用计数泄漏！设备永不 idle
pm_runtime_put(dev);
```

**检测**：`/sys/devices/.../power/runtime_status` 长期为 `active`

#### Suspend/Resume 失败

```bash
# 查看哪个设备阻止 suspend
cat /sys/power/pm_debug_messages
echo 1 > /sys/power/pm_debug_messages

# 逐级测试
echo devices > /sys/power/pm_test    # 测试设备 suspend/resume
echo platform > /sys/power/pm_test   # 测试平台 suspend
echo processors > /sys/power/pm_test # 测试 CPU suspend
echo core > /sys/power/pm_test       # 测试核心子系统

# 执行 suspend
echo mem > /sys/power/state
```

**常见失败点**：
- 驱动未实现 `suspend`/`resume` 回调但 `wake_lock` 持有
- I2C/SPI 设备 resume 时序不满足（上电到可通信需要延时）
- DMA 传输未完成即 suspend
- GPIO/Regulator 状态在 resume 后未正确恢复
