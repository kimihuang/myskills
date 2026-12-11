# TRACE32 Trace 追踪

> 遵守 SKILL.md 的输出语言规范与注意事项。

## 七、Trace 追踪分析

### 7.1 追踪方法分类

```
TRACE32 支持多种 trace 方法:

1. On-chip Trace Buffer (片上缓冲)
   ├── ETB (Embedded Trace Buffer)
   ├── ETF (Embedded Trace FIFO)
   └── 有限深度，无需额外硬件

2. Trace Port (外部端口)
   ├── 需要 PowerTrace 硬件
   ├── 高速采集 (最高支持 8Gbit/s)
   └── 可采集长时间运行数据

3. Off-chip Trace Memory (外部存储)
   └── PowerTrace 配合大容量存储

4. Program Flow Trace (程序流追踪)
   ├── ETM (Embedded Trace Macrocell)
   ├── PTM (Program Trace Macrocell)
   └── 记录指令执行路径

5. Data Trace (数据追踪)
   └── ITM (Instrumentation Trace Macrocell)
   └── 软件 printf 重定向
```

### 7.2 Trace 配置脚本

```cmm
; ============================================
; Trace 采集配置脚本
; ============================================

; 1. 配置 trace 方法
Trace.METHOD Onchip      ; 使用片上缓冲区
; Trace.METHOD Analyzer  ; 使用 PowerTrace
; Trace.METHOD CAnalyzer ; 使用 CombiProbe

; 2. 自动配置 trace 硬件
Trace.AUTOConfigure

; 3. 配置 ETM (程序流追踪)
ETM.ON
ETM.CONFIG

; 4. 开始采集
Trace.ON
Go                      ; 运行程序

; 5. 停止采集
Break
Trace.OFF

; 6. 分析追踪数据
Trace.List              ; 列出追踪记录
Trace.STATistic         ; 追踪统计 (函数调用次数、覆盖率)
Trace.STATistic.FUNC    ; 函数级统计

; 7. 查看时间线
Trace.PROFILE           ; 性能剖析

; 8. 导出追踪数据
Trace.Export "trace_data.csv" /CSV
```

### 7.3 ITM (printf 重定向) 配置

```cmm
; ============================================
; ITM printf 重定向 (SWO 调试)
; ============================================

; 1. 配置 ITM
ITM.ON
ITM.CLOCK 1.           ; SWO 时钟 (1 MHz)

; 2. 配置 printf 通道 (通道 0)
ITM.Channel.Enable 0
ITM.Channel.Address 0 0

; 3. 开始接收
ITM.Start

; 4. 查看 ITM 输出
ITM.List

; 或者使用 AREA 窗口实时查看 printf 输出
```

---

