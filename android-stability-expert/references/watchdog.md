# watchdog

> 来源：原始 `SKILL.md`。范围：System Server 稳定性：Watchdog 机制、崩溃分析、Binder 线程池耗尽、内存泄漏。

## 三、System Server 稳定性

### 3.1 Watchdog 机制

Android Watchdog 是 System Server 自身的健康监控系统：

- **监控对象**：系统服务线程的阻塞情况
- **默认超时**：60s（`Watchdog.DEFAULT_TIMEOUT`）
- **检测流程**：
  1. Watchdog 线程周期性地向各 `Watchdog.Monitor` 发送 `monitor()` 调用
  2. 如果某个 Monitor 在超时内未完成，Watchdog 收集所有线程堆栈
  3. 等待半个超时后再次检查
  4. 如果仍未完成，Watchdog kill System Server

- **关键日志**：
  ```
  W/Watchdog: WATCHDOG KILLING SYSTEM PROCESS: <service_name>
  I/Process : Sending signal. PID: <pid> SIG: 9
  ```

### 3.2 Watchdog 崩溃分析

#### 分析步骤

1. **从 traces.txt 找到 system_server 进程**
2. **定位 BLOCKED 线程**：搜索 `BLOCKED` 状态的线程
3. **追踪锁链**：
   - `- waiting to lock <0xXXXXXXXX>` — 等待的锁
   - `- locked <0xXXXXXXXX>` — 持有的锁
   - 在其他线程中搜索同一锁地址，找到持有者
4. **判断根因**：

| 线程阻塞位置 | 典型根因 |
|-------------|----------|
| `ActivityManagerService` | 应用启动/销毁慢、Binder 调用阻塞 |
| `PackageManagerService` | dex2oat 编译阻塞、扫描大量 APK |
| `WindowManagerService` | Surface 操作阻塞、动画死循环 |
| `PowerManagerService` | 睡眠/唤醒锁不释放 |
| `Binder:XX_X` 线程 | Binder 线程池耗尽，对端进程不响应 |

#### Binder 线程池耗尽

- **默认线程数**：16（`ProcessState::open_driver` 中 `BINDER_THREAD_MAX`）
- **特征**：所有 `Binder:XX_X` 线程都处于 BLOCKED 或 WAITING 状态
- **日志**：`E/ActivityManager: ANR in <pkg>, time=<t>` + 多个 Binder 调用超时
- **分析**：
  ```
  Binder:1234_1  WAITING  → BinderProxy.transact (等待 com.xxx.YyyService)
  Binder:1234_2  WAITING  → BinderProxy.transact (等待 com.xxx.ZzzService)
  ...
  Binder:1234_16 WAITING  → BinderProxy.transact (等待 com.xxx.WwwService)
  ```
- **根因**：对端 Service 进程被阻塞（GC/磁盘I/O/死锁），导致 Binder 线程无法返回
- **解决**：修复对端进程的阻塞问题，或使用异步 Binder 接口（`oneway`）

### 3.3 System Server 内存泄漏

- **检测**：
  ```bash
  # 查看 system_server 内存
  adb shell dumpsys meminfo system_server
  # 持续监控
  adb shell watch -n 5 "dumpsys meminfo system_server | grep 'TOTAL'"
  ```
- **常见泄漏源**：
  - 注册但未反注册的 Listener/Callback
  - BroadcastReceiver 泄漏
  - Binder 对象泄漏（`BinderProxy` 不释放）
  - `LocalServiceRegistry` 缓存膨胀
  - 文件描述符泄漏（`/proc/<pid>/fd` 数量持续增长）

### 3.4 native_crash in system_server

- **常见崩溃点**：
  - SurfaceFlinger 的 BufferQueue 操作
  - InputDispatcher 的输入事件分发
  - AudioFlinger 的音频路由
- **分析**：tombstone 中 `name` 字段为 `system_server` 的条目
- **注意**：System Server 的 native crash 不会生成独立 tombstone，而是写入 dropbox

---
