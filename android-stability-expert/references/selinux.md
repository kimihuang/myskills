# selinux

> 来源：原始 `SKILL.md`。范围：SELinux 稳定性问题：拒绝日志、分析工具、常见问题。

## 七、SELinux 稳定性问题

### 7.1 SELinux 拒绝日志

- **格式**：
  ```
  avc: denied { <permission> } for pid=<pid> comm="<comm>"
    scontext=u:r:untrusted_app:s0:c<cuid>
    tcontext=u:object_r:<target_type>:s0
    tclass=<class> permissive=0
  ```

- **字段含义**：
  - `scontext` — 源安全上下文（发起操作的进程）
  - `tcontext` — 目标安全上下文（被访问的对象）
  - `tclass` — 目标类别（file/dir/socket/property/service 等）
  - `permissive=0` — enforcing 模式（被拒绝）；`permissive=1` — permissive 模式（仅记录）
  - `permissive=1` 但日志中出现 — 说明策略不完整

### 7.2 分析工具

```bash
# 提取 SELinux 拒绝日志
adb logcat -b events -d | grep avc

# audit2allow 自动生成策略规则
adb logcat -b events -d | grep avc | audit2allow -p out/target/product/<device>/root/sepolicy

# audit2why 解释拒绝原因
adb logcat -b events -d | grep avc | audit2why -p out/target/product/<device>/root/sepolicy

# 查看当前 SELinux 模式
adb shell getenforce

# 临时切换到 permissive 模式（仅调试用，需 root）
adb shell setenforce 0
```

### 7.3 常见 SELinux 问题

| 场景 | 日志特征 | 解决方案 |
|------|----------|----------|
| 自定义服务访问 sysfs | `denied { read } tclass=file tcontext=u:object_r:sysfs:s0` | 添加 `allow <domain> sysfs:file read;` |
| 应用访问自定义设备节点 | `denied { open } tclass=chr_file tcontext=u:object_r:<dev_node>:s0` | 定义设备节点类型 + allow 规则 |
| HAL 服务访问数据文件 | `denied { read write } tclass=file tcontext=u:object_r:<data_file>:s0` | 添加 HAL domain 的文件访问规则 |
| 属性访问被拒 | `denied { set } tclass=property_service tcontext=u:object_r:<prop_type>:s0` | 添加 property set 规则 |
| 跨域 Binder 调用被拒 | `denied { call } tclass=binder tcontext=u:r:<target_domain>:s0` | 添加 `binder_call` 规则 |

---
