# TRACE32 FLASH 编程

> 遵守 SKILL.md 的输出语言规范与注意事项。

### 4.7 FLASH 编程脚本

```cmm
; ============================================
; FLASH 编程脚本 (示例)
; ============================================

PRIVATE &file
PRIVATE &addr

ENTRY &file &addr
(
    IF ("&file" == "")
    (
        PRINT "Usage: DO flash.cmm <hex_file> <flash_addr>"
        ENDDO
    )

    ; 1. 初始化
    SYStem.CPU <target_cpu>
    SYStem.Up

    ; 2. 配置 Flash 编程参数
    FLASH.RESet                        ; 复位 Flash 设置
    FLASH.CREATE 1. 0x08000000--0x0807FFFF 0x4000   ; 创建 Flash 区域 (16KB 扇区)

    ; 3. 擦除 Flash
    FLASH.Erase ALL

    ; 4. 加载数据文件
    Data.LOAD.Elf &file                 ; 加载 ELF 文件 (带符号)
    ; 或
    Data.LOAD.binary &file 0x08000000   ; 加载纯二进制

    ; 5. 编程 Flash
    FLASH.ReProgram ALL

    ; 6. 验证
    FLASH.TARGET.Mirror 1               ; 启用镜像读取
    Data.COMPARE D:0x08000000--0x0807FFFF D:0x08000000

    ; 7. 复位并运行
    SYStem.RESet
    Go

    ENDDO
)
```

