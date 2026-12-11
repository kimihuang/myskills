# binder

> 来源：原始 `SKILL.md`。范围：Binder 稳定性：架构与限制、问题分类、调试方法。

## 五、Binder 稳定性

### 5.1 Binder 架构与限制

- **单次事务大小限制**：1MB - 24B 头部（约 1016KB）
- **总缓冲区大小**：默认 2MB（所有活跃事务共享）
- **线程池大小**：默认 16（`ProcessState::setThreadPoolMaxThreadCount` 可调）

### 5.2 Binder 问题分类

#### TransactionTooLargeException

- **根因**：Binder 单次事务超过限制
- **常见触发**：
  - Intent 中携带大 Bundle（图片 Bitmap、大数据集）
  - `onSaveInstanceState` 保存大量状态
  - ContentProvider 返回大量数据
- **检测**：
  ```bash
  adb logcat | grep "TransactionTooLargeException"
  # 查看事务大小
  adb logcat | grep "Binder: buffer"
  ```
- **解决**：
  - 使用 `Parcelable` 替代 `Serializable`
  - 大数据用 `SharedMemory` 或文件传递
  - 分页/分片传输

#### Binder 线程池耗尽

- **特征**：所有 `Binder:XX_X` 线程阻塞
- **日志**：`E/ActivityManager: Binder:XXX_X is gone`
- **分析**：
  ```bash
  # 查看进程的 Binder 线程状态
  adb shell kill -3 <pid>
  # 查看 Binder 线程数
  adb shell cat /proc/<pid>/status | grep Threads
  ```
- **解决**：修复阻塞的 Binder 调用，使用 `oneway` 异步接口

#### Binder 死亡通知失败

- **特征**：Service 进程已死但客户端未收到 `serviceDied` 回调
- **原因**：`DeathRecipient` 未正确注册或被 GC 回收
- **检测**：检查 `BinderProxy` 的 `linkToDeath` 返回值

### 5.3 Binder 调试

```bash
# 查看 Binder 统计
adb shell cat /proc/binder/stats

# 查看 Binder 进程信息
adb shell cat /proc/binder/proc/<pid>

# 查看 Binder 事务
adb shell cat /proc/binder/transactions

# ftrace 追踪 Binder
adb shell trace-cmd record -e binder:* -p function_graph
```

---
