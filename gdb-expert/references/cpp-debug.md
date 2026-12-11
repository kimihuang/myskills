# GDB C++ 调试

> 遵守 SKILL.md 的输出语言规范、术语规范与分析指导原则。

## 八、C++ 调试

### 8.1 STL 容器查看

```bash
# std::vector
print my_vector                      # 内部结构
print my_vector._M_impl._M_start     # 起始指针
print *my_vector._M_impl._M_start@10 # 前 10 个元素
print my_vector.size()               # 调用 size() 方法

# std::string
print my_string                      # SSO 或堆分配
print my_string.c_str()              # C 字符串

# std::map / std::set
# GDB 默认 pretty-printer 可显示内容（需 libstdc++ pretty-printers）
# 手动遍历
print my_map._M_t._M_impl._M_header  # 红黑树头节点

# std::shared_ptr
print my_ptr                         # 指针值和引用计数
print my_ptr.use_count()             # 引用计数
print *my_ptr                        # 指向的对象

# 启用 STL pretty-printers
python
import sys
sys.path.insert(0, '/usr/share/gcc/python')
from libstdcxx.v6.printers import register_libstdcxx_printers
register_libstdcxx_printers(None)
end
```

### 8.2 虚函数与 RTTI

```bash
# 查看对象的动态类型
print *obj                           # 如果 print object on，显示动态类型
print typeid(*obj)                   # RTTI 类型信息

# 查看虚表
print /a *(void**)obj                # vptr（虚表指针）
x/10a *(void**)obj                   # 虚表内容（函数指针）

# 在虚函数处设断点
break 'virtual_func'                 # 所有覆盖版本
break 'ClassName::virtual_func'      # 指定类版本
```

### 8.3 异常调试

```bash
# 捕获异常抛出
catch throw                          # 所有异常
catch throw MyException              # 指定类型异常

# 捕获异常捕获
catch catch

# 打印当前异常
print __cxa_current_exception_type()

# 异常相关断点
break __cxa_throw                    # C++ 异常抛出点
break __cxa_begin_catch              # 异常捕获点
```

---

