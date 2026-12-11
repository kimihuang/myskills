# Vim/Neovim 配置参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 1.2 Neovim vs Vim

| 特性 | Vim | Neovim |
|------|-----|--------|
| 配置语言 | VimScript | Lua（推荐）/ VimScript |
| 内置终端 | 无 | `:terminal` |
| LSP | 需插件 | 内置 `vim.lsp` |
| Treesitter | 无 | 内置 `vim.treesitter` |
| 异步任务 | 有限（`job`） | 完整（`vim.loop`/`vim.uv`） |
| 远程插件 | 无 | 支持（`rplugin`） |
| 浮动窗口 | 无 | `vim.api.nvim_open_win` |
| 包管理 | `:packages` | `:packages` + 插件管理器 |

### 1.3 配置文件位置

| 平台 | Vim | Neovim |
|------|-----|--------|
| Linux/Mac | `~/.vimrc` | `~/.config/nvim/init.lua` 或 `init.vim` |
| Windows | `$HOME/_vimrc` | `~/AppData/Local/nvim/init.lua` |
| 配置目录 | `~/.vim/` | `~/.config/nvim/` |

---

### 2.1 必备基础设置

```lua
-- Neovim (init.lua) 基础配置
vim.opt.number = true           -- 显示行号
vim.opt.relativenumber = true   -- 相对行号
vim.opt.tabstop = 4             -- Tab 宽度
vim.opt.shiftwidth = 4          -- 缩进宽度
vim.opt.expandtab = true        -- Tab 转空格
vim.opt.smartindent = true      -- 智能缩进
vim.opt.wrap = false            -- 不自动换行
vim.opt.cursorline = true       -- 高亮当前行
vim.opt.signcolumn = "yes"      -- 始终显示 sign 列
vim.opt.updatetime = 250        -- 更快的更新时间
vim.opt.timeoutlen = 300        -- 键序列超时
vim.opt.splitright = true       -- 垂直分屏在右侧
vim.opt.splitbelow = true       -- 水平分屏在下方
vim.opt.ignorecase = true       -- 搜索忽略大小写
vim.opt.smartcase = true        -- 智能大小写
vim.opt.hlsearch = true         -- 高亮搜索结果
vim.opt.incsearch = true        -- 增量搜索
vim.opt.termguicolors = true    -- 真彩色支持
vim.opt.undofile = true         -- 持久化撤销
vim.opt.clipboard = "unnamedplus" -- 系统剪贴板
vim.opt.scrolloff = 8           -- 滚动保留行数
vim.opt.sidescrolloff = 8       -- 水平滚动保留列数
vim.opt.mouse = "a"             -- 鼠标支持
vim.opt.completeopt = "menu,menuone,noselect" -- 补全行为
vim.opt.wildmode = "longest:full,full"       -- 命令行补全模式
vim.opt.pumheight = 10          -- 弹出菜单最大高度
vim.opt.swapfile = false        -- 禁用 swap 文件
vim.opt.backup = false          -- 禁用备份
vim.opt.undodir = vim.fn.stdpath("data") .. "/undo" -- 撤销目录
```

### 2.2 VimScript 版本（.vimrc）

```vim
" 基础设置
set number relativenumber
set tabstop=4 shiftwidth=4 expandtab smartindent
set wrap! cursorline signcolumn=yes
set updatetime=250 timeoutlen=300
set splitright splitbelow
set ignorecase smartcase hlsearch incsearch
set termguicolors undofile
set clipboard=unnamedplus
set scrolloff=8 sidescrolloff=8
set completeopt=menu,menuone,noselect
set wildmode=longest:full,full
set noswapfile nobackup
```

### 5.1 VimScript 核心

```vim
" 变量
let g:my_var = 1          " 全局变量
let b:my_var = 2          " Buffer 局部变量
let w:my_var = 3          " Window 局部变量
let s:my_var = 4          " 脚本局部变量
let l:my_var = 5          " 函数局部变量
let a:my_arg = 6          " 函数参数

" 条件
if has("nvim")
    " Neovim 专属
elseif has("gui_running")
    " GUI 专属
endif

" 函数
function! s:MyFunc(arg1, arg2) abort
    let l:result = a:arg1 + a:arg2
    return l:result
endfunction

" 自动命令
augroup MyAutoCmds
    autocmd!
    autocmd BufWritePost *.lua luafile %
    autocmd FileType python setlocal shiftwidth=4
augroup END

" 命令
command! -nargs=? -complete=file MyCmd call s:MyFunc(<f-args>)
```

### 5.2 Neovim Lua API

```lua
-- 变量
vim.g.my_var = 1          -- 全局变量 (let g:)
vim.b.my_var = 2          -- Buffer 局部 (let b:)
vim.w.my_var = 3          -- Window 局部 (let w:)
vim.o.number = true       -- :set
vim.bo.tabstop = 4        -- :setlocal (buffer)
vim.wo.wrap = false       -- :setlocal (window)
vim.opt.number = true     -- :set（推荐，支持更复杂操作）

-- 键映射
vim.keymap.set("n", "<leader>w", ":w<CR>", { desc = "保存", silent = true })
vim.keymap.set("v", "<leader>y", '"+y', { desc = "复制到系统剪贴板" })
vim.keymap.set("i", "jj", "<Esc>", { desc = "快速退出插入" })
vim.keymap.set("n", "<leader>h", ":nohlsearch<CR>", { desc = "清除搜索高亮" })

-- 自动命令
vim.api.nvim_create_autocmd("BufWritePre", {
    pattern = "*.lua",
    callback = function()
        -- 保存前执行
    end,
    group = vim.api.nvim_create_augroup("LuaAutoCmds", { clear = true }),
})

-- 用户命令
vim.api.nvim_create_user_command("MyCmd", function(opts)
    print("参数:", opts.args)
end, { nargs = "?", complete = "file" })

-- 高亮
vim.api.nvim_set_hl(0, "MyHighlight", { fg = "#ff0000", bold = true })
```

### 7.1 Neovim 配置目录结构

```
~/.config/nvim/
├── init.lua                  -- 入口
├── lua/
│   ├── config/
│   │   ├── options.lua       -- 基础选项
│   │   ├── keymaps.lua       -- 通用键映射
│   │   └── autocmds.lua      -- 自动命令
│   └── plugins/
│       ├── lsp.lua           -- LSP 配置
│       ├── cmp.lua           -- 补全配置
│       ├── telescope.lua     -- Telescope 配置
│       ├── treesitter.lua    -- Treesitter 配置
│       ├── git.lua           -- Git 相关
│       ├── ui.lua            -- 主题/状态栏/缓冲栏
│       ├── edit.lua          -- 编辑增强
│       └── dap.lua           -- 调试配置
├── snippet/                  -- 自定义代码片段
└── spell/                    -- 拼写检查文件
```

### 7.2 init.lua 结构

```lua
-- 加载基础配置
require("config.options")
require("config.keymaps")
require("config.autocmds")

-- 加载 lazy.nvim（自动加载 lua/plugins/ 下的所有文件）
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not vim.uv.fs_stat(lazypath) then
    vim.fn.system({
        "git", "clone", "--filter=blob:none",
        "https://github.com/folke/lazy.nvim.git",
        "--branch=stable", lazypath,
    })
end
vim.opt.rtp:prepend(lazypath)

require("lazy").setup("plugins", {
    change_detection = { notify = false },
    performance = {
        rtp = {
            disabled_plugins = {
                "gzip", "matchit", "matchparen", "netrwPlugin",
                "tarPlugin", "tohtml", "tutor", "zipPlugin",
            },
        },
    },
})
```
### 10.1 Vim 迁移到 Neovim

| Vim | Neovim 等价 |
|-----|-------------|
| `~/.vimrc` | `~/.config/nvim/init.lua` |
| `~/.vim/` | `~/.config/nvim/` |
| `set` | `vim.opt` |
| `let g:var` | `vim.g.var` |
| `nnoremap` | `vim.keymap.set("n", ...)` |
| `autocmd` | `vim.api.nvim_create_autocmd` |
| `function!` | `local function` |
| `vim-plug` | `lazy.nvim` |
| `coc.nvim` | `nvim-lspconfig` + `nvim-cmp` |

