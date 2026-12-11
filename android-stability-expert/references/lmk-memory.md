# lmk-memory

> 来源：原始 `SKILL.md`。范围：低内存治理：LMKD 机制、内存压力分析、Java/Native 层泄漏检测。

## 四、低内存治理

### 4.1 LMKD 机制

Android 9+ 用 `lmkd` 用户态守护进程替代内核 LMK：

- **配置**：`/proc/sys/vm/min_free_kbytes`、`/sys/module/lowmemorykiller/parameters/`（内核 LMK）
- **lmkd 决策**：
  - 基于 PSI（Pressure Stall Information）触发（`/proc/pressure/memory`）
  - 基于可用内存阈值触发
  - 基于 swap 使用率触发
- **oom_adj 等级**：

| 等级 | adj 值 | 说明 |
|------|--------|------|
| NATIVE_ADJ | -1000 | Native 进程（不被 lmkd 杀） |
| SYSTEM_ADJ | -900 | System Server |
| PERSISTENT_PROC_ADJ | -800 | persistent 进程 |
| PERSISTENT_SERVICE_ADJ | -700 | persistent 服务 |
| FOREGROUND_APP_ADJ | 0 | 前台应用 |
| VISIBLE_APP_ADJ | 100 | 可见应用 |
| PERCEPTIBLE_APP_ADJ | 200 | 可感知应用（播放音乐） |
| PERCEPTIBLE_LOW_APP_ADJ | 250 | 低优先级可感知 |
| BACKUP_APP_ADJ | 300 | 备份代理 |
| HEAVY_WEIGHT_APP_ADJ | 400 | 重量级应用 |
| SERVICE_ADJ | 500 | 服务进程 |
| HOME_APP_ADJ | 600 | Home 应用 |
| PREVIOUS_APP_ADJ | 700 | 上一个应用 |
| SERVICE_B_ADJ | 800 | B 列表服务 |
| CACHED_APP_MIN_ADJ | 900 | 缓存应用最小值 |
| CACHED_APP_MAX_ADJ | 999 | 缓存应用最大值 |

### 4.2 内存压力分析

```bash
# 系统整体内存
adb shell cat /proc/meminfo

# 按进程内存排名
adb shell dumpsys meminfo --sort

# 单进程详细内存
adb shell dumpsys meminfo <package>

# 进程内存统计（历史趋势）
adb shell dumpsys procstats

# PSI 内存压力
adb shell cat /proc/pressure/memory

# Zone 信息（内核内存分配）
adb shell cat /proc/zoneinfo

# LMKD 最近杀进程记录
adb shell dumpsys activity lmk

# 查看进程 oom_adj
adb shell cat /proc/<pid>/oom_score_adj
```

### 4.3 内存泄漏检测

#### Java 层泄漏

- **dumpsys**：
  ```bash
  adb shell dumpsys meminfo <package> -d  # 查看 Activity/View 数量
  ```
  - 重点关注 `Activities` 和 `Views` 计数是否持续增长
  - `AssetManager`、`NativeBindings` 计数异常

- **LeakCanary**：自动检测 Activity/Fragment 泄漏
- **Android Studio Profiler**：实时堆分析

#### Native 层泄漏

- **heapprofd**（Android 10+）：
  ```bash
  # 对指定进程采样
  adb shell heapprofd -p <pid> -s  # -s 采样模式，开销小
  # 对指定 so 追踪
  adb shell heapprofd -n libxxx.so
  ```
  - 输出通过 `pprof` 工具分析：`pprof -http=: heapprofd.pb.gz`

- **malloc_debug**：
  ```bash
  adb shell setprop persist.debug.db_alloc 1  # 启用分配追踪
  adb shell kill -47 <pid>                     # 获取分配记录
  ```

---
