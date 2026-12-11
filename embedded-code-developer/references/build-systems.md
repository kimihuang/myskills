# 构建系统编写参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。

### 3.2 链接脚本模板 (ARM Cortex-M GNU LD)

```ld
/**
 * @file linker.ld
 * @brief ARM Cortex-M 链接脚本
 *
 * 内存布局:
 *   FLASH:  0x0800_0000 - 0x0807_FFFF (512KB)
 *   SRAM:   0x2000_0000 - 0x2001_FFFF (128KB)
 *
 * Sections:
 *   .isr_vector   → FLASH 起始 (向量表, 必须对齐 512 字节)
 *   .text          → FLASH (代码)
 *   .rodata        → FLASH (只读数据)
 *   .data (LMA)    → FLASH 末尾 (初始值存此处)
 *   .data (VMA)    → SRAM 起始 (运行时位置)
 *   .bss           → SRAM (未初始化数据, 运行时清零)
 *   .heap          → SRAM 剩余空间末尾
 *   .stack         → SRAM 顶端
 */

MEMORY
{
    FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 512K
    SRAM  (rwx) : ORIGIN = 0x20000000, LENGTH = 128K
}

ENTRY(Reset_Handler)

SECTIONS
{
    /* === 向量表 (必须位于 FLASH 起始, 512 字节对齐) === */
    .isr_vector : ALIGN(512)
    {
        KEEP(*(.isr_vector))  /* KEEP 防止链接器优化掉未引用的向量表 */
    } > FLASH

    /* === 代码 === */
    .text :
    {
        . = ALIGN(4);
        *(.text)           /* 所有 .text 段 */
        *(.text*)          /* 子段如 .text.func_name */
        *(.glue_7)         /* ARM Thumb interwork glue */
        *(.glue_7t)
        KEEP(*(.init))     /* 构造函数 (C++ 静态对象初始化) */
        KEEP(*(.fini))     /* 析构函数 */
        . = ALIGN(4);
        _etext = .;        /* 代码结束 */
    } > FLASH

    /* === 只读数据 (常量、字符串字面量) === */
    .rodata : ALIGN(4)
    {
        *(.rodata)
        *(.rodata*)
        . = ALIGN(4);
    } > FLASH

    /* === 已初始化全局变量的初始值 (LMA in FLASH) === */
    _sidata = LOADADDR(.data);

    /* === 已初始化全局变量 (VMA in SRAM) === */
    .data : ALIGN(4)
    {
        _sdata = .;         /* SRAM 中的起始 */
        *(.data)
        *(.data*)
        . = ALIGN(4);
        _edata = .;         /* SRAM 中的结束 */
    } > SRAM AT > FLASH   /* VMA=SRAM, LMA=FLASH */

    /* === 未初始化全局变量 (VMA in SRAM) === */
    .bss : ALIGN(4)
    {
        _sbss = .;
        *(.bss)
        *(.bss*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } > SRAM

    /* === 堆 (从 SRAM 剩余空间底部向上) === */
    .heap : ALIGN(8)
    {
        __heap_start__ = .;
        . = . + _Min_Heap_Size;   /* 用户定义的最小堆大小 */
        . = ALIGN(8);
        __heap_end__ = .;
    } > SRAM

    /* === 栈 (从 SRAM 顶端向下) === */
    .stack : ALIGN(8)
    {
        . = . + _Min_Stack_Size;  /* 用户定义的最小栈大小 */
        . = ALIGN(8);
        _estack = .;               /* 栈顶地址 */
        __stack_top = .;
    } > SRAM

    /* 调试信息（不会加载到目标） */
    /DISCARD/ :
    {
        *(.ARM.exidx*)
        *(.ARM.extab*)
    }
}

/* 断言: 防止栈和堆溢出 SRAM */
ASSERT(_estack <= ORIGIN(SRAM) + LENGTH(SRAM),
       "SRAM overflow! Reduce heap or stack size.")
```
## 六、构建系统编写指南

### 6.1 Makefile 模板

```makefile
# ========== 工具链配置 ==========
CROSS_COMPILE ?= arm-none-eabi-
CC      = $(CROSS_COMPILE)gcc
AS      = $(CROSS_COMPILE)gcc
LD      = $(CROSS_COMPILE)gcc
OBJCOPY = $(CROSS_COMPILE)objcopy
OBJDUMP = $(CROSS_COMPILE)objdump
SIZE    = $(CROSS_COMPILE)size

# ========== 目标配置 ==========
TARGET   = firmware
MCU      = cortex-m4
MCUFLAGS = -mcpu=$(MCU) -mthumb -mfloat-abi=hard -mfpu=fpv4-sp-d16

# ========== 编译选项 ==========
CFLAGS   = $(MCUFLAGS) -Wall -Wextra -Werror -O2 -g3
CFLAGS  += -ffunction-sections -fdata-sections
CFLAGS  += -fno-common -fmessage-length=0
CFLAGS  += -DSTM32F407xx -DUSE_HAL_DRIVER

ASFLAGS  = $(MCUFLAGS) -x assembler-with-cpp

LDFLAGS  = $(MCUFLAGS) -T linker.ld
LDFLAGS += -Wl,--gc-sections -Wl,-Map=$(TARGET).map
LDFLAGS += -specs=nano.specs -specs=nosys.specs
LDFLAGS += -Wl,--print-memory-usage

# ========== 源文件 ==========
C_SRCS   = $(wildcard src/*.c)
C_SRCS  += $(wildcard drivers/*.c)
ASM_SRCS = $(wildcard src/*.s)

# ========== 目标文件 ==========
BUILD_DIR = build
C_OBJS    = $(C_SRCS:%.c=$(BUILD_DIR)/%.o)
ASM_OBJS  = $(ASM_SRCS:%.s=$(BUILD_DIR)/%.o)
ALL_OBJS  = $(C_OBJS) $(ASM_OBJS)

# ========== Phony Targets ==========
.PHONY: all clean flash debug

all: $(TARGET).elf $(TARGET).bin $(TARGET).hex

# ========== 链接 ==========
$(TARGET).elf: $(ALL_OBJS)
	@echo "  LD    $@"
	@$(LD) $(LDFLAGS) -o $@ $^
	@$(SIZE) $@

# ========== 编译 C 文件 ==========
$(BUILD_DIR)/%.o: %.c
	@mkdir -p $(dir $@)
	@echo "  CC    $<"
	@$(CC) $(CFLAGS) -c -o $@ $<

# ========== 编译汇编文件 ==========
$(BUILD_DIR)/%.o: %.s
	@mkdir -p $(dir $@)
	@echo "  AS    $<"
	@$(AS) $(ASFLAGS) -c -o $@ $<

# ========== 生成二进制及十六进制文件 ==========
%.bin: %.elf
	@echo "  BIN   $@"
	@$(OBJCOPY) -O binary $< $@

%.hex: %.elf
	@echo "  HEX   $@"
	@$(OBJCOPY) -O ihex $< $@

# ========== 清理 ==========
clean:
	@rm -rf $(BUILD_DIR) $(TARGET).elf $(TARGET).bin $(TARGET).hex $(TARGET).map
	@echo "  CLEAN"
```

### 6.2 CMake 模板

```cmake
cmake_minimum_required(VERSION 3.20)
project(embedded_app C ASM)

# ========== 工具链 ==========
set(CMAKE_C_COMPILER    arm-none-eabi-gcc)
set(CMAKE_ASM_COMPILER  arm-none-eabi-gcc)
set(CMAKE_C_STANDARD    11)
set(CMAKE_C_STANDARD_REQUIRED ON)

# ========== 目标配置 ==========
set(MCU_FLAGS
    -mcpu=cortex-m4
    -mthumb
    -mfloat-abi=hard
    -mfpu=fpv4-sp-d16
)

# ========== 编译选项 ==========
add_compile_options(
    ${MCU_FLAGS}
    -Wall -Wextra -Werror -O2 -g3
    -ffunction-sections -fdata-sections
    -fno-common
    -DSTM32F407xx
    -DUSE_HAL_DRIVER
)

add_link_options(
    ${MCU_FLAGS}
    -T ${CMAKE_SOURCE_DIR}/linker.ld
    -Wl,--gc-sections
    -Wl,-Map=${PROJECT_NAME}.map
    -specs=nano.specs
    -specs=nosys.specs
)

# ========== 源文件 ==========
file(GLOB_RECURSE SOURCES
    src/*.c
    drivers/*.c
    src/*.s
)

# ========== 可执行目标 ==========
add_executable(${PROJECT_NAME} ${SOURCES})

# ========== 生成二进制文件 ==========
add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_OBJCOPY} -O binary
            ${PROJECT_NAME} ${PROJECT_NAME}.bin
    COMMAND ${CMAKE_OBJCOPY} -O ihex
            ${PROJECT_NAME} ${PROJECT_NAME}.hex
    COMMAND ${CMAKE_SIZE} ${PROJECT_NAME}
    COMMENT "Generating binary and hex files"
)
```

### 6.3 Kconfig 模板

```kconfig
# Kconfig — 驱动和应用配置

menu "My Device Configuration"

config MY_DEVICE
    bool "Enable My Device driver"
    default n
    help
      Enable the My Device peripheral driver.
      This driver supports FIFO and DMA transfer modes.

if MY_DEVICE

choice
    prompt "Transfer mode"
    default MY_DEVICE_MODE_FIFO
    help
      Select the data transfer mode.

config MY_DEVICE_MODE_FIFO
    bool "FIFO mode"
    help
      Use software FIFO for data transfer.
      Lower power, lower throughput.

config MY_DEVICE_MODE_DMA
    bool "DMA mode"
    help
      Use DMA for data transfer.
      Higher throughput, requires DMA channel.

endchoice

config MY_DEVICE_RX_BUF_SIZE
    int "RX buffer size (bytes)"
    range 64 4096
    default 1024
    help
      Size of the receive buffer. Larger buffers reduce
      the risk of overflow but consume more RAM.

config MY_DEVICE_TX_BUF_SIZE
    int "TX buffer size (bytes)"
    range 64 4096
    default 512

config MY_DEVICE_INTERRUPT_PRIORITY
    int "Interrupt priority"
    range 0 7
    default 3
    help
      Lower number = higher priority. Set to 0 for
      highest (real-time) priority.

config MY_DEVICE_LOG_LEVEL
    int "Log level"
    range 0 4
    default 3
    help
      0: Off, 1: Error, 2: Warning, 3: Info, 4: Debug

endif # MY_DEVICE

endmenu
```
