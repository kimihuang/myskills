# HAL 设计参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。

### 3.3 GPIO 外设驱动编写

```c
/**
 * @file gpio_driver.h
 * @brief 通用 GPIO 驱动接口
 *
 * 设计原则:
 * 1. 寄存器地址通过宏定义，不硬编码
 * 2. 支持多端口 (PORTA, PORTB, ...)
 * 3. 提供原子性的位操作（防止读-改-写竞态）
 * 4. 性能路径（pin_set/pin_get）内联实现
 */

#ifndef GPIO_DRIVER_H
#define GPIO_DRIVER_H

#include <stdint.h>
#include <stdbool.h>

/* ========== 寄存器地址 (示例: 基于某 SoC 的实际地址) ========== */
#define GPIOA_BASE      0x40020000
#define GPIOB_BASE      0x40020400
#define GPIOC_BASE      0x40020800

/* 寄存器偏移 (每个端口) */
#define GPIO_MODER_OFFSET    0x00  /* 模式寄存器 (Input/Output/AF/Analog) */
#define GPIO_OTYPER_OFFSET   0x04  /* 输出类型 (Push-pull/Open-drain) */
#define GPIO_OSPEEDR_OFFSET  0x08  /* 输出速度 */
#define GPIO_PUPDR_OFFSET    0x0C  /* 上拉/下拉 */
#define GPIO_IDR_OFFSET      0x10  /* 输入数据寄存器 */
#define GPIO_ODR_OFFSET      0x14  /* 输出数据寄存器 */
#define GPIO_BSRR_OFFSET     0x18  /* 位设置/复位寄存器 (原子操作) */

/* ========== 配置枚举 ========== */
typedef enum {
    GPIO_MODE_INPUT     = 0x0,
    GPIO_MODE_OUTPUT    = 0x1,
    GPIO_MODE_AF        = 0x2,  /* Alternate Function */
    GPIO_MODE_ANALOG    = 0x3
} GPIOMode;

typedef enum {
    GPIO_OTYPE_PP       = 0x0,  /* Push-Pull */
    GPIO_OTYPE_OD       = 0x1   /* Open-Drain */
} GPIOOType;

typedef enum {
    GPIO_SPEED_LOW      = 0x0,
    GPIO_SPEED_MEDIUM   = 0x1,
    GPIO_SPEED_HIGH     = 0x2,
    GPIO_SPEED_VERYHIGH = 0x3
} GPIOSpeed;

typedef enum {
    GPIO_PUPD_NONE      = 0x0,
    GPIO_PUPD_UP        = 0x1,
    GPIO_PUPD_DOWN      = 0x2
} GPIOPull;

typedef enum {
    GPIO_AF0  = 0,  GPIO_AF1  = 1,  GPIO_AF2  = 2,  GPIO_AF3  = 3,
    GPIO_AF4  = 4,  GPIO_AF5  = 5,  GPIO_AF6  = 6,  GPIO_AF7  = 7,
    GPIO_AF8  = 8,  GPIO_AF9  = 9,  GPIO_AF10 = 10, GPIO_AF11 = 11,
    GPIO_AF12 = 12, GPIO_AF13 = 13, GPIO_AF14 = 14, GPIO_AF15 = 15
} GPIOAF;

/* ========== GPIO 引脚配置结构体 ========== */
typedef struct {
    uint8_t  pin;       /* 引脚编号 0-15 */
    GPIOMode mode;
    GPIOOType otype;
    GPIOSpeed speed;
    GPIOPull  pull;
    GPIOAF    alternate; /* 仅 GPIO_MODE_AF 时有效 */
} GPIOPinConfig;

/* ========== API 声明 ========== */

/**
 * @brief 初始化单个 GPIO 引脚
 */
void gpio_init(uint32_t port_base, const GPIOPinConfig *config);

/**
 * @brief 原子性设置引脚输出高电平 (性能路径, 建议内联)
 */
static inline void gpio_pin_set(uint32_t port_base, uint8_t pin)
{
    /* BSRR 低 16 位写 1 = 置位 ODR, 高 16 位写 1 = 清除 ODR */
    /* 此操作是原子性的，无需读-改-写循环 */
    *(volatile uint32_t *)(port_base + GPIO_BSRR_OFFSET) = (1U << pin);
}

/**
 * @brief 原子性清除引脚输出低电平
 */
static inline void gpio_pin_clear(uint32_t port_base, uint8_t pin)
{
    /* BSRR 高 16 位写 1 = 复位 ODR (0 <= pin <= 15) */
    *(volatile uint32_t *)(port_base + GPIO_BSRR_OFFSET) = (1U << (pin + 16));
}

/**
 * @brief 切换引脚输出电平
 */
static inline void gpio_pin_toggle(uint32_t port_base, uint8_t pin)
{
    uint32_t odr = *(volatile uint32_t *)(port_base + GPIO_ODR_OFFSET);
    if (odr & (1U << pin)) {
        gpio_pin_clear(port_base, pin);
    } else {
        gpio_pin_set(port_base, pin);
    }
}

/**
 * @brief 读取引脚输入电平
 */
static inline bool gpio_pin_read(uint32_t port_base, uint8_t pin)
{
    return (*(volatile uint32_t *)(port_base + GPIO_IDR_OFFSET) & (1U << pin)) != 0;
}

/**
 * @brief 写入整个端口的 16 位输出值
 */
static inline void gpio_port_write(uint32_t port_base, uint16_t value)
{
    /* 使用 BSRR 原子写入: 先清除所有位, 再设置新值 */
    *(volatile uint32_t *)(port_base + GPIO_BSRR_OFFSET) = 
        ((uint32_t)(~value & 0xFFFF) << 16) | (value & 0xFFFF);
}

/**
 * @brief 读取整个端口的 16 位输入值
 */
static inline uint16_t gpio_port_read(uint32_t port_base)
{
    return (uint16_t)(*(volatile uint32_t *)(port_base + GPIO_IDR_OFFSET) & 0xFFFF);
}

#endif /* GPIO_DRIVER_H */
```

```c
/**
 * @file gpio_driver.c
 * @brief GPIO 驱动实现
 */

#include "gpio_driver.h"

void gpio_init(uint32_t port_base, const GPIOPinConfig *config)
{
    if (!config || config->pin > 15) {
        return;  /* 参数无效 */
    }

    uint8_t pin = config->pin;
    volatile uint32_t *moder  = (volatile uint32_t *)(port_base + GPIO_MODER_OFFSET);
    volatile uint32_t *otyper = (volatile uint32_t *)(port_base + GPIO_OTYPER_OFFSET);
    volatile uint32_t *ospeedr= (volatile uint32_t *)(port_base + GPIO_OSPEEDR_OFFSET);
    volatile uint32_t *pupdr  = (volatile uint32_t *)(port_base + GPIO_PUPDR_OFFSET);

    /* 1. 设置模式 (每 2 bits 控制 1 个引脚) */
    uint32_t moder_val = *moder;
    moder_val &= ~(0x3U << (pin * 2));
    moder_val |= (config->mode << (pin * 2));
    *moder = moder_val;

    /* 2. 设置输出类型 (每 1 bit 控制 1 个引脚) */
    if (config->mode == GPIO_MODE_OUTPUT || config->mode == GPIO_MODE_AF) {
        uint32_t otyper_val = *otyper;
        otyper_val &= ~(1U << pin);
        otyper_val |= (config->otype << pin);
        *otyper = otyper_val;

        /* 3. 设置输出速度 */
        uint32_t ospeedr_val = *ospeedr;
        ospeedr_val &= ~(0x3U << (pin * 2));
        ospeedr_val |= (config->speed << (pin * 2));
        *ospeedr = ospeedr_val;
    }

    /* 4. 设置上拉/下拉 */
    uint32_t pupdr_val = *pupdr;
    pupdr_val &= ~(0x3U << (pin * 2));
    pupdr_val |= (config->pull << (pin * 2));
    *pupdr = pupdr_val;

    /* 5. 复用功能配置 (仅 AF 模式时) */
    if (config->mode == GPIO_MODE_AF) {
        /* AF 寄存器: 2 个 32-bit 寄存器 (AFRL 控制 pin 0-7, AFRH 控制 pin 8-15) */
        volatile uint32_t *afr = (volatile uint32_t *)(port_base + 0x20 + (pin / 8) * 4);
        uint32_t afr_val = *afr;
        afr_val &= ~(0xFU << ((pin % 8) * 4));
        afr_val |= (config->alternate << ((pin % 8) * 4));
        *afr = afr_val;
    }
}
```
