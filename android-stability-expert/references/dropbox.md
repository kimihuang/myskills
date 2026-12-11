# dropbox

> 来源：原始 `SKILL.md`。范围：Dropbox 日志系统：目录结构与分析方法。

## 八、Dropbox 日志系统

### 8.1 Dropbox 目录结构

```
/data/system/dropbox/
├── SYSTEM_BOOT@<timestamp>.txt.gz        ← 开机事件
├── SYSTEM_TOMBSTONE@<timestamp>.txt.gz   ← Native crash
├── SYSTEM_ANR@<timestamp>.txt.gz         ← 系统 ANR
├── data_app_anr@<timestamp>.txt.gz       ← 应用 ANR
├── data_app_wtf@<timestamp>.txt.gz       ← What a Terrible Failure
├── data_app_crash@<timestamp>.txt.gz     ← Java crash
├── SYSTEM_WATCHDOG@<timestamp>.txt.gz    ← Watchdog 超时
├── SYSTEM_LOW_MEMORY@<timestamp>.txt.gz  ← 低内存事件
├── SYSTEM_KSM@<timestamp>.txt.gz         ← Kernel Same-page Merging
└── ...
```

### 8.2 Dropbox 分析

```bash
# 列出所有 dropbox 条目
adb shell dumpsys dropbox

# 打印所有条目内容
adb shell dumpsys dropbox --print

# 按类型过滤
adb shell dumpsys dropbox --print SYSTEM_ANR

# 按时间范围过滤
adb shell dumpsys dropbox --print -t <seconds>

# 拉取特定条目
adb pull /data/system/dropbox/SYSTEM_TOMBSTONE@<timestamp>.txt.gz
```

---
