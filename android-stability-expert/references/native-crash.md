# native-crash

> 来源：原始 `SKILL.md`。范围：Native Crash 深度分析：tombstone、信号、调用栈、常见模式、HWASan/GWP-ASan/MTE。

## 二、Native Crash 深度分析

### 2.1 Tombstone 结构解读

```
*** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***
Build fingerprint: 'xxx'          ← 系统版本，用于确认固件
Revision: '0'                     ← 硬件版本
ABI: 'arm64'                      ← CPU 架构
pid: 1234, tid: 1235, name: xxx   ← 进程/线程 ID 和名称
uid: 10086                        ← Linux UID
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0  ← 信号/错误码/故障地址
Cause: null pointer dereference   ← 原因（部分版本有）
...
backtrace:                        ← 崩溃调用栈
  #00 pc 0000000000123456  /system/lib64/libxxx.so (xxx_function+128)
  #01 pc 00000000000abcd  /system/lib64/libyyy.so (yyy_function+56)
...
Registers:                        ← 寄存器快照
  x0  0000000000000000  x1  0000007b12345678
  ...
Memory map:                       ← 内存映射（so 加载地址）
  0x7b00000000-0x7b00100000 r-xp /system/lib64/libxxx.so
  ...
Stack:                            ← 栈内容
  0000007bffff0000  0000007b12345678  /system/lib64/libxxx.so+0x123456
  ...
```

### 2.2 信号与故障码详解

#### SIGSEGV（信号 11）

| code 值 | 名称 | 含义 | 典型原因 |
|---------|------|------|----------|
| 1 | SEGV_MAPERR | 地址未映射 | 空指针解引用、访问已 munmap 的区域 |
| 2 | SEGV_ACCERR | 权限不足 | 写只读页、执行不可执行页、访问 guard page |

- **fault addr 分析**：
  - `0x0` ~ `0xFFF` — 空指针或小偏移空指针（`obj->field` 其中 `obj=NULL`，`field` 的偏移决定 fault addr）
  - `0xFFFFXXXXXXXX` — 内核地址空间误访问（通常指针被高位破坏）
  - 随机地址 — use-after-free、未初始化指针

#### SIGABRT（信号 6）

| 触发源 | 日志特征 | 常见原因 |
|--------|----------|----------|
| `abort()` | 主动调用 | `assert()` 失败、`__fortify_fatal`（缓冲区溢出检测） |
| `LOG(FATAL)` | `Check failed:` | Android base logging 的 FATAL 检查 |
| `pthread_mutex_destroy` | `Called destroy on locked mutex` | 锁仍被持有时销毁 |
| `bionic` | `FORTIFY_SOURCE` | `strcpy`/`memcpy` 等缓冲区溢出 |

#### SIGBUS（信号 7）

| code 值 | 名称 | 含义 |
|---------|------|------|
| 1 | BUS_ADRALN | 地址未对齐（ARM 上 64-bit 访问未 8 字节对齐） |
| 2 | BUS_ADRERR | 不存在的物理地址 |
| 3 | BUS_OBJERR | 对象特定硬件错误 |

### 2.3 调用栈解析

#### 符号解析

```bash
# 使用 addr2line（需要带符号的 so）
aarch64-linux-android-addr2line -e out/symbols/system/lib64/libxxx.so -f -C 0x123456

# 使用 llvm-symbolizer（NDK 自带）
llvm-symbolizer -e out/symbols/system/lib64/libxxx.so 0x123456

# 使用 ndk-stack 批量解析 tombstone
ndk-stack -sym out/symbols/ -dump tombstone_00

# 使用 addr2line 解析 system_server（需要 unstripped 二进制）
addr2line -e out/symbols/system/bin/app_process64 -f -C <addr>
```

#### 调用栈缺失/不完整处理

| 现象 | 原因 | 解决方法 |
|------|------|----------|
| `#00 pc 0000000000000000` | PC 为 0，空函数指针调用 | 检查 x30/LR 寄存器值 |
| 调用栈只有 1-2 帧 | Frame pointer 优化（-fomit-frame-pointer） | 用 `-fno-omit-frame-pointer` 重编或使用 DWARF unwind |
| `#00 pc <addr> /data/app/...libxxx.so` | 应用 native 库 | 使用带符号版本解析 |
| 连续重复帧 | 递归调用导致栈溢出 | 检查栈指针和栈顶地址距离 |
| `<unknown>` | 无符号表 | 用 unstripped 二进制解析 |

### 2.4 常见 Native Crash 模式

#### 模式 1：空指针解引用
```
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x8
backtrace:
  #00 pc 00001234  /system/lib64/libutils.so (RefBase::decStrong+4)
```
- fault addr `0x8` 说明对象指针为 NULL，`decStrong` 访问偏移 8 的成员
- **根因**：对象已被 delete 但仍有 `sp<>` 引用，或对象未初始化就使用

#### 模式 2：Use-After-Free
```
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x7b12345678
backtrace:
  #00 pc 0000abcd  /system/lib64/libbinder.so (Parcel::readInt32+24)
```
- fault addr 看似合法但已释放
- **确认**：检查 `Memory map` 段该地址是否在已 unmap 区域
- **工具**：ASan (`HWASan` on Android)、`GWP-ASan`（Android 11+ 默认启用）

#### 模式 3：栈溢出
```
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x7bffff0000
backtrace:
  #00 pc 00001234  /system/lib64/libxxx.so (recursive_func+16)
  #01 pc 00001234  /system/lib64/libxxx.so (recursive_func+16)
  ...（重复数十行）
```
- 连续相同 PC 的递归帧
- fault addr 在栈 guard page 区域
- **解决**：减少递归深度、增大线程栈大小（`pthread_attr_setstacksize`）

#### 模式 4：TLS/Thread-Local 存储问题
```
signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0xXXXXXXXX
backtrace:
  #00 pc 0000xxxx  /apex/com.android.runtime/lib64/bionic/libc.so (__get_tls+8)
```
- **原因**：在非 bionic 创建的线程中调用需要 TLS 的函数
- **典型场景**：从 C 创建的线程调用 Java/JNI 函数，未通过 `AttachCurrentThread`

### 2.5 HWASan / GWP-ASan / MTE

| 工具 | Android 版本 | 检测能力 | 启用方式 |
|------|-------------|----------|----------|
| ASan | 全版本 | 越界、use-after-free、double free | `android:enableOnBackInvokedCallback=true` + 编译选项 |
| HWASan | Android 10+ (AArch64) | 同 ASan，开销更低 | `clang -fsanitize=hwaddress` |
| GWP-ASan | Android 11+（默认启用） | 抽样检测 use-after-free、heap-buffer-overflow | 系统属性 `persist.debug.gwp_asan.mode` |
| MTE | Android 12+（需硬件支持） | 内存标记，检测越界和 use-after-free | `persist.arm64.mte.enable=1` |

---
