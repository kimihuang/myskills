# 代码质量规范参考

> 遵守 SKILL.md 的输出语言规范、角色边界与 Output Contract。错误处理模式另见 common-components.md。

## 七、代码质量规范

### 7.1 MISRA-C 核心检查项

```
编写嵌入式 C 代码时必须遵守的 MISRA-C:2012 要点:

1. 所有自动存储期的变量在使用前必须显式初始化
2. 不得使用 goto 向后跳转 (可以向前 goto 做错误清理)
3. 不得使用动态内存分配 (malloc/free) — 除非有充分的理由
4. 整数转换不得导致符号丢失、截断或隐式类型转换
5. switch 语句必须有 default 分支
6. 所有 if...else if 链必须以 else 结束
7. 函数参数不得与全局变量同名
8. 禁止使用逗号运算符
9. 位域必须有明确的有符号/无符号类型
10. 不得使用八进制常量
11. 宏参数用在表达式时必须加括号
12. 不得使用 #undef
13. 函数必须声明原型
```

### 7.2 通用编码规范检查清单

```
提交代码前检查:
├── □ 所有函数有返回值检查 (包括 printf)
├── □ 所有指针参数校验非空
├── □ 所有数组访问校验边界
├── □ 所有 while 循环有超时保护
├── □ 所有 ISR 中不调用阻塞函数
├── □ 所有 malloc/calloc 返回值检查
├── □ 所有 free 后指针设为 NULL
├── □ 全局变量使用 g_ 前缀
├── □ 中断处理函数使用 ISR 后缀
├── □ 寄存器访问使用 volatile 修饰
├── □ 所有 case 以 break (或 fallthrough 注释) 结束
├── □ 递归调用深度有上限保护
└── □ 生产代码不包含 printf 调试输出 (使用日志宏)
```

### 7.3 错误处理模式速查

```c
/* 模式 1: 返回错误码 + goto cleanup */
int complex_operation(void)
{
    void *buf = NULL;
    int fd = -1;
    int ret;

    buf = malloc(BUF_SIZE);
    if (!buf) {
        ret = -ENOMEM;
        goto out;
    }

    fd = open_device();
    if (fd < 0) {
        ret = fd;
        goto out;
    }

    ret = do_io(fd, buf, BUF_SIZE);
    if (ret < 0) {
        goto out;
    }

out:
    if (fd >= 0) close_device(fd);
    free(buf);
    buf = NULL;
    return ret;
}

/* 模式 2: devm_* 自动管理 (Linux 驱动) */
/* 使用 devm_kzalloc/devm_ioremap 等，无需手动 free */

/* 模式 3: 两层检查 (内层 assert, 外层返回错误) */
void internal_helper(struct device *dev)
{
    ASSERT(dev != NULL);  /* 调用者协议: dev 必须非空 */
    /* ... 使用 dev ... */
}

int public_api(struct device *dev)
{
    if (!dev) return -EINVAL;  /* 公开 API 必须检查参数 */
    internal_helper(dev);
    return 0;
}
```
