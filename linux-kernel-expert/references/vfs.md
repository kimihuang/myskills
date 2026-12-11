# vfs

> 来源：原始 `SKILL.md`。范围：文件系统 VFS 子系统（5.3，fs/）。

### 5.3 文件系统 VFS（fs/）

分析切入点：
- VFS 核心：`fs/super.c`, `fs/inode.c`, `fs/dentry.c`, `fs/namei.c`, `fs/file_table.c`, `fs/open.c`, `fs/read_write.c`
- 具体文件系统：`fs/ext4/`, `fs/btrfs/`, `fs/xfs/`, `fs/nfs/` 等
- 页缓存：`mm/filemap.c`, `fs/buffer.c`, `mm/page-writeback.c`
- IO 路径：`fs/direct-io.c`, `block/blk-core.c`, `fs/aio.c`, `fs/io_uring.c`

关键分析点：
1. `open()` 的完整路径：`do_sys_open()` → `path_openat()` → `do_last()` → `vfs_open()` → `->open()`
2. `read()` 的 Page Cache 路径：通用文件读取 → `do_generic_file_read()` → `page_cache_sync_readahead()`
3. `write()` 的 writeback 路径：`generic_perform_write()` → `balance_dirty_pages_ratelimited()`
4. `struct address_space` 的 `a_ops` 接口实现
5. RCU path walk (rcu-walk) 与 ref-walk 的切换逻辑
