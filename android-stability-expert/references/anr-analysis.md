# anr-analysis

> 来源：原始 `SKILL.md`。范围：ANR 深度分析：触发机制、日志收集、根因分类与分析流程、分析模板。

## 一、ANR 深度分析

### 1.1 ANR 触发机制与超时阈值

| 组件类型 | 前台超时 | 后台超时 | 超时配置源 |
|----------|----------|----------|------------|
| Input 事件 | 5s | 5s | `ActivityManagerService.KEY_DISPATCHING_TIMEOUT` |
| Broadcast | 10s | 60s | `BroadcastQueue.MAX_TIMEOUT`（前台）/ `BACKGROUND_BROADCAST_TIMEOUT` |
| Service | 20s | 200s | `ActiveServices.SERVICE_TIMEOUT`/`SERVICE_BACKGROUND_TIMEOUT` |
| ContentProvider | 10s | 10s | `ContentProviderHelper.CONTENT_PROVIDER_TIMEOUT` |
| JobScheduler | — | — | `JobServiceContext.JOB_TIMEOUT_MILLIS` |

### 1.2 ANR 日志收集

- **ANR trace**：`/data/anr/traces.txt`（旧版）、`/data/anr/anr_<timestamp>`（Android 12+）
- **Dropbox**：`/data/system/dropbox/` 下的 `SYSTEM_ANR@*.txt`、`data_app_anr@*.txt`
- **Logcat**：`am_anr` 事件日志、`ActivityManager: ANR in <package>`
- **Event log**：`logcat -b events | grep am_anr`
- **Bugreport**：`adb bugreport` 包含完整 ANR 信息

```bash
# 获取 ANR trace
adb pull /data/anr/traces.txt
# 获取 dropbox 中的 ANR 记录
adb shell dumpsys dropbox --print
# 监听实时 ANR
adb logcat -b main -b system -b events | grep -E "am_anr|ANR in"
```

### 1.3 ANR 根因分类与分析流程

#### 分类 A：主线程阻塞于业务逻辑

**特征**：主线程堆栈在应用代码中，状态为 RUNNABLE 或 MONITOR

**典型模式**：

1. **主线程磁盘 I/O**：
   - 堆栈特征：`FileOutputStream.write()`、`SharedPreferencesImpl.writeToFile()`、`FileInputStream.read()`
   - 根因：主线程执行同步文件读写，遇上 I/O 慢（加密分区、eMMC 降速、f2fs GC）
   - 解决：移至子线程，使用 `CommitSharedPreferences` 的 `apply()` 替代 `commit()`

2. **主线程数据库操作**：
   - 堆栈特征：`SQLiteDatabase.execSQL()`、`SQLiteQueryBuilder.query()`
   - 根因：大表查询无索引、事务锁等待（`SQLITE_BUSY`）、WAL 模式下 checkpoint 阻塞
   - 解决：添加索引、异步查询、减小事务粒度

3. **主线程网络请求**：
   - 堆栈特征：`HttpURLConnection.getInputStream()`、`Socket.read()`
   - 根因：同步网络调用未设超时或超时过长
   - 解决：使用 OkHttp/Retrofit 异步 API，设置合理超时

4. **主线程 CPU 密集计算**：
   - 堆栈特征：JSON 解析（`JSONObject`/`Gson`）、图片解码（`BitmapFactory`）、正则匹配
   - 根因：大数据量处理阻塞主线程
   - 解决：移至子线程或使用流式处理

5. **主线程 Binder 调用阻塞**：
   - 堆栈特征：`BinderProxy.transact()`、`XXService$Stub$Proxy.xxx()`
   - 根因：对端 Service 处理慢或阻塞，Binder 线程池耗尽
   - 解决：异步 Binder 调用、增大超时容忍、对端优化

#### 分类 B：主线程等待锁

**特征**：主线程状态为 BLOCKED/WAITING/TIMED_WAITING

**典型模式**：

1. **锁竞争**：
   - 堆栈特征：`- waiting to lock <0xXXXXXXXX> (a java.lang.Object)`、`- locked <0xXXXXXXXX>`
   - 分析：在 ANR trace 中搜索同一 lock 对象，找到持有者线程
   - 关键步骤：确认持锁线程为何不释放（死锁/长时间操作/阻塞于 I/O）

2. **死锁**：
   - 特征：两个或多个线程互相等待对方持有的锁
   - 分析：在 trace 中找到循环等待链 `A→B→C→A`
   - 工具：`adb shell kill -3 <pid>` 生成 thread dump

3. **wait/notify 误用**：
   - 堆栈特征：`Object.wait()`、`Condition.await()`
   - 根因：等待条件永不满足、notify 遗漏、signal 在 wait 之前发出

#### 分类 C：GC 暂停导致

**特征**：ANR trace 中主线程堆栈在 Native 代码（GC 相关），logcat 有大量 GC 日志

- **日志特征**：`I/art: Clamp target GC heap`、`W/art: Suspending all threads took XXms`
- **根因**：内存分配速率过高、内存泄漏导致频繁 Full GC、大对象分配触发 GC
- **分析**：
  ```bash
  # 查看 GC 频率和耗时
  adb logcat | grep -E "GC_|art:"
  # 查看进程内存
  adb shell dumpsys meminfo <package>
  ```

#### 分类 D：CPU 饥饿

**特征**：ANR 报告中 CPU usage 显示系统整体负载高，主线程无阻塞点但处理不及时

- **分析 ANR 报告中的 CPU usage 部分**：
  ```
  CPU usage from 0ms to 5001ms later:
    98% 1234/com.xxx.app: 85% user + 13% kernel
    45% 567/com.android.systemui: 30% user + 15% kernel
  ```
- **根因**：
  - 后台进程 CPU 占用过高（挖矿、死循环）
  - 系统 I/O wait 高（eMMC 性能差、大量写入）
  - 其他进程 CPU 占用异常
- **确认**：`adb shell top -H -p <pid>` 查看线程级 CPU 占用

#### 分类 E：System Server 负载过重间接导致

**特征**：多个应用同时 ANR，主线程等待 System Server 的 Binder 回复

- **原因**：System Server 线程繁忙（大量 AMS/PMS 操作）、Watchdog 超时前系统卡顿
- **分析**：检查 `traces.txt` 中 `system_server` 进程的线程状态

### 1.4 ANR 分析模板

分析 ANR 时按以下模板输出：

```markdown
## ANR 分析报告

### 基本信息
- 包名：<package>
- 组件：<component>
- 原因：<reason>
- 超时阈值：<timeout>ms

### 主线程状态
- 线程状态：<RUNNABLE/BLOCKED/WAITING/TIMED_WAITING>
- 持有锁：<lock info>
- 等待锁：<lock info>

### 调用栈关键路径
<关键堆栈帧，标注阻塞点>

### 根因分类
<属于 A/B/C/D/E 哪一类>

### 根因描述
<用 1-2 句话描述根因>

### 修复建议
1. <具体修复方案>
2. <防御性编码建议>
```

---
