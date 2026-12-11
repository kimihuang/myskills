# GDB 远程与嵌入式调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

### 5.1 gdbserver 远程调试

```bash
# 目标板启动 gdbserver
gdbserver :1234 ./my_app             # 启动新进程
gdbserver --attach :1234 <pid>       # attach 到进程
gdbserver --multi :1234              # 多进程模式

# 串口调试
gdbserver /dev/ttyS0 ./my_app

# 开发主机连接
aarch64-linux-gnu-gdb ./my_app
(gdb) set sysroot /path/to/target/rootfs
(gdb) set solib-search-path /path/to/target/libs
(gdb) target remote 192.168.1.100:1234

# 使用 ADB 管道（Android）
adb forward tcp:1234 tcp:1234
(gdb) target remote :1234

# gdbserver 命令行选项
--debug                              # 调试输出
--remote-debug                       # 远程协议调试
--wrapper valgrind --                # 套 valgrind 运行
--once                               # 一次连接后退出
```

### 5.2 交叉调试配置

```bash
# GDB 初始化文件 (.gdbinit)
set architecture aarch64             # 设置架构
set sysroot /opt/sysroot             # 目标根文件系统
set solib-search-path /opt/sysroot/usr/lib:/opt/sysroot/lib
set print pretty on                  # 美化结构体输出
set pagination off                   # 关闭分页
set confirm off                      # 关闭确认

# 自动加载共享库符号
set auto-solib-add on                # 自动加载共享库符号（默认）
set auto-solib-add off               # 按需加载（加速启动）

# 手动加载共享库
sharedlibrary                        # 加载所有共享库符号
sharedlibrary libmy                  # 仅加载匹配的
nosharedlibrary                      # 卸载所有共享库符号
```

### 5.5 QEMU + GDB 调试

```bash
# 启动 QEMU（带 GDB stub）
qemu-system-aarch64 -M virt -cpu cortex-a57 -s -S \
  -kernel Image -dtb virt.dtb -drive file=rootfs.ext4

# -s  : 在 TCP 1234 端口等待 GDB 连接
# -S  : 启动时暂停 CPU

# 开发主机连接
gdb vmlinux
(gdb) target remote :1234
(gdb) break start_kernel
(gdb) continue
```

### 5.6 OpenOCD + GDB（JTAG/SWD）

```bash
# 启动 OpenOCD
openocd -f interface/cmsis-dap.cfg -f target/stm32f4x.cfg

# GDB 连接
arm-none-eabi-gdb firmware.elf
(gdb) target remote :3333            # OpenOCD GDB 端口

# 常用 OpenOCD + GDB 命令
(gdb) monitor reset halt             # 复位并暂停
(gdb) monitor flash write_image erase firmware.elf  # 烧写 Flash
(gdb) monitor verify_image firmware.elf             # 校验
(gdb) load                           # 加载到 RAM
(gdb) break main
(gdb) continue

# 查看外设寄存器
(gdb) monitor mdw 0x40020000         # 读 32 位
(gdb) monitor mww 0x40020000 0x01    # 写 32 位
```

---
