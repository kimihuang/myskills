# 内核 Panic/Oops 参考

> 遵守 SKILL.md 的输出语言规范、术语规范与 Output Contract。

## 三、内核崩溃分析

### 3.1 Panic/Oops 分析

#### ARM64 异常综合征

ARM64 内核崩溃时 `ESR_ELx` 寄存器提供详细的异常信息：

```
ESR_ELx 格式（ISS 部分）：
[31:26] EC - 异常类别
  0b100000 = SError（系统错误）
  0b100001 = WFI/WFE
  0b100010 = HVC
  0b100101 = SVC（系统调用）
  0b100110 = HVC（EL2）
  0b101000 = MCR/MRC（CP15）
  0b110000 = BRK 指令（软件断点）
  0b111100 = 数据中止（lower EL）
  0b111101 = 数据中止（same EL）

数据中止 ISS（DFSC）：
[5:0] DFSC - 数据故障状态码
  0b000000 = Address size fault, level 0
  0b000001 = Address size fault, level 1
  0b000011 = Address size fault, level 3
  0b000100 = Translation fault, level 0
  0b000101 = Translation fault, level 1
  0b000111 = Translation fault, level 3
  0b001100 = Permission fault, level 0
  0b001101 = Permission fault, level 1
  0b001111 = Permission fault, level 3
  0b010000 = Synchronous external abort
  0b010001 = Synchronous tag check fault（MTE）

[9] WnR - Write not Read（1=写操作触发）
[10] CM - Cache maintenance
[11] AR - Acquire/Release semantics
```

**快速查表**：

| Oops 中的描述 | ESR DFSC | 含义 | 常见原因 |
|---------------|----------|------|----------|
| `Unable to handle kernel NULL pointer dereference` | Translation fault, level X | 访问未映射地址 | 空指针/未初始化指针 |
| `Unable to handle kernel paging request at <addr>` | Translation fault | 访问非法虚拟地址 | 野指针/越界 |
| `pgd = <pgd>` 后 `bad address` | Permission fault | 权限不足 | 写只读区域/执行 NX 页 |
| `SError: Asynchronous SError interrupt` | SError | 异步系统错误 | 外设总线错误/ECC 错误 |

#### Oops 日志关键信息提取

```
Unable to handle kernel NULL pointer dereference at virtual address 0000000000000018
Mem abort info:
  ESR = 0x0000000096000006    ← 异常综合征寄存器
  EC = 0x25: DABT (current EL), IL = 32 bits  ← 数据中止，当前 EL
  SET = 0, FnV = 0
  EA = 0, S1PTW = 0
  FSC = 0x06: Translation fault, level 2     ← 二级页表转换故障
  Access = 0x0000000000000018, ... (18)       ← WnR=1，写操作触发
swapper pgd = 000000004xxxxxxx
PC is at my_driver_probe+0x34/0x120           ← 崩溃函数和偏移
LR is at platform_drv_probe+0x48/0x80
pc : [<ffff800010abcd34>]                      ← PC 值
lr : [<ffff800010abcdef34>]                    ← LR 值
...
Call trace:
 my_driver_probe+0x34/0x120
 platform_drv_probe+0x48/0x80
 really_probe+0xd8/0x3a0
 ...
```

**提取步骤**：
1. **故障地址**：`virtual address 0x0000000000000018` — 空指针 + 偏移 0x18
2. **故障类型**：`FSC = 0x06` — Translation fault level 2
3. **操作类型**：`Access = 0x18` WnR=1 — 写操作触发
4. **崩溃函数**：`my_driver_probe+0x34/0x120`
5. **符号解析**：`addr2line -e vmlinux -f -C 0xffff800010abcd34`
6. **调用栈**：从 Call trace 逐帧分析

#### 32-bit ARM (ARMv7) 异常信息

```
8<--- cut here ---
Unable to handle kernel NULL pointer dereference at virtual address 00000000
pgd = (ptrval)
[00000000] *pgd=00000000
Internal error: Oops: 5 [#1] SMP ARM    ← 5 = Translation fault (用户态)，SMP ARM
Modules linked in: my_driver(+) ...
CPU: 0 PID: 1 Comm: swapper Not tainted 5.10.0 #1
Hardware name: My Board
PC is at my_driver_probe+0x20/0x100
LR is at platform_drv_probe+0x3c/0x70
...
Flags: NzCv IRQs on FIQs on Mode SVC_32 ISA ARM
Control: 10c5387d
```

**ARM32 Oops Code 含义**：

| Oops code | 含义 |
|-----------|------|
| 0 | 用户态读，Translation fault |
| 1 | 用户态读，Permission fault |
| 4 | 用户态写，Translation fault |
| 5 | 内核态写，Translation fault |
| 6 | 用户态写，Translation fault (SMP) |
| 7 | 内核态写，Permission fault |
| 8 | 用户态执行，Translation fault |
| 12 | 用户态写，Translation fault (SMP + LPAE) |
| 13 | 内核态写，Translation fault (SMP + LPAE) |

### 3.2 符号解析

```bash
# 使用 vmlinux 解析内核地址（需要 CONFIG_DEBUG_INFO=y）
aarch64-linux-gnu-addr2line -e output/build/linux-custom/vmlinux -f -C <addr>

# 使用 System.map
grep <addr> output/build/linux-custom/System.map

# 使用 /proc/kallsyms（运行时）
cat /proc/kallsyms | grep <func>

# 解析模块地址
# 模块加载地址动态，需从 /proc/modules 获取偏移
cat /proc/modules
# my_driver 16384 0 - Live 0xffffffc00a00000 (O)
aarch64-linux-gnu-addr2line -e my_driver.ko -f -C <offset_from_oops>

# 使用 crash 工具分析 vmcore
crash output/build/linux-custom/vmlinux vmcore
crash> bt          # 崩溃线程堆栈
crash> ps          # 进程列表
crash> kmem -i     # 内核内存信息
crash> struct task_struct <addr>  # 查看结构体
crash> dis <addr>  # 反汇编
```

### 3.3 pstore/ramoops 配置

Buildroot 中启用 pstore：

```kconfig
# 内核配置
CONFIG_PSTORE=y
CONFIG_PSTORE_CONSOLE=y
CONFIG_PSTORE_RAM=y
CONFIG_PSTORE_FTRACE=y
CONFIG_PSTORE_PMSG=y
```

设备树配置：

```dts
reserved-memory {
    ramoops: ramoops@30000000 {
        compatible = "ramoops";
        reg = <0x0 0x30000000 0x0 0x100000>;  /* 1MB 保留内存 */
        record-size = <0x20000>;   /* 128KB per oops record */
        console-size = <0x40000>;  /* 256KB console log */
        ftrace-size = <0x10000>;   /* 64KB ftrace */
        pmsg-size = <0x10000>;     /* 64KB pmsg */
        ecc-size = <16>;           /* ECC 纠错能力 */
    };
};
```

```bash
# 重启后读取崩溃日志
ls /sys/fs/pstore/
# dmesg-ramoops-0    — 内核崩溃日志
# console-ramoops-0  — 控制台输出
# ftrace-ramoops-0   — ftrace 记录
# pmsg-ramoops-0     — pmsg 记录
```
