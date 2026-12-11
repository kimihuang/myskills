# ARM 寄存器提取参考

> 遵守 SKILL.md 的输出语言规范、术语规范与文档即真理铁律。

### 2.2 ARM ARM (DDI 0487) 文档结构导航

ARM 架构参考手册 (ARM ARM) 是寄存器信息的**首要和权威来源**。以下是关键章节索引：

```
ARM DDI 0487 (ARM Architecture Reference Manual)

Part A: Application Level (用户空间)
  Chapter A1: AArch64 Application Level Programmers' Model
  Chapter A2: A64 Instruction Set Encoding

Part B: System Level (系统架构)
  Chapter B1: AArch64 System Level Programmers' Model
  Chapter B2: AArch64 Self-hosted Debug ★ 调试寄存器

Part C: Instruction Set Encoding
  Chapter C1-C6: Encoding Structure, Group-List Maps

Part D: System Register ★★★ 核心寄存器参考
  Chapter D1: System Register Fields (寄存器字段定义规范)
    ├── D1.1: Register naming conventions
    ├── D1.2: Register accessibility pseudo-code
    ├── D1.3: Register field descriptions format
    └── D1.4: UNKNOWN/SBZP/RAZ/WI behavior 定义
  Chapter D2: General System Control Registers
    ├── D2.1: SCTLR_EL1/EL2/EL3
    ├── D2.2: ACTLR_ELx (Auxiliary Control)
    └── D2.3: CPUECTLR_ELx (CPU Extended Control)
  Chapter D3: Debug Registers
  Chapter D4: RAS (Reliability, Availability, Serviceability)
  Chapter D5: Statistical Profiling Extension (SPE)
  Chapter D6: Activity Monitors
  Chapter D7: Activity Monitors Extension
  Chapter D8: Trace Registers
  Chapter D9: Performance Monitors (PMU) ★ PMU 事件/寄存器
  Chapter D10: Generic Timer
  Chapter D11: MPAM
  Chapter D12: Base TLB Maintenance  ★ 页表/MMU/TCR/MAIR
  Chapter D13: Pointer Authentication
  Chapter D14: Memory Partitioning and Monitoring (MPAM)
  Chapter D15: SVE
  Chapter D16: NV (Nested Virtualization)

Part E: AArch32 System Register Map

Part F: AArch32 Instruction Set Encoding

Part G: Instruction Set (A64/A32/T16/T32)

Part H: Pseudocode Definition

Part I: Appendixes
  Appendix I1: System Register Index ★★★ 按地址编码排序的完整寄存器索引
  Appendix I2: System Register Mapping
  Appendix J: Pseudocode Index
  Appendix K: Register Accessibility ★ 寄存器访问条件伪代码
  Appendix M: IMPLEMENTATION DEFINED registers 列表
```

### 2.3 寄存器信息提取流程

从 ARM 文档中提取寄存器信息时，严格按以下流程操作：

```
Step 1: 定位寄存器
├── 通过 Appendix I1 (System Register Index) 查找寄存器名
│   └── 获取文档具体章节编号和页码
├── 阅读寄存器定义章节的文本描述
└── 确认寄存器所属的功能分组 (D2/D3/.../D16)

Step 2: 提取寄存器元信息
├── 寄存器全名 (如 "System Control Register (EL1)")
├── 访问编码 (Op0/Op1/CRn/CRm/Op2)
├── 最低异常级别 (EL0/EL1/EL2/EL3 or Secure)
├── 是否存在各 Security state (Secure/Non-secure/Realm/Root)
├── 作用域 (Inner Shareable/Outer Shareable or per-PE)
├── 复位值 (RES0/RES1/IMPLEMENTATION DEFINED/architected value)
└── 依赖的架构特性 (FEAT_*)

Step 3: 逐位域分析
├── 逐行阅读寄存器位域描述表格
├── 提取每个字段的:
│   ├── 字段名称
│   ├── 位范围 (bits[N:M] 或单个 bit[N])
│   ├── 字段类型 (RW/RO/WO/RAZ/WI/RES0/RES1)
│   ├── 复位值
│   ├── 枚举值及含义 (如有)
│   └── 功能描述
├── 注意 IMPLEMENTATION DEFINED 字段 — 标注文档来源
└── 注意 RES0/RES1 字段 — 标注必须写 0 或 1

Step 4: 提取寄存器访问条件伪代码
├── 从 Appendix K 或寄存器定义章节中获取
├── 转换为条件说明:
│   ├── "仅在 EL1 或更高异常级别可访问"
│   ├── "需要 FEAT_MTE 使能"
│   ├── "当 HCR_EL2.E2H=1 时应访问 SCTLR_EL12"
│   └── "在 Secure state 下有额外行为"
└── 确认是否存在陷阱 (trap) 行为

Step 5: 生成 JSON
├── 按标准 JSON Schema 组织数据 (见第三章)
├── 标注文档来源: DDI 0487 版本 + 章节编号 + 页码
└── 标注提取日期和提取者
```
### 2.4 寄存器位域描述格式（ARM ARM 原文格式解析）

ARM 文档中寄存器位域描述的标准格式：

```
SCTLR_EL1, System Control Register (EL1)

Bit fields:
  [63:48]  RES0   - Reserved, RES0
  [47]     M      - MMU enable for EL1&0 stage 1 address translation.
                    When 0, the stage 1 MMU is disabled for EL1&0 translation regime.
                    When 1, the stage 1 MMU is enabled for EL1&0 translation regime.
  [46]     RES0   - Reserved, RES0
  [45:36]  RES0   - Reserved, RES0
  [35:34]  RES0   - Reserved, RES0
  [33:30]  RES1   - Reserved, RES1
  [29:28]  RES0   - Reserved, RES0
  [27]     TCF0   - Tag Check Fault in EL0.
                    0b0: Tag check faults are ignored for accesses at EL0
                    0b1: Tag check faults are enabled for accesses at EL0 synchronously
                    0b10: Reserved
                    0b11: Tag check faults are enabled for accesses at EL0 asynchronously
                    This field is RES0 when FEAT_MTE2 is not implemented.
  [26]     UCI    - Traps EL0 execution of DC CVAU...
  ...
```
### 3.1 顶层 Schema

```json
{
    "$schema": "https://arm-expert/schemas/register-set.json",
    "$id": "https://arm-expert/schemas/arm-register.schema.json",
    "title": "ARM Register Set Schema",
    "description": "ARM 系统寄存器集合的标准化 JSON 表示，所有数据均来源于 ARM 官方文档，不包含推测信息。",
    "type": "object",
    "required": [
        "metadata",
        "registers"
    ],
    "properties": {
        "metadata": {
            "type": "object",
            "description": "文档集的元信息",
            "required": ["source_document", "version", "extraction_date"],
            "properties": {
                "source_document": {
                    "type": "string",
                    "description": "源文档标题",
                    "example": "ARM DDI 0487 K.a — ARM Architecture Reference Manual for A-profile architecture"
                },
                "document_version": {
                    "type": "string",
                    "description": "文档版本号",
                    "example": "K.a"
                },
                "document_release_date": {
                    "type": "string",
                    "description": "文档发布日期",
                    "example": "2025-03"
                },
                "extraction_date": {
                    "type": "string",
                    "format": "date",
                    "description": "寄存器信息提取日期"
                },
                "extracted_by": {
                    "type": "string",
                    "description": "提取者或工具名称"
                },
                "architecture_version": {
                    "type": "string",
                    "description": "所覆盖的架构版本",
                    "example": "ARMv9.4-A"
                },
                "register_count": {
                    "type": "integer",
                    "description": "本次提取的寄存器总数"
                },
                "coverage_scope": {
                    "type": "string",
                    "description": "覆盖范围说明",
                    "example": "General System Control Registers (Chapter D2)"
                },
                "notes": {
                    "type": "string",
                    "description": "提取过程中的注意事项"
                }
            }
        },
        "registers": {
            "type": "array",
            "description": "寄存器数组",
            "items": {
                "$ref": "#/definitions/register"
            }
        }
    },
    "definitions": {
        "register": {
            "type": "object",
            "required": [
                "name",
                "full_name",
                "access_encoding",
                "bit_width",
                "fields"
            ],
            "properties": {
                "name": {
                    "type": "string",
                    "description": "寄存器助记符名称",
                    "example": "SCTLR_EL1"
                },
                "full_name": {
                    "type": "string",
                    "description": "寄存器完整名称",
                    "example": "System Control Register (EL1)"
                },
                "description": {
                    "type": "string",
                    "description": "寄存器功能描述"
                },
                "access_encoding": {
                    "type": "object",
                    "description": "MRS/MSR 访问编码",
                    "required": ["op0", "op1", "CRn", "CRm", "op2"],
                    "properties": {
                        "op0": { "$ref": "#/definitions/encoding_value" },
                        "op1": { "$ref": "#/definitions/encoding_value" },
                        "CRn": { "$ref": "#/definitions/encoding_value" },
                        "CRm": { "$ref": "#/definitions/encoding_value" },
                        "op2": { "$ref": "#/definitions/encoding_value" }
                    }
                },
                "bit_width": {
                    "type": "integer",
                    "description": "寄存器位宽",
                    "enum": [32, 64]
                },
                "width_variant": {
                    "type": "string",
                    "description": "位宽变化说明（如有架构版本差异）",
                    "example": "64-bit in AArch64, 32-bit in AArch32 (SCTLR)"
                },
                "lowest_accessible_el": {
                    "type": "string",
                    "description": "可访问的最低异常级别",
                    "enum": ["EL0", "EL1", "EL2", "EL3", "EL0 (RW)", "EL1 (RW)", "N/A"]
                },
                "access_condition": {
                    "type": "string",
                    "description": "访问条件伪代码或自然语言描述",
                    "example": "Accessible at EL1 and higher. Trapped by HCR_EL2.TIDCP."
                },
                "security_states": {
                    "type": "array",
                    "description": "存在该寄存器的 Security state",
                    "items": {
                        "type": "string",
                        "enum": ["Secure", "Non-secure", "Realm", "Root"]
                    }
                },
                "scope": {
                    "type": "string",
                    "description": "寄存器作用域",
                    "enum": ["per-PE", "per-core", "per-cluster", "per-system", "per-thread"]
                },
                "reset_value": {
                    "type": "string",
                    "description": "复位值，IMPLEMENTATION DEFINED 的字段标注",
                    "example": "0x30C50838 (architected bits), bits [63:32] IMPLEMENTATION DEFINED"
                },
                "architecture_features": {
                    "type": "array",
                    "description": "依赖的架构特性",
                    "items": {
                        "type": "string"
                    },
                    "example": ["FEAT_MTE2", "FEAT_BTI"]
                },
                "document_reference": {
                    "type": "object",
                    "description": "文档引用信息",
                    "required": ["document", "chapter", "page"],
                    "properties": {
                        "document": {
                            "type": "string",
                            "example": "DDI 0487 K.a"
                        },
                        "section": {
                            "type": "string",
                            "example": "D2.1"
                        },
                        "page": {
                            "type": "string",
                            "example": "D2-3456"
                        },
                        "subsection": {
                            "type": "string",
                            "description": "更精确的子章节引用",
                            "example": "D2.1.2"
                        }
                    }
                },
                "fields": {
                    "type": "array",
                    "description": "位域定义数组",
                    "items": {
                        "$ref": "#/definitions/bitfield"
                    }
                },
                "aliases": {
                    "type": "array",
                    "description": "寄存器别名（如在不同异常级别的同名寄存器）",
                    "items": {
                        "type": "string"
                    },
                    "example": ["SCTLR_EL12", "SCTLR_EL2"]
                }
            }
        },
        "bitfield": {
            "type": "object",
            "required": ["bit_range", "name", "type"],
            "properties": {
                "bit_range": {
                    "type": "string",
                    "description": "位范围",
                    "pattern": "^(bits\\[\\d+:\\d+\\]|bit\\[\\d+\\])$",
                    "example": "bits[63:48]"
                },
                "name": {
                    "type": "string",
                    "description": "字段助记符",
                    "example": "TIDCP"
                },
                "full_name": {
                    "type": "string",
                    "description": "字段完整名称（来自文档中的字段表头）"
                },
                "type": {
                    "type": "string",
                    "description": "字段访问类型",
                    "enum": [
                        "RW", "RO", "WO", "RAZ", "RAO", "WI",
                        "RES0", "RES1",
                        "IMPLEMENTATION DEFINED",
                        "IMP DEF (RW)", "IMP DEF (RO)",
                        "RES0 (requires res0)", "RES1 (requires res1)",
                        "RW (conditional)", "RO (conditional)"
                    ]
                },
                "reset_value": {
                    "type": "string",
                    "description": "复位值",
                    "example": "0b0"
                },
                "description": {
                    "type": "string",
                    "description": "字段功能描述"
                },
                "enum_values": {
                    "type": "array",
                    "description": "枚举值定义（当字段有明确编码时）",
                    "items": {
                        "type": "object",
                        "required": ["value", "meaning"],
                        "properties": {
                            "value": {
                                "type": "string",
                                "description": "枚举值",
                                "example": "0b00"
                            },
                            "meaning": {
                                "type": "string",
                                "description": "含义",
                                "example": "All tag check faults disabled"
                            },
                            "condition": {
                                "type": "string",
                                "description": "该枚举值有效的条件",
                                "example": "When FEAT_MTE2 is implemented"
                            }
                        }
                    }
                },
                "architecture_feature": {
                    "type": "string",
                    "description": "控制该字段存在性的架构特性",
                    "example": "FEAT_MTE2"
                },
                "notes": {
                    "type": "string",
                    "description": "额外说明（如 IMPLEMENTATION DEFINED 实现选项）"
                }
            }
        },
        "encoding_value": {
            "type": "object",
            "required": ["value", "width"],
            "properties": {
                "value": {
                    "type": "string",
                    "description": "二进制编码值",
                    "example": "0b11"
                },
                "width": {
                    "type": "integer",
                    "description": "编码字段宽度",
                    "example": 2
                },
                "hex": {
                    "type": "string",
                    "description": "十六进制表示",
                    "example": "0x3"
                }
            }
        }
    }
}
```
### 3.2 JSON 输出示例（SCTLR_EL1 完整寄存器）

以下是 SCTLR_EL1 完整寄存器 JSON 输出的实际示例，**所有数据必须从 ARM DDI 0487 文档中逐字段提取**：

```json
{
    "metadata": {
        "source_document": "ARM DDI 0487 K.a — ARM Architecture Reference Manual for A-profile architecture",
        "document_version": "K.a",
        "document_release_date": "2025-03",
        "extraction_date": "2025-07-29",
        "architecture_version": "ARMv9.4-A",
        "register_count": 1,
        "coverage_scope": "SCTLR_EL1 — System Control Register (EL1)",
        "notes": "This register includes fields controlled by multiple architecture features. Fields controlled by FEAT_* are annotated. IMPLEMENTATION DEFINED fields are marked explicitly. The reset value for architected fields is based on architecture specification; implementation-specific fields may vary."
    },
    "registers": [
        {
            "name": "SCTLR_EL1",
            "full_name": "System Control Register (EL1)",
            "description": "Provides top-level control of the system at EL1, including MMU configuration, cacheability, alignment checking, and access control for various architecture features.",
            "access_encoding": {
                "op0": { "value": "0b11", "width": 2, "hex": "0x3" },
                "op1": { "value": "0b000", "width": 3, "hex": "0x0" },
                "CRn": { "value": "0b0001", "width": 4, "hex": "0x1" },
                "CRm": { "value": "0b0000", "width": 4, "hex": "0x0" },
                "op2": { "value": "0b000", "width": 3, "hex": "0x0" }
            },
            "bit_width": 64,
            "width_variant": "64-bit in AArch64 state. 32-bit in AArch32 state (SCTLR accessed as CP15 SCTLR). The AArch32 SCTLR has different field bit positions and is documented separately in Part E.",
            "lowest_accessible_el": "EL1",
            "access_condition": "Accessible at EL1 and higher. Access at EL2 is trapped to EL2 when HCR_EL2.TIDCP is set. When EL2 is implemented and enabled in Non-secure state, execution in EL1 of MRS or MSR of SCTLR_EL1 can be trapped to EL2 by HCR_EL2.TIDCP.",
            "security_states": ["Secure", "Non-secure", "Realm", "Root"],
            "scope": "per-PE",
            "reset_value": "Architected reset: 0x30C50838 (bits [63:32] are IMPLEMENTATION DEFINED). See individual field descriptions for reset behavior.",
            "architecture_features": [
                "FEAT_MTE",
                "FEAT_MTE2",
                "FEAT_BTI",
                "FEAT_PAuth",
                "FEAT_IESB",
                "FEAT_LS64_V",
                "FEAT_LS64_ACCDATA",
                "FEAT_TME",
                "FEAT_SPE",
                "FEAT_WFxT",
                "FEAT_TWED",
                "FEAT_TTCNP",
                "FEAT_ATS1A",
                "FEAT_TIDCP1",
                "FEAT_TIDCP2",
                "FEAT_UAO",
                "FEAT_nTLBPA",
                "FEAT_CSV2_3"
            ],
            "document_reference": {
                "document": "DDI 0487 K.a",
                "section": "D2.1",
                "page": "D2-3423",
                "subsection": "D2.1.1"
            },
            "aliases": ["SCTLR_EL12", "SCTLR_EL2"],
            "fields": [
                {
                    "bit_range": "bits[63:48]",
                    "name": "RES0",
                    "type": "RES0 (requires res0)",
                    "reset_value": "0x0000",
                    "description": "Reserved, RES0. Must be written as 0. Reads return 0."
                },
                {
                    "bit_range": "bit[47]",
                    "name": "TIDCP",
                    "full_name": "Trap IMPLEMENTATION DEFINED functionality, or access to TIDCP registers",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "Traps execution of IMPLEMENTATION DEFINED instructions, accesses to IMPLEMENTATION DEFINED registers, and aspects of IMPLEMENTATION DEFINED functionality to EL2.",
                    "enum_values": [
                        { "value": "0b0", "meaning": "This control does not cause any instructions, registers, or functionality to be trapped" },
                        { "value": "0b1", "meaning": "Traps execution of IMPLEMENTATION DEFINED instructions and functionality" }
                    ],
                    "architecture_feature": "FEAT_TIDCP1"
                },
                {
                    "bit_range": "bit[29]",
                    "name": "UCI",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "Traps EL0 execution of DC CVAU, DC CIVAC, DC CVAC, and IC IVAU instructions to EL1, when EL0 is executing in AArch64 state.",
                    "enum_values": [
                        { "value": "0b0", "meaning": "This control does not cause any cache maintenance instructions to be trapped" },
                        { "value": "0b1", "meaning": "DC CVAU, DC CIVAC, DC CVAC, and IC IVAU executed at EL0 are trapped to EL1" }
                    ]
                },
                {
                    "bit_range": "bits[27:26]",
                    "name": "TCF0",
                    "full_name": "Tag Check Fault in EL0",
                    "type": "RW",
                    "reset_value": "0b00",
                    "description": "Controls whether tag check faults are generated for MTE tag mismatches in accesses from EL0.",
                    "enum_values": [
                        { "value": "0b00", "meaning": "Tag check faults are ignored for accesses at EL0", "condition": "Always valid" },
                        { "value": "0b01", "meaning": "Tag check faults are enabled for accesses at EL0 synchronously", "condition": "When FEAT_MTE2 is implemented" },
                        { "value": "0b10", "meaning": "Reserved", "condition": "When FEAT_MTE2 is implemented" },
                        { "value": "0b11", "meaning": "Tag check faults are enabled for accesses at EL0 asynchronously", "condition": "When FEAT_MTE2 is implemented" }
                    ],
                    "architecture_feature": "FEAT_MTE2",
                    "notes": "This field is RES0 when FEAT_MTE2 is not implemented."
                },
                {
                    "bit_range": "bit[12]",
                    "name": "I",
                    "full_name": "Instruction cache enable",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "Enables instruction caches at EL1 and EL0. When 0, all instruction accesses from stage 1 of the EL1&0 translation regime are treated as Non-cacheable.",
                    "enum_values": [
                        { "value": "0b0", "meaning": "Instruction caches disabled" },
                        { "value": "0b1", "meaning": "Instruction caches enabled" }
                    ]
                },
                {
                    "bit_range": "bit[2]",
                    "name": "C",
                    "full_name": "Cache enable",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "Enables data and unified caches at EL1 and EL0."
                },
                {
                    "bit_range": "bit[1]",
                    "name": "A",
                    "full_name": "Alignment check enable",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "When 1, enables alignment fault checking at EL1 and EL0."
                },
                {
                    "bit_range": "bit[0]",
                    "name": "M",
                    "full_name": "MMU enable",
                    "type": "RW",
                    "reset_value": "0b0",
                    "description": "When 0, the stage 1 MMU is disabled for EL1&0 translation regime. When 1, the stage 1 MMU is enabled for EL1&0 translation regime."
                }
            ]
        }
    ]
}
```

### 4.1 单寄存器提取与输出

```
用户请求: "帮我提取 SCTLR_EL1 寄存器的完整信息并输出为 JSON"

工作流:
1. 确认文档来源
   ├── 系统寄存器 → DDI 0487 (ARM ARM)
   ├── IMPLEMENTATION DEFINED → DDI 0406 (TRM)
   └── 中断控制器 → IHI 0069 (GIC)

2. 查阅文档获取寄存器信息
   ├── 通过 Appendix I1 快速定位
   ├── 阅读详细章节的寄存器描述
   └── 记录所有位域信息

3. 生成 JSON 文件
   ├── 使用 Write 工具创建 <register_name>.json
   ├── 严格按照 Schema 填充数据
   └── 确保每个字段都有文档引用标注

4. 输出确认
   ├── 检查字段数量与文档一致
   ├── 确认枚举值无遗漏
   └── 标注所有 IMPLEMENTATION DEFINED/UNKNOWN/RES0/RES1
```
### 4.2 批量寄存器提取

```
批量提取流程:
1. 确认提取范围
   ├── 按功能分组提取 (如 PMU 寄存器、TCR/TTBR/MAIR)
   ├── 按文档章节提取 (如 Chapter D10 Generic Timer)
   └── 按架构特性提取 (如 FEAT_MTE 相关寄存器)

2. 输出文件组织
   registers/
   ├── metadata.json              # 提取元信息
   ├── system_control/            # 系统控制寄存器
   │   ├── SCTLR_EL1.json
   │   ├── SCTLR_EL2.json
   │   └── SCTLR_EL3.json
   ├── mmu/                       # MMU/页表寄存器
   │   ├── TTBR0_EL1.json
   │   ├── TTBR1_EL1.json
   │   ├── TCR_EL1.json
   │   └── MAIR_EL1.json
   ├── exception/                 # 异常/中断寄存器
   │   ├── VBAR_EL1.json
   │   ├── ESR_EL1.json
   │   ├── FAR_EL1.json
   │   └── ELR_EL1.json
   └── feature/                   # 特性相关
       └── mte/
           ├── TFSR_EL1.json
           ├── TFSRE0_EL1.json
           ├── RGSR_EL1.json
           └── GCR_EL1.json
```
### 4.4 常见寄存器访问编码速查

| 编码字段 | 位宽 | 说明 |
|----------|------|------|
| Op0 | 2 bits | AArch64: 通常 0b11 (11 = AArch64 system instruction) |
| Op1 | 3 bits | 异常级别: 0b000=EL1, 0b100=EL2, 0b110=EL3 |
| CRn | 4 bits | Coprocessor 寄存器编号 |
| CRm | 4 bits | Coprocessor 寄存器编号 |
| Op2 | 3 bits | 操作子编码 |

示例: SCTLR_EL1 = {op0: 0b11, op1: 0b000, CRn: 0b0001, CRm: 0b0000, op2: 0b000}
