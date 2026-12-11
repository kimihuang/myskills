# ARM XML 寄存器源参考

> 遵守 SKILL.md 的输出语言规范、术语规范与文档即真理铁律。注意 XML JSON schema 与 PDF 提取 schema 不同，必须标注来源。

### 4.5 ARM XML 寄存器文件读取

ARM 提供官方的系统寄存器 XML 文件（位于 `SysReg_xml_A_profile_*` 目录），这些 XML 文件由 ARM 工具自动生成，包含架构参考手册中的寄存器完整定义，是寄存器信息的最权威来源之一。

#### 4.5.1 XML 文件目录结构

```
SysReg_xml_A_profile_FAT-YYYY-MM/
├── registers.dtd              # XML DTD 定义
├── one_register.xsl           # 样式表
├── AArch64-sctlr_el1.xml      # 单个寄存器文件（命名格式: AArch64-<name>.xml）
├── AArch64-far_el1.xml
├── AArch64-tcr_el1.xml
├── AArch64-mair_el1.xml
├── AArch64-ttbr0_el1.xml
├── AArch64-esr_el1.xml
├── AArch64-pmu_*.xml          # PMU 寄存器
├── AArch32-*.xml              # AArch32 寄存器
└── ...
```

文件名格式: `<ExecutionState>-<reg_name_lowercase>.xml`

#### 4.5.2 XML 元素结构解析

ARM XML 寄存器文件的顶层结构：

```
<register_page>
  <registers>
    <register execution_state="AArch64" is_register="True">
        
      <reg_short_name>FAR_EL1</reg_short_name>           ← 寄存器助记符
      <reg_long_name>Fault Address Register (EL1)</reg_long_name>  ← 完整名称
      <reg_condition otherwise="UNDEFINED">               ← 存在条件
        when FEAT_AA64 is implemented
      </reg_condition>
      <reg_reset_value></reg_reset_value>                 ← 复位值（可为 UNKNOWN）
      
      <reg_mappings>                                       ← AArch32 映射
        <reg_mapping>
          <mapped_name filename="AArch32-dfar.xml">DFAR</mapped_name>
          <mapped_type>Architectural</mapped_type>
          <mapped_execution_state>AArch32</mapped_execution_state>
          <mapped_from_startbit>31</mapped_from_startbit>
          <mapped_from_endbit>0</mapped_from_endbit>
          ...
        </reg_mapping>
      </reg_mappings>
      
      <reg_purpose>                                        ← 寄存器功能描述
        <purpose_text>
          <para>Holds the faulting Virtual Address for all synchronous 
          Instruction Abort exceptions, Data Abort exceptions...</para>
        </purpose_text>
      </reg_purpose>
      
      <reg_groups>
        <reg_group>Exception</reg_group>                   ← 分组标签
      </reg_groups>
      
      <reg_attributes>                                     ← 寄存器属性
        <attributes_text>
          <para>FAR_EL1 is a 64-bit register.</para>
        </attributes_text>
      </reg_attributes>
      
      <reg_fieldsets>                                      ← 位域定义
        <fields id="fieldset_0" length="64">               ← 字段集（位宽）
          <field id="fieldset_0-63_0">
            <field_name>VA</field_name>                    ← 位域名称
            <field_shortdesc>...</field_shortdesc>         ← 简短描述
            <field_msb>63</field_msb>                      ← 最高位
            <field_lsb>0</field_lsb>                       ← 最低位
            <field_description order="before">
              <para>详细功能描述...</para>                  ← 完整描述（多段落）
            </field_description>
            <field_resets>                                 ← 复位值
              <field_reset reset_type="Warm">
                <field_reset_standard_text>AU</field_reset_standard_text>
                <!-- AU = Architecturally UNKNOWN -->
              </field_reset>
            </field_resets>
          </field>
        </fields>
        
        <reg_fieldset length="64">                         ← 字段布局
          <fieldat id="fieldset_0-63_0" msb="63" lsb="0"/>
        </reg_fieldset>
      </reg_fieldsets>
      
      <access_mechanisms>                                  ← 访问方法
        <access_mechanism accessor="MRS FAR_EL1" type="SystemAccessor">
          <encoding>
            <access_instruction>MRS &lt;Xt&gt;, FAR_EL1</access_instruction>
            <enc n="op0" v="0b11"/>                        ← 访问编码 Op0
            <enc n="op1" v="0b000"/>                       ← 访问编码 Op1
            <enc n="CRn" v="0b0110"/>                      ← 访问编码 CRn
            <enc n="CRm" v="0b0000"/>                      ← 访问编码 CRm
            <enc n="op2" v="0b000"/>                       ← 访问编码 Op2
          </encoding>
          <access_permission>                              ← 访问伪代码
            <ps name="MRS" secttype="access_permission">
              <pstext>if !IsFeatureImplemented(FEAT_AA64) then...</pstext>
            </ps>
          </access_permission>
        </access_mechanism>
        <access_mechanism accessor="MSRregister FAR_EL1" type="SystemAccessor">
          ...
        </access_mechanism>
      </access_mechanisms>
      
    </register>
  </registers>
  <timestamp>2026-06-24 17:12:14</timestamp>
  <commit_id>2026-06_rel</commit_id>                       ← 文档版本标识
</register_page>
```
### 4.6 XML 到 JSON 转换 — 目标格式规范

将 ARM XML 寄存器文件转换为目标 JSON 格式时，遵循以下格式规范。该格式面向中文技术读者，要求描述**完整、详细且准确**。

#### 4.6.1 目标 JSON 结构

```json
{
  "category": "cpu",
  "label": "CPU",
  "description": "Arm A-profile CPU 系统寄存器",
  "registers": [
    {
      "name": "SCTLR_EL1",
      "fullName": "System Control Register (EL1)",
      "address": "0x0010",
      "width": 64,
      "description": "寄存器整体功能的中文描述。",
      "fields": [
        {
          "name": "TIDCP",
          "bits": "63",
          "access": "RES0",
          "description": "完整详细的中文描述，包含：FEAT_*条件、功能行为、枚举值、与其他寄存器的关联、RES0条件等。"
        }
      ]
    }
  ]
}
```

#### 4.6.2 XML 到 JSON 字段映射表

| JSON 字段 | 来源 XML 元素 | 转换规则 |
|-----------|-------------|---------|
| `name` | `<reg_short_name>` | 直接使用原文 |
| `fullName` | `<reg_long_name>` | 直接使用原文（保留英文） |
| `address` | `<enc n="CRn" v="..."/>` | 从第一个 access_mechanism 的 encoding 中提取 CRn 值。格式：`0x` + 4位十六进制（如 `0x0010`）。详细计算见 4.6.3 |
| `width` | `<fields length="...">` | 提取 fields 元素的 `length` 属性值 |
| `description` | `<reg_purpose>` + `<reg_attributes>` | 将 `<purpose_text>` 和 `<attributes_text>` 中的所有 `<para>` 内容翻译/整理为完整的中文描述 |
| `fields[].name` | `<field_name>` | 直接使用原文。与 `reg_short_name` 相同的全大写简写保持原文 |
| `fields[].bits` | `<field_msb>` + `<field_lsb>` | 若 MSB==LSB：`"N"`；若 MSB>LSB：`"MSB:LSB"`（如 `"49:46"`） |
| `fields[].access` | 从 `<field_description>` 和 `<reg_condition>` 推理 | 常见值：`"RO"`, `"RW"`, `"RES0"`, `"RES1"`。注意：此为 ARM XML 中的实际语义访问类型，严格基于解析结果 |
| `fields[].description` | `<field_description>` + `<field_shortdesc>` | **核心要求**：将 XML 中的 `<field_description>` 所有 `<para>` 翻译整理为完整详细的中文描述，不得遗漏信息。格式见 4.6.4 |

#### 4.6.3 address 字段计算

`address` 字段从 XML 的 `<encoding>` 元素中提取，使用第一个 `<access_mechanism>` 中的编码值计算（通常是 `MRS` 访问器）：

```
address = "0x" + CRn 的十六进制字符串（4位十六进制）
```

示例：
- SCTLR_EL1: CRn=0b0001 → `"0x0001"` 

注意：地址的具体编码方案应与现有项目的约定保持一致，参照已有 JSON 文件中的 address 格式。

#### 4.6.4 位域 description 编写规范（核心要求）

**这是转换质量的核心决定因素。** 每个位域的描述必须完整、详细且准确：

**1. 结构规范**：

```
[当 FEAT_XXX 实现时] <完整中文功能描述>。<枚举值详细说明，格式: [0b0: 含义; 0b1: 含义; ...]>；否则为 res0
```

**2. 要素要求**（按顺序）：

| 要素 | 来源 | 要求 | 示例 |
|------|------|------|------|
| FEAT_* 条件 | `<reg_condition>`, `<field_description>` 中的条件文本 | 以 `[当 FEAT_XXX 实现时]` 开头。依赖多个特性时，应明确说明，如 `[当 FEAT_MTE2 或 FEAT_VMTETC 实现时]` | `[当 FEAT_MTE_STORE_ONLY 实现时]` |
| 字段功能简述 | `<field_shortdesc>` + `<field_description>` 核心语义 | 翻译为中文，保持精确的架构语义 | `仅存储标记检查 (Tag Checking Store Only)` |
| 详细行为描述 | `<field_description>` 的所有 `<para>` 段落 | **逐段翻译，不得遗漏**。包括：与其他寄存器的交互、EXCEPT级别行为差异、特殊HLV情况、隐含条件、上下文切换注意事项 | `当 FEAT_VMTETC 实现且满足所有条件时，此字段有效值为 1` |
| 枚举值 | `<field_description>` 中的编码含义 | 使用 `[0bXX: 中文含义; ...]` 格式。每个枚举值必须包含完整的条件/行为说明 | `[0b0: 此字段不影响 Tag Checking； 0b1: EL1 执行指令产生的显式内存读效果不进行标记检查。]` |
| RES0/UNKNOWN 条件 | `<field_description>` + `<reg_condition>` | 以 `；否则为 res0` 结尾（或 `；否则为 UNKNOWN`） | `；否则为 res0` |

**3. 特殊情况处理**：

| 情况 | 描述格式 |
|------|---------|
| 无条件存在的字段（无 FEAT_* 前缀） | 直接以功能描述开头，如 `"EL1&0 Stage-1 地址翻译的 MMU 使能。"` |
| 字段对多个异常级别有不同行为 | 逐 EL 描述，如 `"当 HCR_EL2.{E2H,TGE} 的有效值不是 {1,1} 时，...。当 HCR_EL2.{E2H,TGE} 有效值为 {1,1} 时，此位不影响 EL0 执行。"` |
| 字段与 TLB 缓存行为相关 | 添加 `"此位允许在 TLB 中缓存。"` |
| 字段值受其他寄存器影响 | 明确说明影响关系和条件，如 `"当 HCR_EL2.DC 的有效值为 1, PE 忽略此位。"` |
| AArch32 映射字段 | 参考 `<reg_mappings>` 中的映射信息，说明 AArch64/AArch32 对应关系 |
| IMPLEMENTATION DEFINED 行为 | 完整引用原文档中的 IMP DEF 说明，标注 `IMPLEMENTATION DEFINED` |
| CONSTRAINED UNPREDICTABLE 行为 | 标注 `CONSTRAINED UNPREDICTABLE` |
| UNKNOWN 复位值 | 注明 `"复位值: Architecturally UNKNOWN"` |
| 保留字段 (RES0/RES1) | 描述为 `"保留，RES0。"` 或 `"保留，RES1。"` |

**4. 描述语言风格**：
- 全角中文标点（使用 `，` `。` `；` `：` 而非英文标点）
- 专业术语保持英文原文（如 IMPLEMENTATION DEFINED、Undefined、MRS/MSR 等）
- 寄存器名/字段名保持原文
- 数值保持原文格式（0b/0x）
- **不得遗漏原始 XML 描述中的任何语义信息**

#### 4.6.5 完整转换示例（FAR_EL1）

基于读取的 XML 文件 `AArch64-far_el1.xml` 转换为 JSON：

```json
{
  "category": "cpu",
  "label": "CPU",
  "description": "Arm A-profile CPU 系统寄存器",
  "registers": [
    {
      "name": "FAR_EL1",
      "fullName": "Fault Address Register (EL1)",
      "address": "0x0060",
      "width": 64,
      "description": "FAR_EL1是64位寄存器。保存所有同步指令中止异常、数据中止异常、PC对齐故障异常和观察点异常的故障虚拟地址，以上异常均被带到EL1。",
      "fields": [
        {
          "name": "VA",
          "bits": "63:0",
          "access": "RO",
          "description": "被带到 EL1 的同步异常的故障虚拟地址。设置 FAR_EL1 的异常包括：指令中止（EC 0x20 或 0x21）、数据中止（EC 0x24 或 0x25）、PC 对齐故障（EC 0x22）、观察点（EC 0x34 或 0x35）。ESR_EL1.EC 保存异常的 EC 综合征值。"
        }
      ]
    }
  ]
}
```

**注意**：以上为示例框架，实际转换时每个字段的 description 必须包含原始 XML 中 `<field_description>` 的所有段落内容，不可有遗漏。当 `<field_description>` 包含多个 `<para>` 段落（如前文 XML 示例中的十几段详细描述）时，必须逐段翻译并合并为完整的 description 字符串。
### 4.7 XML 到 JSON 转换工作流

#### 4.7.1 单文件转换流程

```
输入: AArch64-<reg_name>.xml
输出: registers_<reg_name_lowercase>.json

Step 1: 读取并解析 XML
├── 使用 Read 工具读取 XML 文件
├── 提取 register_page/registers/register 层级
├── 解析 reg_short_name, reg_long_name 等元信息
└── 解析 access_mechanisms 中的 encoding

Step 2: 提取编码计算 address
├── 从第一个 <access_mechanism> 的 <encoding> 中提取 CRn 值
├── 转换为十六进制格式
└── 写入 JSON address 字段

Step 3: 提取寄存器整体描述
├── 从 <reg_purpose>/<purpose_text>/<para> 提取功能描述
├── 从 <reg_attributes> 提取属性描述
├── 翻译为中文
└── 合并为 description 字段

Step 4: 逐位域分析
├── 遍历 <fields> 中的每个 <field> 元素
├── 提取: field_name, field_msb, field_lsb
├── 提取: field_shortdesc
├── 提取: field_description 中的全部 <para> 段落
├── 提取: field_resets 中的复位值信息
└── 处理条件文本: reg_condition, 字段内的条件

Step 5: 编写中文描述（核心步骤）
├── 识别字段的 FEAT_* 条件 → "[当 FEAT_XXX 实现时]" 前缀
├── 翻译 field_shortdesc 为中文简述
├── 逐段翻译 field_description 的所有 <para> 为详细中文描述 ← 最耗时
├── 提取枚举值并格式化为: "[0bXX: 含义; 0bYY: 含义; ...]"
├── 添加结束标记: "；否则为 res0" 或 "；否则为 UNKNOWN"
└── 合并为完整的 description 字符串

Step 6: 验证
├── 检查字段数 = XML 中 <field> 元素数
├── 检查每个字段的 description 是否包含了 <field_description> 的所有段落
├── 检查枚举值是否完整（每个编码都有对应描述）
├── 检查 FEAT_* 条件是否正确
├── 检查 IMPLEMENTATION DEFINED/UNKNOWN/RES0/RES1 标注正确
└── 使用 JSON.parse() 验证 JSON 格式

Step 7: 输出 JSON
├── 使用 Write 工具创建 .json 文件
├── 2 空格缩进
├── UTF-8 编码
└── 命名: registers_<reg_name_lowercase>.json
```

#### 4.7.2 批量转换流程

```
1. 扫描 XML 文件目录
   ├── ls SysReg_xml_A_profile_*/AArch64-*.xml
   └── 列出所有需要转换的寄存器文件

2. 按分组批量处理
   ├── 系统控制寄存器系列: SCTLR, ACTLR
   ├── MMU 寄存器系列: TCR, TTBR, MAIR
   ├── 异常寄存器系列: ESR, FAR, ELR, VBAR
   ├── 调试寄存器系列
   └── PMU 寄存器系列

3. 每个 XML 文件执行单文件转换流程

4. 输出到统一目录
   └── arm_reg/registers_*.json
```
### 4.8 转换时的注意事项

1. **Field description 完整性是第一要务**：
   - `<field_description>` 中可能有多个 `<para>`、`<list>`、`<note>` 等嵌套结构
   - `<list>` 中的每个 `<listitem>` 必须逐条翻译
   - `<note>` 中的注释也必须包含在描述中
   - **不可有任何遗漏或省略**

2. **ARM XML 特殊标记处理**：
   - `<arm-defined-word>` — 标注为 `CONSTRAINED UNPREDICTABLE` 或 `UNKNOWN` 或 `IMPLEMENTATION DEFINED`（保持原文）
   - `<register_link>` — 转换为原文格式，如 `ESR_EL1.EC` 或 `HCR_EL2.TGE`
   - `<hexnumber>` — 保持原值，如 `0x20`
   - `<binarynumber>` — 保持原值，如 `0b010001`
   - `<value>` — 保持原值
   - `<xref>` — 在描述中标注 `（参见: <链接名称>）`

3. **中文描述生成规则**：
   - 不要使用机器翻译式的生硬语序
   - 优先使用 ARM 架构领域已有的中文术语（参见术语规范）
   - 长句适度拆分，但不要改变语义
   - 枚举值描述中使用分号 `;` 分隔不同编码（与 XML 原文一致）
   - 描述末尾使用中文句号 `。`

4. **访问类型 (access) 判定**：
   - 若有 MSR 机制 → 至少 "RW"
   - 若无 MSR 机制，仅有 MRS → "RO"
   - 字段是 RES0 且无条件 → "RES0"
   - 字段是 RES1 且无条件 → "RES1"
   - 条件性字段 → 标注为 RES0/RES1（当 FEAT_* 未实现时）

5. **禁止行为**：
   - 不得对 XML 中 `<field_description>` 段落进行删减
   - 不得添加 XML 中不存在的语义信息
   - 不得猜测枚举值含义（所有枚举值描述必须来自 XML）
   - 不得跳过复杂的段落（如 FEAT_MOPS 相关的详细行为）
   - 不得将英语原文直接复制到 JSON（必须翻译为中文）

