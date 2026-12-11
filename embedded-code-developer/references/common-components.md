# 通用组件参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。

### 3.4 环形缓冲区实现 (通用组件)

```c
/**
 * @file ringbuf.h
 * @brief 线程安全的环形缓冲区 (Ring Buffer)
 *
 * 特点:
 * - 固定大小 (编译时确定或动态分配)
 * - 单生产者单消费者无锁 (head/tail 分离)
 * - 多生产者/多消费者场景需外部锁保护
 * - 支持批量读写 (减少 API 调用开销)
 */

#ifndef RINGBUF_H
#define RINGBUF_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

typedef struct {
    uint8_t *buffer;          /* 缓冲区指针 */
    uint32_t size;            /* 缓冲区总大小 (必须是 2 的幂) */
    volatile uint32_t head;   /* 写索引 (生产者更新) */
    volatile uint32_t tail;   /* 读索引 (消费者更新) */
    uint32_t mask;            /* size - 1 (用于快速取模) */
} RingBuf;

/* ========== API ========== */

/**
 * @brief 使用静态分配的缓冲区初始化环形缓冲区
 * @param buf_size 必须是 2 的幂 (否则自动向上取整)
 */
int ringbuf_init(RingBuf *rb, uint8_t *buffer, uint32_t buf_size);

/** @brief 检查缓冲区是否为空 */
static inline bool ringbuf_is_empty(const RingBuf *rb)
{
    return rb->head == rb->tail;
}

/** @brief 获取缓冲区中已使用的字节数 */
static inline uint32_t ringbuf_used(const RingBuf *rb)
{
    return (rb->head - rb->tail) & rb->mask;
}

/** @brief 获取缓冲区中空闲的字节数 */
static inline uint32_t ringbuf_free(const RingBuf *rb)
{
    return rb->size - ringbuf_used(rb);
}

/**
 * @brief 写入单个字节
 * @return true=成功, false=缓冲区满
 */
bool ringbuf_put(RingBuf *rb, uint8_t byte);

/**
 * @brief 读取单个字节
 * @return true=成功, false=缓冲区空
 */
bool ringbuf_get(RingBuf *rb, uint8_t *byte);

/**
 * @brief 批量写入 (优化: 减少 API 调用次数)
 * @return 实际写入的字节数
 */
uint32_t ringbuf_put_bulk(RingBuf *rb, const uint8_t *data, uint32_t len);

/**
 * @brief 批量读取
 * @return 实际读取的字节数
 */
uint32_t ringbuf_get_bulk(RingBuf *rb, uint8_t *data, uint32_t len);

/**
 * @brief 清空缓冲区 (设置 head = tail)
 */
static inline void ringbuf_reset(RingBuf *rb)
{
    rb->head = 0;
    rb->tail = 0;
}

#endif /* RINGBUF_H */
```

```c
/**
 * @file ringbuf.c
 * @brief 环形缓冲区实现
 */

#include "ringbuf.h"
#include <string.h>

int ringbuf_init(RingBuf *rb, uint8_t *buffer, uint32_t buf_size)
{
    if (!rb || !buffer || buf_size == 0) {
        return -1;
    }

    /* 确保大小是 2 的幂 (向上取整) */
    uint32_t size = 1;
    while (size < buf_size) {
        size <<= 1;
    }

    rb->buffer = buffer;
    rb->size   = size;
    rb->mask   = size - 1;
    rb->head   = 0;
    rb->tail   = 0;
    return 0;
}

bool ringbuf_put(RingBuf *rb, uint8_t byte)
{
    uint32_t next_head = (rb->head + 1) & rb->mask;

    /* 缓冲区满 (head+1 == tail) */
    if (next_head == rb->tail) {
        return false;
    }

    rb->buffer[rb->head] = byte;

    /* 内存屏障: 确保数据写入在 head 更新之前对消费者可见 */
    /* 单核 Cortex-M 上不需要显式屏障 (顺序执行保证) */
    /* 多核/多缓存架构上需要 __sync_synchronize() 或类似的 */
    rb->head = next_head;

    return true;
}

bool ringbuf_get(RingBuf *rb, uint8_t *byte)
{
    /* 缓冲区空 (head == tail) */
    if (rb->head == rb->tail) {
        return false;
    }

    *byte = rb->buffer[rb->tail];
    rb->tail = (rb->tail + 1) & rb->mask;

    return true;
}

uint32_t ringbuf_put_bulk(RingBuf *rb, const uint8_t *data, uint32_t len)
{
    uint32_t free_space = ringbuf_free(rb);
    uint32_t to_write = (len < free_space) ? len : free_space;

    for (uint32_t i = 0; i < to_write; i++) {
        ringbuf_put(rb, data[i]);  /* 可优化为 memcpy 批量写入 */
    }
    return to_write;
}

uint32_t ringbuf_get_bulk(RingBuf *rb, uint8_t *data, uint32_t len)
{
    uint32_t available = ringbuf_used(rb);
    uint32_t to_read = (len < available) ? len : available;

    for (uint32_t i = 0; i < to_read; i++) {
        ringbuf_get(rb, &data[i]);
    }
    return to_read;
}
```
