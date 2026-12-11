# ARM 内存模型与缓存一致性参考

> 遵守 `SKILL.md` 的输出语言规范、术语规范与文档即真理铁律。具体语义必须以 ARM ARM DDI 0487 与目标 Cortex TRM 为准。

## 适用范围

- 分析 AArch64 弱序内存模型；
- 分析 DMB / DSB / ISB 屏障语义；
- 分析 cache、shareability domain 与一致性；
- 分析 stage-1 / stage-2 地址转换；
- 分析页表属性、内存属性与设备内存；
- 分析 Linux 内核中 barrier、原子操作、锁与 DMA 的关系。

## 分析前确认

- ARM ARM 版本；
- CPU 型号与 TRM；
- EL 与安全状态；
- SCTLR_ELx、TCR_ELx、MAIR_ELx 配置；
- 是否启用虚拟化 stage-2；
- 内核版本与架构配置项；
- 外设是否 DMA coherent。

## 弱序内存模型

AArch64 默认允许内存访问重排。分析并发问题时不要假设按程序顺序执行。

必须区分：

- 普通内存（Normal memory）；
- 设备内存（Device memory）；
- cacheable / non-cacheable；
- inner / outer shareable；
- read / write / execute permission；
- gather / reorder / early write acknowledgement 属性。

## 屏障语义

### DMB

用于内存访问顺序约束。分析锁、环形缓冲、生产者/消费者模型时优先确认 DMB 类型与 shareability 域。

### DSB

用于等待先前内存访问对系统可见。分析 DMA、页表修改、cache 维护、设备寄存器访问时重点检查 DSB。

### ISB

用于指令流同步，常见于：

- 修改系统控制寄存器后；
- 异常返回路径；
- 页表/权限切换后；
- self-modifying code。

不要混淆 DMB 与 DSB：前者约束可见顺序，后者等待完成。

## Cache 与一致性

分析时记录：

- cache level；
- inner/outer shareable；
- coherent domain；
- PoU / PoC；
- DMA buffer 是否 coherent；
- cache maintenance 操作；
- 是否使用 ACLE / Linux DMA API。

输出中必须说明一致性结论依赖的硬件配置和软件 API。

## Stage-1 / Stage-2

- Stage-1：VA → IPA / PA，通常由 kernel 管理；
- Stage-2：IPA → PA，通常由 hypervisor 管理；
- VTTBR_EL2、VTCR_EL2 与 HCR_EL2 配置会影响地址转换和内存属性；
- stage-2 属性可能收紧或覆盖 stage-1 行为。

虚拟化场景必须同时分析 stage-1 和 stage-2，不得只看 kernel 页表。

## 常见错误

- 认为所有架构都强序；
- 忽略 Device memory 属性；
- 混淆 DMB/DSB/ISB；
- 忽略 shareability domain；
- 只分析 kernel 页表，不分析 stage-2；
- DMA 场景忽略 cache maintenance 或 IOMMU；
- 未标注 FEAT_MTE / FEAT_LPA 等扩展依赖。

## Linux 内核源码关注点

常见文件：

- `arch/arm64/include/asm/barrier.h`
- `arch/arm64/mm/mmu.c`
- `arch/arm64/include/asm/pgtable.h`
- `arch/arm64/mm/flush.c`
- `kernel/locking/`
- `lib/atomic64.c` / 架构原子实现

结论必须给出源文件、函数、行号和对应 ARM 架构语义。

## 输出要求

- 寄存器/字段使用 ARM 原文名称；
- 明确内存类型、shareability、barrier 类型；
- 对未确认的 SoC 实现写入 `unverified`；
- 不把 Linux API 的抽象语义等同于硬件行为，必须说明映射关系。
