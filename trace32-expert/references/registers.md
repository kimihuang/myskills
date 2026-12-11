# TRACE32 寄存器访问

> 遵守 SKILL.md 的输出语言规范与注意事项。

### 4.5 内存和寄存器访问

```cmm
; --- 读取内存 ---
Data.dump A:0x80000000    ; 按物理地址转储
Data.dump D:0x80000000    ; 按虚拟地址转储 (需 MMU)

; --- 读取寄存器 ---
Register.dump              ; 显示所有寄存器
PRINT Register(R0)         ; 读取 R0 的值
PRINT Register(PC)         ; 读取程序计数器

; --- 设置内存 ---
Data.Set D:0x80000000 %BE 0x12345678   ; 大端写 32-bit
Data.Set D:0x80000000 %LE 0x12345678   ; 小端写 32-bit
Data.Set D:0x80000000 %Byte 0xAA       ; 写 1 字节

; --- 变量赋值 ---
&value = Data.DWord(D:0x80000000)      ; 读取 32-bit 到变量
&word  = Data.Word(D:0x80000000)       ; 读取 16-bit
&byte  = Data.Byte(D:0x80000000)       ; 读取 8-bit
```

