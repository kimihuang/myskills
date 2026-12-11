# debug-diagnostics

> 来源：原始 `SKILL.md`。范围：启动调试与诊断：常见启动问题排查与调试技巧。

## 六、启动调试与诊断

### 6.1 常见启动问题与排查

| 现象 | 可能原因 | 排查方法 |
|------|---------|---------|
| BL1 无输出 | Boot ROM 未能加载 BL1 | 检查启动介质、Boot 引脚、电源序列 |
| BL2 加载失败 | DDR 未初始化或 FIP 损坏 | 检查 DDR 配置、FIP 完整性、签名验证 |
| BL31 崩溃 | GIC/Generic Timer 配置错误 | 检查 GIC 基地址、Timer 频率、页表配置 |
| U-Boot 无输出 | 串口未初始化或时钟错误 | 检查串口基地址、时钟频率、引脚复用 |
| 内核加载失败 | 内核地址错误或 bootargs 错误 | 检查 loadaddr、fdtaddr、bootargs |
| 设备树不匹配 | DTB 与内核版本不兼容 | 检查 compatible 字符串、DTB 编译选项 |
| PSCI 调用失败 | BL31 PSCI 未正确注册 | 检查 SMC 调用约定、PSCI 版本匹配 |
| Secondary CPU 不启动 | PSCI CPU_ON 失败 | 检查 CPU 电源域、释放地址、MPIDR |
| DDR 初始化失败 | DDR PHY 训练失败 | 检查 DDR 时序参数、电压、温度补偿 |

### 6.2 调试技巧

```
1. 早期启动调试 (无串口可用时)
   ├── GPIO 点灯: 在不同阶段点亮不同 GPIO
   ├── 逻辑分析仪: 捕获启动时序
   └── JTAG 调试器: 设置硬件断点

2. ATF 调试
   ├── LOG_LEVEL=50 (详细日志)
   ├── DEBUG=1 编译选项
   ├── crash 分析: BL31 异常时打印寄存器
   └── FVP (Fixed Virtual Platform) 仿真

3. U-Boot 调试
   ├── CONFIG_LOG=y + log level 8
   ├── bdinfo 命令: 查看板级信息
   ├── md/mw 命令: 内存读写
   ├── fdt 命令: 设备树查看和修改
   ├── mmcinfo/mmc part: MMC 信息
   └── bootm 详细输出: 镜像加载过程

4. 内核早期启动调试
   ├── earlycon=uart8250,mmio32,0xFF000000
   ├── earlyprintk
   ├── ignore_loglevel (打印所有日志)
   └── initcall_debug (打印 initcall 耗时)
```

---
