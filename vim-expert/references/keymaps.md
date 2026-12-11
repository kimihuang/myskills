# Vim/Neovim 键位与操作参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 2.3 Leader 键与键位映射原则

**Leader 键推荐**：`Space`（最常用的 Leader 键，方便按触）

```lua
vim.g.mapleader = " "           -- Leader 键设为空格
vim.g.maplocalleader = "\\"     -- Local Leader

-- 映射原则：使用非递归映射
-- noremap 系列防止递归，避免意外行为
-- nnoremap: Normal 模式
-- inoremap: Insert 模式
-- vnoremap: Visual 模式
-- xnoremap: Visual Block 模式（不包含 Select）
-- tnoremap: Terminal 模式
-- onoremap: Operator-pending 模式
```

**映射设计原则**：

1. **功能性分组**：`<leader>f` = 文件（file），`<leader>b` = buffer，`<leader>w` = 窗口，`<leader>g` = Git
2. **助记性**：`<leader>ff` = find files，`<leader>fb` = find buffers，`<leader>fs` = save
3. **一致性**：同一功能跨插件使用相同键位
4. **避免覆盖**：不覆盖 Vim 内置有用命令

### 6.1 必知快捷操作

| 操作 | 命令 | 说明 |
|------|------|------|
| 快速移动 | `w/b/e` `W/B/E` | 词级移动（含/不含标点） |
| 行首/尾 | `0/^/$` | 行首/首字符/行尾 |
| 屏幕定位 | `H/M/L` | 屏幕顶/中/底 |
| 文件首尾 | `gg/G` | 文件首/尾 |
| 匹配跳转 | `%` | 括号配对跳转 |
| 标记 | `m{a-z}` / `'{a-z}` | 设置/跳转标记 |
| 跳转列表 | `Ctrl-o/Ctrl-i` | 跳转历史前后 |
| 修改列表 | `g;/g,` | 修改位置前后 |
| 宏录制 | `qq...q` / `@q` | 录制/回放宏 |
| 可视块 | `Ctrl-v` | 列编辑 |
| 递增 | `Ctrl-a/Ctrl-x` | 数字递增/递减 |
| 重复 | `.` | 重复上一次操作 |

### 6.2 文本对象

| 对象 | 选择 | 说明 |
|------|------|------|
| `iw/aw` | 内部/周围单词 | 含/不含空格 |
| `i"/a"` | 引号内/含引号 | 同理 `i'/a'` `` i`/a` `` |
| `i)/a)` | 括号内/含括号 | 同理 `i]/a]` `i}/a}` |
| `ip/ap` | 段落内/含空行 | — |
| `if/af` | 函数内/含函数 | 需 treesitter |
| `ic/ac` | 类内/含类 | 需 treesitter |
| `ia/aa` | 参数内/含参数 | 需 targets.vim |

### 6.3 寄存器

| 寄存器 | 用途 | 访问 |
|--------|------|------|
| 无名 | 默认 | `""` |
| 0 | 最近 yank | `"0` |
| 1-9 | 删除历史 | `"1` |
| a-z | 命名寄存器 | `"a` |
| A-Z | 追加到命名寄存器 | `"A` |
| `+` | 系统剪贴板 | `"+y` / `"+p` |
| `*` | 主选择区(X11) | `"*y` |
| `_` | 黑洞（丢弃） | `"_d` |
| `=` | 表达式 | `"=2+3<CR>p` |
| `/` | 搜索模式 | `"/` |

