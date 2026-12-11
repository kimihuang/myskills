# networking

> 来源：原始 `SKILL.md`。范围：网络协议栈子系统（5.4，net/）。

### 5.4 网络协议栈（net/）

分析切入点：
- Socket 层：`net/socket.c`, `net/core/sock.c`
- TCP：`net/ipv4/tcp*.c`, `net/ipv4/tcp_ipv4.c`, `net/ipv6/tcp_ipv6.c`
- IP 层：`net/ipv4/ip_input.c`, `net/ipv4/ip_output.c`, `net/ipv4/route.c`
- 设备无关层：`net/core/dev.c`, `net/core/skbuff.c`
- Netfilter：`net/netfilter/`, `net/ipv4/netfilter/`
- XDP/BPF：`net/core/filter.c`, `kernel/bpf/`

关键分析点：
1. 接收路径：NIC 中断 → NAPI poll → `netif_receive_skb()` → IP → TCP → Socket
2. 发送路径：`sendmsg()` → TCP → IP → `dev_queue_xmit()` → 驱动
3. `sk_buff` 的分配、克隆、共享、释放机制
4. TCP 拥塞控制的状态机切换
5. Netfilter 五个钩子点的注册和执行流程
