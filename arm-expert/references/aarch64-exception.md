# AArch64 异常与中断参考

> 遵守 `SKILL.md` 的输出语言规范、术语规范与文档即真理铁律。具体字段和编码必须以 ARM ARM DDI 0487 与目标 Cortex TRM 为准。

## 适用范围

- 分析 AArch64 exception level（EL0/EL1/EL2/EL3）切换；
- 分析 synchronous exception、IRQ、FIQ、SError；
- 分析异常向量表、ESR_ELx、ELR_ELx、SPSR_ELx；
- 分析 GIC/中断路由与虚拟化异常；
- 解读 kernel exception entry/exit 代码路径。

## 分析前确认

- ARM ARM 版本；
- CPU 型号与 TRM；
- 当前 EL 与是否启用 EL2/EL3；
- SCTLR_ELx / SCR_ELx / HCR_ELx 等关键配置；
- GIC 版本与中断路由配置；
- 内核版本与异常入口源文件。

未确认版本时，所有位域和字段编码必须标注“待按文档确认”。

## 异常分类

### Synchronous exception

常见来源：

- undefined instruction；
- data abort / instruction abort；
- permission fault；
- alignment fault；
- svc/hvc/smc；
- breakpoint / watchpoint。

分析时记录：

- 异常发生 EL；
- target EL；
- ESR_ELx.EC 与 ISS；
- ELR_ELx 指向的指令地址；
- FAR_ELx（若适用）；
- 页表/权限状态。

### IRQ / FIQ

分析路径：

1. 中断源与 GIC 路由；
2. IRQ/FIQ 是否屏蔽（DAIF）；
3. 当前 EL 与目标 EL；
4. vector entry；
5. 内核 irq handler；
6. EOI 与中断优先级恢复。

FIQ 分析必须确认 SCR_EL3.FIQ 与路由目标，不同配置下行为不同。

### SError

SError 是不精确的异步异常。分析时不要直接把 ESR 指向的指令当作唯一根因，必须结合：

- 系统错误来源；
- 内存/互连错误状态寄存器；
- RAS 扩展；
- 时序上下文和中断屏蔽窗口。

## 异常向量

AArch64 每个 EL 有 4 类向量，每类对应当前 EL 与使用 SP0/SPx 的组合：

- Current EL with SP0；
- Current EL with SPx；
- Lower EL using AArch64；
- Lower EL using AArch32。

分析内核异常入口时，先确认 VBAR_ELx 和入口偏移，再做源码映射。

## 与 Linux 内核源码的对应

常见入口文件：

- `arch/arm64/kernel/entry.S`
- `arch/arm64/kernel/entry-common.c`
- `arch/arm64/mm/fault.c`
- `drivers/irqchip/irq-gic-v3.c`
- `arch/arm64/kvm/`

输出时必须给出：

- 源文件；
- 函数或汇编标签；
- 行号范围；
- 与架构寄存器/字段的对应关系。

## 常见错误

- 未确认 EL/安全状态就解释寄存器；
- 把 ESR_EL1 与 ESR_EL2/EL3 混用；
- 忽略 HCR/SCR 路由配置；
- 把 SError 当 synchronous exception 处理；
- 未标注 FEAT_* 依赖；
- 用旧版 ARM ARM 的字段解释新版 SoC。

## 输出要求

- 结论必须引用 ARM ARM 章节或 target TRM；
- 给出寄存器全名、EL 后缀、访问编码；
- 字段使用原文名称，中文解释放在其后；
- 不确定项写入 `unverified`。
