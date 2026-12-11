# 软件与系统集成参考

> 遵守 SKILL.md 的输出语言规范与文档溯源铁律。

## 九、软件设计

### 9.1 Linux LPDDR 驱动架构

```
Linux 内核 LPDDR 子系统：

┌──────────────────────────────────────────────┐
│              Application Space               │
│    /sys/devices/.../memory_controller/       │
└──────────────────┬───────────────────────────┘
                   │ sysfs/debugfs
┌──────────────────┴───────────────────────────┐
│              Linux Kernel                     │
│                                                │
│  ┌───────────────────────────────────────┐    │
│  │    EDAC (Error Detection & Correction)│    │
│  │    - scrubber / patrol scrub          │    │
│  │    - ECC error reporting              │    │
│  └───────────────────────────────────────┘    │
│                                                │
│  ┌───────────────────────────────────────┐    │
│  │    Memory Controller Driver           │    │
│  │    (vendor specific)                  │    │
│  │    - 时序参数配置                      │    │
│  │    - 初始化序列                        │    │
│  │    - DFS 控制                          │    │
│  │    - 训练触发/结果读取                  │    │
│  │    - 低功耗状态管理                    │    │
│  └───────────────────────────────────────┘    │
│                                                │
│  ┌───────────────────────────────────────┐    │
│  │    Clock Framework                    │    │
│  │    - MC 时钟                           │    │
│  │    - PHY PLL 时钟                      │    │
│  │    - DFS 时钟切换                      │    │
│  └───────────────────────────────────────┘    │
│                                                │
│  ┌───────────────────────────────────────┐    │
│  │    Regulator Framework                │    │
│  │    - VDD (Core voltage)               │    │
│  │    - VDDQ (I/O voltage)               │    │
│  │    - VDD2 (I/O voltage, LPDDR5)      │    │
│  │    - VDDQH (High voltage, LPDDR5X)   │    │
│  └───────────────────────────────────────┘    │
│                                                │
│  ┌───────────────────────────────────────┐    │
│  │    Device Tree                        │    │
│  │    - DRAM 频率/时序表                  │    │
│  │    - PHY 配置参数                      │    │
│  │    - 通道/Rank/Bank 描述               │    │
│  │    - 训练参数                           │    │
│  └───────────────────────────────────────┘    │
└───────────────────────────────────────────────┘
```

### 9.2 ATF/BL31 内存初始化

LPDDR 初始化通常在 ARM Trusted Firmware (BL31) 或 Bootloader 阶段完成：

```c
// ATF BL31 中的 LPDDR 初始化流程（伪代码）
void dram_init(struct dram_config *cfg) {
    // 1. 电源使能
    regulator_enable(cfg->vdd);
    regulator_enable(cfg->vddq);
    regulator_enable(cfg->vdd2);

    // 2. 时钟配置
    clk_set_rate(cfg->mc_clk, cfg->target_freq);

    // 3. PHY 复位
    phy_reset_assert();
    udelay(1); // tINIT1
    phy_reset_deassert();
    udelay(5); // tINIT2

    // 4. ZQ 校准
    phy_zq_calibration(ZQ_LONG);

    // 5. MR 编程
    dram_program_mrs(cfg->mr_settings);

    // 6. 训练
    if (cfg->training_enable) {
        dram_do_training(cfg);
    }

    // 7. 验证
    dram_verify(cfg);

    // 8. 上报内存信息给 BL33 / OS
    dram_report_memory(cfg);
}
```

### 9.3 Device Tree 配置

```dts
/* LPDDR 控制器与 PHY */
memory-controller@1000000 {
    compatible = "vendor,lpddr5-mc";
    reg = <0x0 0x1000000 0x0 0x10000>,
          <0x0 0x1010000 0x0 0x10000>;  // MC + PHY 寄存器

    clocks = <&clk_mc>, <&clk_phy_pll>;
    clock-names = "mc", "phy_pll";

    assigned-clocks = <&clk_mc>;
    assigned-clock-rates = <3200000000>;  // 3.2 GHz CK

    regulators {
        vdd-supply = <&reg_vdd>;
        vddq-supply = <&reg_vddq>;
        vdd2-supply = <&reg_vdd2>;
    };

    /* DRAM 时序参数表 */
    dram-timing@3200 {
        compatible = "jedec,lpddr5-6400";
        freq-hz = <3200000000>;
        mr0 = /bits/ 8 <0xa0>;  // BL16, WR=20
        mr1 = /bits/ 8 <0x24>;  // CL=18, WL=12, nWR=8
        mr2 = /bits/ 8 <0x18>;  // RL=24
        mr3 = /bits/ 8 <0x00>;  // DBI off, CRC off
        mr4 = /bits/ 8 <0x00>;
        mr10 = /bits/ 8 <0x00>;
        /* 时序参数 (ps) */
        trcd = <5600>;   // tRCD = 18 nCK @ 312.5ps
        trp = <6560>;    // tRP = 21 nCK
        tras = <13100>;  // tRAS = 42 nCK
        trc = <18750>;   // tRC = 60 nCK
        tfaw = <15600>;  // tFAW = 50 nCK
        trrd = <3125>;   // tRRD = 10 nCK
        trfc = <420000>; // tRFC = 420ns
    };

    /* PHY 训练参数 */
    phy-config {
        wr-level-enable;
        rd-gate-enable;
        rd-center-enable;
        wr-center-enable;
        vrefdq-training-enable;
        ca-training-enable;      // LPDDR5
        wck2ck-training-enable; // LPDDR5
        /* 容限 */
        training-margin = <2>;  // 额外 tap 余量
    };

    status = "okay";
};
```

### 9.4 Linux 内存控制器驱动框架

```c
/* 内存控制器驱动核心结构 */
struct lpddr_mc_driver {
    struct device *dev;
    void __iomem *mc_base;     /* MC 寄存器基地址 */
    void __iomem *phy_base;    /* PHY 寄存器基地址 */

    struct clk *mc_clk;
    struct clk *phy_pll_clk;

    struct regulator *vdd;
    struct regulator *vddq;
    struct regulator *vdd2;

    const struct lpddr_timing *timings;
    const struct lpddr_phy_config *phy_cfg;

    /* DFS 状态 */
    enum lpddr_freq current_freq;
    struct mutex dfs_lock;

    /* 训练 */
    int (*do_training)(struct lpddr_mc_driver *drv);
    int (*read_training_result)(struct lpddr_mc_driver *drv, struct train_result *res);

    /* 低功耗 */
    int (*enter_self_refresh)(struct lpddr_mc_driver *drv);
    int (*exit_self_refresh)(struct lpddr_mc_driver *drv);

    /* 调试 */
    void (*dump_status)(struct lpddr_mc_driver *drv);
};

/* DFS 频率切换 */
int lpddr_dfs_switch(struct lpddr_mc_driver *drv, enum lpddr_freq target_freq) {
    mutex_lock(&drv->dfs_lock);

    /* 1. 停止新请求 */
    mc_disable_requests(drv->mc_base);

    /* 2. 等待当前事务完成 */
    mc_wait_idle(drv->mc_base);

    /* 3. 进入 Power-Down */
    mc_enter_powerdown(drv->mc_base);

    /* 4. 切换 PLL 频率 */
    clk_set_rate(drv->phy_pll_clk, freq_to_clk_rate(target_freq));

    /* 5. PHY 等待 PLL 锁定 */
    phy_wait_pll_lock(drv->phy_base);

    /* 6. 重新训练（可选：增量训练） */
    if (drv->phy_cfg->retrain_on_dfs) {
        drv->do_training(drv);
    }

    /* 7. 退出 Power-Down */
    mc_exit_powerdown(drv->mc_base);

    /* 8. 恢复请求 */
    mc_enable_requests(drv->mc_base);

    drv->current_freq = target_freq;
    mutex_unlock(&drv->dfs_lock);
    return 0;
}

/* sysfs 接口：训练结果查看 */
static ssize_t training_status_show(struct device *dev,
                                      struct device_attribute *attr, char *buf) {
    struct lpddr_mc_driver *drv = dev_get_drvdata(dev);
    struct train_result res;

    drv->read_training_result(drv, &res);

    return sysfs_emit(buf,
        "CA Training:    %s (margin: %d taps)\n"
        "WCK2CK:         %s (offset: %d)\n"
        "Write Level:    %s (margin: %d taps)\n"
        "Read Gate:      %s (margin: %d taps)\n"
        "Read Center:    %s (margin: %d taps)\n"
        "Write Center:   %s (margin: %d taps)\n"
        "VrefDQ:         %s (vref: %d)\n"
        "Overall:        %s\n",
        res.ca_train.pass ? "PASS" : "FAIL", res.ca_train.margin,
        res.wck2ck.pass ? "PASS" : "FAIL", res.wck2ck.offset,
        res.wr_level.pass ? "PASS" : "FAIL", res.wr_level.margin,
        res.rd_gate.pass ? "PASS" : "FAIL", res.rd_gate.margin,
        res.rd_center.pass ? "PASS" : "FAIL", res.rd_center.margin,
        res.wr_center.pass ? "PASS" : "FAIL", res.wr_center.margin,
        res.vrefdq.pass ? "PASS" : "FAIL", res.vrefdq.value,
        res.overall_pass ? "PASS" : "FAIL");
}
```

### 9.5 Linux DVFS 集成

LPDDR 的 DFS 在 Linux 中通常与 CPU DVFS 联动：

```
CPUfreq Governor
    │
    │ CPU 频率变更请求
    ▼
Memory Bandwidth Manager (EMI / MBQ)
    │
    │ 评估内存带宽需求
    ▼
LPDDR DFS Driver
    │
    │ 切换 LPDDR 频率
    ▼
PHY PLL → 新频率
```

Linux 内核框架：
- **devfreq**：用于 LPDDR DFVS 管理的通用框架
- **devfreq passive governor**：跟随 CPUfreq 被动调整
- **devfreq simple_ondemand governor**：基于内存带宽利用率主动调整

```c
/* devfreq 驱动注册 */
static int lpddr_devfreq_probe(struct platform_device *pdev) {
    struct devfreq_dev_profile *profile;
    struct devfreq *df;

    profile = devm_kzalloc(&pdev->dev, sizeof(*profile), GFP_KERNEL);
    profile->initial_freq = initial_freq;
    profile->polling_ms = 200;
    profile->target = lpddr_devfreq_target;   // 频率切换回调
    profile->get_dev_status = lpddr_get_status; // 获取利用率

    df = devm_devfreq_add_device(&pdev->dev, profile,
                                  DEVFREQ_GOV_SIMPLE_ONDEMAND, NULL);
    return PTR_ERR_OR_ZERO(df);
}
```

### 10.2 常见调试问题

| 问题 | 现象 | 排查方向 |
|------|------|----------|
| 训练不收敛 | CA/WCK2CK/Deskew 失败 | SI 仿真、电源完整性、PCB 等长 |
| 读写数据错误 | 随机/固定 bit 错误 | Vref 偏移、训练 margin 不足、温度变化 |
| DFS 失败 | 频率切换后数据错误 | PLL 锁定时间、重新训练、时序参数不匹配 |
| 刷新丢失 | 数据损坏 | tREFI 违例、温度过高、MR4 温度范围 |
| ODT 不匹配 | 信号反射/振铃 | ODT 阻抗值、Rtt_WR/Rtt_RT 配置 |
| 低功耗异常 | 功耗超标 | Power-Down 进入条件、DFS 未生效、VDD2 管理 |
| Rank 识别失败 | DPC 模式异常 | CS_n 寻址、MR 编程顺序 |
| 高温失效率 | 高温下读写错误 | 温度范围 vs 速度等级匹配、刷新频率 |

### 10.3 调试工具与方法

```bash
# ATF BL31 日志
# 查看 DRAM 初始化信息
NOTICE: BL31: DRAM initialization
NOTICE: BL31: DRAM type: LPDDR5X
NOTICE: BL31: DRAM size: 8192 MB
NOTICE: BL31: DRAM freq: 8533 Mbps
NOTICE: BL31: Training results:
NOTICE: BL31:   CA Training:    PASS (margin: 4/3)
NOTICE: BL31:   WCK2CK:         PASS (offset: 2)
NOTICE: BL31:   Write Level:    PASS (margin: 3/2)
NOTICE: BL31:   Read Center:    PASS (margin: 5/4)
NOTICE: BL31:   Write Center:   PASS (margin: 4/3)
NOTICE: BL31:   VrefDQ:         PASS (vref: 42)

# Linux sysfs 查看内存信息
cat /sys/devices/system/memory/block_size_bytes
cat /proc/meminfo
cat /sys/devices/system/memory/*/state

# EDAC 错误查看
cat /sys/devices/system/edac/mc/mc*/ce_count  # 可纠正错误
cat /sys/devices/system/edac/mc/mc*/ue_count  # 不可纠正错误

# devfreq 查看当前 LPDDR 频率
cat /sys/class/devfreq/*/cur_freq
cat /sys/class/devfreq/*/available_frequencies
cat /sys/class/devfreq/*/trans_stat

# PHY 寄存器 dump（厂商特定）
devmem 0x10001000  # MC 寄存器
devmem 0x10101000  # PHY 寄存器
```

### 10.4 内存压力测试

| 工具 | 用途 | 命令 |
|------|------|------|
| memtester | 基本内存测试 | `memtester 1024 1` |
| stressapptest | Google 内存压力测试 | `stressapptest -M 2048 -s 3600` |
| mbw | 内存带宽测试 | `mbw 256` |
| lmbench | 内存延迟测试 | `lat_mem_rd -N 100 512` |
| ARM DS-5 Stream | ARM 平台带宽 | `stream_c.exe` |
| lttng/memtrace | 内存访问追踪 | Linux 内核 trace |

