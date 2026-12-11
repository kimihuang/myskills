# bootloop

> 来源：原始 `SKILL.md`。范围：Bootloop 分析：类型、分阶段分析、boot_progress 时间线与调试技巧。

## 六、Bootloop 分析

### 6.1 Bootloop 类型

| 阶段 | 关键进程 | 日志来源 | 典型原因 |
|------|----------|----------|----------|
| Kernel | kernel | `last_kmsg`/pstore | 驱动崩溃、设备树错误、硬件异常 |
| Init | `init` | `dmesg`/`/dev/kmsg` | fstab 错误、SELinux 策略缺失、分区损坏 |
| Zygote | `zygote64`/`zygote` | logcat | 类预加载失败、JNI 库加载失败 |
| System Server | `system_server` | logcat | Watchdog 超时、系统服务启动失败 |
| Launcher | `com.android.launcher` | logcat | Launcher 崩溃循环 |

### 6.2 各阶段分析

#### Kernel Bootloop
- **日志**：`last_kmsg`（`/proc/last_kmsg` 或 `/sys/fs/pstore/console-ramoops-*`）
- **分析**：定位最后执行的内核代码，检查 panic/oops 信息
- **常见原因**：驱动 probe 失败 panic、DDR 初始化失败、电源管理异常

#### Init Bootloop
- **日志**：`adb logcat -b all -d`（如果能进入 adb）/ 串口日志
- **关键日志**：
  - `init: Service 'xxx' is not running, restarting` — 服务反复重启
  - `init: Starting service 'xxx'...` — 启动循环
  - `fs_mgr: Failed to mount /data` — 分区挂载失败
- **常见原因**：
  - `/data` 分区损坏（`fsck` 修复）
  - fstab 配置错误
  - SELinux 策略缺失导致 init 无法执行

#### Zygote Bootloop
- **关键日志**：
  - `Zygote: Class not found for preloading` — 预加载类失败
  - `AndroidRuntime: FATAL EXCEPTION IN SYSTEM PROCESS` — Zygote 崩溃
  - `Zygote: Failed to load JNI library` — JNI 库加载失败
- **常见原因**：
  - 系统 APK 损坏或版本不匹配
  - JNI 库缺失或 ABI 不匹配
  - 系统属性异常

#### System Server Bootloop
- **关键日志**：
  - `SystemServer: Failed to start <service>` — 系统服务启动失败
  - `Watchdog: WATCHDOG KILLING SYSTEM PROCESS` — Watchdog 超时
  - `SystemServer: Boot failed, restarting` — 启动失败重启
- **常见原因**：
  - 关键系统服务依赖缺失
  - DexOpt 失败
  - 数据库损坏（`/data/system/*.db`）

### 6.3 Bootloop 调试技巧

```bash
# 禁止特定服务自动重启（临时调试）
adb shell setprop ctl.stop <service_name>

# 进入 safe mode（禁用第三方应用）
# 开机时长按音量下键

# 清除问题数据
adb shell rm /data/system/<problematic_file>

# 查看 boot 事件时间线
adb logcat -b events | grep boot_progress

# boot 完成的时间节点
# boot_progress_start           - Zygote 启动
# boot_progress_preload_start   - 类预加载开始
# boot_progress_preload_end     - 类预加载结束
# boot_progress_system_run      - System Server 启动
# boot_progress_pms_start       - PMS 开始扫描
# boot_progress_pms_system_scan_start - 系统分区扫描
# boot_progress_pms_data_scan_start   - 数据分区扫描
# boot_progress_pms_scan_end    - PMS 扫描完成
# boot_progress_ams_ready       - AMS 就绪
# boot_progress_enable_screen   - 屏幕点亮
```

---
