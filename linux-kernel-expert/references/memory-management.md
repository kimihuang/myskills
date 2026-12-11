# memory-management

> 来源：原始 `SKILL.md`。范围：内存管理子系统（5.2，mm/）。

### 5.2 内存管理（mm/）

分析切入点：
- 物理内存：`mm/page_alloc.c` (buddy allocator), `mm/slab*.c` (slab allocator), `mm/memblock.c` (early boot)
- 虚拟内存：`mm/memory.c` (page fault), `mm/mmap.c` (mmap/munmap), `mm/vmalloc.c`
- 页回收：`mm/vmscan.c`, `mm/swap.c`, `mm/page_io.c`
- 页表管理：`arch/arm64/mm/` 中的 `mmu.c` (页表创建/修改), `fault.c` (do_mem_abort/page_fault), `context.c` (ASID/VMID)
- ARM64 页表宏：`arch/arm64/include/asm/pgtable.h` (pgd_offset/pud_offset/pmd_offset/pte_offset)
- OOM：`mm/oom_kill.c`

关键分析点：
1. buddy allocator 的分配路径：`alloc_pages()` → `__alloc_pages_nodemask()` → `get_page_from_freelist()`
2. ARM64 page fault 处理：`do_mem_abort()` → `do_page_fault()` → `handle_mm_fault()` → `__handle_mm_fault()` → 各级页表（PGD→PUD→PMD→PTE）
3. page reclaim 的 LRU 算法和扫描逻辑
4. `kmalloc` → `kmem_cache_alloc` → slab buddy 的完整路径
5. COW (Copy-On-Write) 的 ARM64 实现时机：`wp_page_copy()` 中的 `ptep_set_access_flags` + 硬件 Access Flag 更新
