# debug-toolkit

> 来源：原始 `SKILL.md`。范围：Android 调试工具速查：日志、进程内存、性能追踪、符号解析、系统状态。

## 九、Android 调试工具速查

### 9.1 日志与信息收集

| 命令 | 用途 |
|------|------|
| `adb bugreport` | 完整系统报告（包含所有日志、堆栈、状态） |
| `adb logcat -b all -d -v threadtime` | 全部日志缓冲区（带时间和线程信息） |
| `adb logcat -b events -d` | 事件日志 |
| `adb shell dmesg` | 内核日志 |
| `adb shell cat /proc/last_kmsg` | 上次内核崩溃日志 |
| `adb shell cat /sys/fs/pstore/` | pstore 日志 |
| `adb shell dumpsys dropbox --print` | Dropbox 日志 |

### 9.2 进程与内存

| 命令 | 用途 |
|------|------|
| `adb shell dumpsys meminfo <pkg>` | 进程内存详情 |
| `adb shell dumpsys meminfo --sort` | 内存排名 |
| `adb shell dumpsys procstats` | 进程内存统计 |
| `adb shell procrank` | 进程内存排名（VSS/RSS/PSS/USS） |
| `adb shell showmap <pid>` | 进程内存映射 |
| `adb shell cat /proc/<pid>/maps` | 进程地址空间映射 |
| `adb shell cat /proc/<pid>/smaps_rollup` | 进程内存汇总 |
| `adb shell cat /proc/<pid>/oom_score_adj` | OOM 分数 |

### 9.3 性能与追踪

| 命令 | 用途 |
|------|------|
| `adb shell simpleperf record -g -p <pid>` | CPU profiling |
| `adb shell atrace --help` | Systrace/Perfetto 追踪 |
| `adb shell perfetto -c - --txt` | Perfetto 追踪配置 |
| `adb shell dumpsys cpuinfo` | CPU 使用率 |
| `adb shell top -H -p <pid>` | 线程级 CPU 占用 |

### 9.4 符号解析

| 命令 | 用途 |
|------|------|
| `addr2line -e <so> -f -C <addr>` | 地址→源码行号 |
| `llvm-symbolizer -e <so> <addr>` | 地址→源码行号 |
| `ndk-stack -sym <dir> -dump <file>` | 批量解析 tombstone |
| `c++filt <mangled>` | C++ 符号 demangle |

### 9.5 系统状态

| 命令 | 用途 |
|------|------|
| `adb shell dumpsys activity` | Activity/Service/Broadcast/Provider 状态 |
| `adb shell dumpsys package` | 包管理信息 |
| `adb shell dumpsys window` | 窗口信息 |
| `adb shell dumpsys input` | 输入事件分发状态 |
| `adb shell dumpsys battery` | 电池状态 |
| `adb shell dumpsys power` | 电源管理/WakeLock 信息 |
| `adb shell dumpsys binder_calls` | Binder 调用统计 |

---
