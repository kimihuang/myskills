# Vim/Neovim 插件参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 3.1 插件管理器对比

| 管理器 | 语言 | 启动方式 | 特点 | 推荐场景 |
|--------|------|----------|------|----------|
| **lazy.nvim** | Lua | 延迟加载 | 最快，结构化配置，锁文件 | Neovim 首选 |
| **packer.nvim** | Lua | 延迟加载 | 已停止维护 | 不推荐新项目 |
| **vim-plug** | VimScript | 按需加载 | 简单易用，Vim/Neovim 通用 | Vim 用户首选 |
| **dein.vim** | VimScript | 延迟加载 | 高性能，复杂配置 | 日本 Vim 社区 |
| **paq-nvim** | Lua | 延迟加载 | 极简，仅安装/更新 | 追求极简 |
| Vundle | VimScript | 全量加载 | 最早流行，已过时 | 不推荐 |

### 3.2 lazy.nvim 配置（Neovim 推荐）

```lua
-- bootstrap lazy.nvim
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not vim.uv.fs_stat(lazypath) then
    vim.fn.system({
        "git", "clone", "--filter=blob:none",
        "https://github.com/folke/lazy.nvim.git",
        "--branch=stable", lazypath
    })
end
vim.opt.rtp:prepend(lazypath)

-- 插件配置
require("lazy").setup({
    -- 单插件
    "tpope/vim-sleuth",

    -- 带配置的插件
    {
        "folke/which-key.nvim",
        event = "VeryLazy",
        config = function()
            require("which-key").setup({})
        end,
    },

    -- 延迟加载策略
    {
        "nvim-telescope/telescope.nvim",
        cmd = "Telescope",           -- 命令触发时加载
        keys = { "<leader>f" },      -- 按键触发时加载
        event = "BufReadPost",       -- 事件触发时加载
        module = "telescope",        -- 模块 require 时加载
        ft = { "lua", "python" },    -- 特定文件类型加载
        lazy = true,                 -- 手动标记为延迟加载
    },
}, {
    -- lazy.nvim 自身配置
    install = { colorscheme = { "habamax" } },
    checker = { enabled = true },    -- 自动检查更新
    performance = {
        rtp = {
            disabled_plugins = {     -- 禁用内置插件加速启动
                "gzip", "matchit", "matchparen",
                "netrwPlugin", "tarPlugin", "tohtml",
                "tutor", "zipPlugin",
            },
        },
    },
})
```

### 3.3 vim-plug 配置（Vim 通用）

```vim
" 安装 vim-plug
" curl -fLo ~/.vim/autoload/plug.vim --create-dirs \
"     https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim

call plug#begin('~/.vim/plugged')

" 基础
Plug 'tpope/vim-sleuth'
Plug 'tpope/vim-surround'
Plug 'tpope/vim-commentary'

" 按需加载
Plug 'junegunn/fzf', { 'do': { -> fzf#install() } }
Plug 'junegunn/fzf.vim'
Plug 'neoclide/coc.nvim', {'branch': 'release'}

call plug#end()
```

### 3.4 延迟加载策略

| 策略 | lazy.nvim | vim-plug | 说明 |
|------|-----------|----------|------|
| 按命令 | `cmd = "Telescope"` | `on: 'Telescope'` | 执行命令时加载 |
| 按按键 | `keys = { "<leader>f" }` | 无直接支持 | 按键映射时加载 |
| 按事件 | `event = "BufReadPost"` | 无直接支持 | 触发事件时加载 |
| 按文件类型 | `ft = { "python" }` | `for: ['python']` | 打开特定文件类型时 |
| 按模块 | `module = "telescope"` | 无 | `require()` 时加载 |
### 4.1 文件浏览与导航

| 插件 | 类型 | 特点 | 推荐度 |
|------|------|------|--------|
| **nvim-tree.lua** | 文件树 | Neovim 原生，图标，Git 集成 | ★★★★★ |
| **neo-tree.nvim** | 文件树 | 多源（文件/git/buffer），浮动窗口 | ★★★★★ |
| **oil.nvim** | 目录编辑 | 编辑目录如编辑文本，极简 | ★★★★☆ |
| **telescope.nvim** | 模糊搜索 | 全功能 fuzzy finder，可扩展 | ★★★★★ |
| **fzf.vim** | 模糊搜索 | 轻量快速，依赖 fzf 二进制 | ★★★★☆ |
| **harpoon** | 快速切换 | 标记常用文件，一键跳转 | ★★★★☆ |
| **vim-vinegar** | netrw 增强 | 增强内置文件浏览器 | ★★★☆☆ |

```lua
-- nvim-tree 配置
{
    "nvim-tree/nvim-tree.lua",
    dependencies = { "nvim-tree/nvim-web-devicons" },
    keys = {
        { "<leader>e", "<cmd>NvimTreeToggle<cr>", desc = "文件树" },
    },
    config = function()
        require("nvim-tree").setup({
            view = { width = 30 },
            renderer = {
                group_empty = true,
                icons = { show = { git = true, folder = true, file = true } },
            },
            filters = { dotfiles = false },
            git = { enable = true, ignore = false },
            actions = { open_file = { quit_on_open = false } },
        })
    end,
}

-- telescope 配置
{
    "nvim-telescope/telescope.nvim",
    branch = "0.1.x",
    dependencies = { "nvim-lua/plenary.nvim" },
    cmd = "Telescope",
    keys = {
        { "<leader>ff", "<cmd>Telescope find_files<cr>", desc = "查找文件" },
        { "<leader>fg", "<cmd>Telescope live_grep<cr>", desc = "全局搜索" },
        { "<leader>fb", "<cmd>Telescope buffers<cr>", desc = "切换 Buffer" },
        { "<leader>fh", "<cmd>Telescope help_tags<cr>", desc = "帮助标签" },
        { "<leader>fo", "<cmd>Telescope oldfiles<cr>", desc = "最近文件" },
        { "<leader>fd", "<cmd>Telescope diagnostics<cr>", desc = "诊断列表" },
        { "<leader>fr", "<cmd>Telescope lsp_references<cr>", desc = "引用跳转" },
        { "<leader>fs", "<cmd>Telescope lsp_document_symbols<cr>", desc = "文档符号" },
    },
    config = function()
        require("telescope").setup({
            defaults = {
                file_ignore_patterns = { "node_modules", ".git/", "dist/", "build/" },
                layout_config = {
                    horizontal = { preview_width = 0.55 },
                    vertical = { mirror = false },
                },
            },
            pickers = {
                find_files = { theme = "dropdown", previewer = false },
            },
        })
        -- 扩展
        pcall(require("telescope").load_extension, "fzf")
    end,
}

-- telescope-fzf-native（C 扩展加速）
{
    "nvim-telescope/telescope-fzf-native.nvim",
    build = "make",
    cond = function() return vim.fn.executable("make") == 1 end,
}
```

### 4.3 语法高亮与代码理解

```lua
-- Treesitter 配置
{
    "nvim-treesitter/nvim-treesitter",
    build = ":TSUpdate",
    event = { "BufReadPre", "BufNewFile" },
    config = function()
        require("nvim-treesitter.configs").setup({
            ensure_installed = {
                "c", "cpp", "lua", "python", "go", "rust",
                "javascript", "typescript", "json", "yaml",
                "html", "css", "bash", "vim", "vimdoc", "markdown",
            },
            auto_install = true,
            highlight = { enable = true },
            indent = { enable = true },
            incremental_selection = {
                enable = true,
                keymaps = {
                    init_selection = "<C-space>",
                    node_incremental = "<C-space>",
                    scope_incremental = "<C-s>",
                    node_decremental = "<C-backspace>",
                },
            },
            textobjects = {
                select = {
                    enable = true,
                    lookahead = true,
                    keymaps = {
                        ["af"] = "@function.outer",
                        ["if"] = "@function.inner",
                        ["ac"] = "@class.outer",
                        ["ic"] = "@class.inner",
                    },
                },
                move = {
                    enable = true,
                    set_jumps = true,
                    goto_next_start = { ["]m"] = "@function.outer" },
                    goto_next_end = { ["]M"] = "@function.outer" },
                    goto_previous_start = { ["[m"] = "@function.outer" },
                    goto_previous_end = { ["[M"] = "@function.outer" },
                },
            },
        })
    end,
}

-- treesitter-textobjects（已包含在上方配置中）
-- treesitter-context：固定当前函数头
{
    "nvim-treesitter/nvim-treesitter-context",
    event = "VeryLazy",
    config = function()
        require("treesitter-context").setup({
            max_lines = 3,
            min_window_height = 20,
        })
    end,
}
```

### 4.4 Git 集成

```lua
-- gitsigns.nvim：行级 Git 标记
{
    "lewis6991/gitsigns.nvim",
    event = { "BufReadPre", "BufNewFile" },
    config = function()
        require("gitsigns").setup({
            signs = {
                add = { text = "│" },
                change = { text = "│" },
                delete = { text = "_" },
                topdelete = { text = "‾" },
                changedelete = { text = "~" },
                untracked = { text = "┆" },
            },
            on_attach = function(bufnr)
                local gs = package.loaded.gitsigns
                local function map(mode, l, r, desc)
                    vim.keymap.set(mode, l, r, { buffer = bufnr, desc = desc })
                end
                map("n", "]h", gs.next_hunk, "下一处修改")
                map("n", "[h", gs.prev_hunk, "上一处修改")
                map("n", "<leader>hs", gs.stage_hunk, "暂存修改块")
                map("n", "<leader>hr", gs.reset_hunk, "重置修改块")
                map("n", "<leader>hp", gs.preview_hunk, "预览修改")
                map("n", "<leader>hb", function() gs.blame_line({ full = true }) end, "Blame 行")
                map("n", "<leader>hd", gs.diffthis, "Diff 当前文件")
            end,
        })
    end,
}

-- fugitive.vim：Git 命令集成（Vim/Neovim 通用）
{
    "tpope/vim-fugitive",
    cmd = { "Git", "Gdiffsplit", "Gread", "Gwrite", "Ggrep", "GMove", "GDelete" },
    keys = {
        { "<leader>gs", "<cmd>Git<cr>", desc = "Git 状态" },
        { "<leader>gl", "<cmd>Git log --oneline -20<cr>", desc = "Git 日志" },
        { "<leader>gp", "<cmd>Git push<cr>", desc = "Git push" },
    },
}

-- lazygit 集成
{
    "kdheepak/lazygit.nvim",
    cmd = "LazyGit",
    keys = { { "<leader>gg", "<cmd>LazyGit<cr>", desc = "LazyGit" } },
}
```

### 4.5 编辑增强

```lua
-- autopairs
{
    "windwp/nvim-autopairs",
    event = "InsertEnter",
    config = function()
        require("nvim-autopairs").setup({
            check_ts = true,  -- Treesitter 感知
            ts_config = { lua = { "string", "source" }, javascript = { "string", "template_string" } },
        })
        -- 与 nvim-cmp 集成
        local cmp_autopairs = require("nvim-autopairs.completion.cmp")
        local cmp = require("cmp")
        cmp.event:on("confirm_done", cmp_autopairs.on_confirm_done())
    end,
}

-- 注释
{
    "numToStr/Comment.nvim",
    keys = {
        { "gcc", mode = "n", desc = "行注释" },
        { "gc", mode = { "n", "v" }, desc = "注释操作" },
        { "gbc", mode = "n", desc = "块注释" },
        { "gb", mode = { "n", "v" }, desc = "块注释操作" },
    },
    config = function()
        require("Comment").setup({
            toggler = { line = "gcc", block = "gbc" },
            opleader = { line = "gc", block = "gb" },
            extra = { above = "gcO", below = "gco", eol = "gcA" },
        })
    end,
}

-- surround（括号/引号环绕）
-- VimScript 版本：tpope/vim-surround
-- Neovim 增强版：
{
    "kylechui/nvim-surround",
    version = "*",
    event = "VeryLazy",
    config = function()
        require("nvim-surround").setup({})
    end,
}
-- 操作说明：
-- ys{motion}{char}  → 添加环绕   ysaw" → 给单词加引号
-- ds{char}           → 删除环绕   ds"   → 删除引号
-- cs{old}{new}       → 修改环绕   cs"'  → 双引号改单引号

-- 多光标
{
    "smoka7/multicursors.nvim",
    event = "VeryLazy",
    config = function()
        require("multicursors").setup({})
    end,
}

-- 移动增强
{
    "ggandor/leap.nvim",
    event = "VeryLazy",
    config = function()
        require("leap").setup({})
        require("leap").add_default_mappings()
    end,
}
-- 操作：s{char}{char} 快速跳转

-- 更好的文本对象
{
    "wellle/targets.vim",  -- 更多文本对象：aa/ia（参数），a,/i,（逗号间）
    event = "VeryLazy",
}
```

### 4.6 UI 增强

```lua
-- 主题
{
    "folke/tokyonight.nvim",
    lazy = false,
    priority = 1000,
    config = function()
        require("tokyonight").setup({ style = "moon" })
        vim.cmd.colorscheme("tokyonight-moon")
    end,
}

-- 其他优秀主题：
-- catppuccin/nvim     — 温暖柔和
-- rose-pine/neovim    — 优雅复古
-- nvimdev/dashboard-nvim — 启动面板
-- alexanderfelix/nvim-base16 — base16 配色

-- 状态栏
{
    "nvim-lualine/lualine.nvim",
    event = "VeryLazy",
    config = function()
        require("lualine").setup({
            options = {
                theme = "auto",
                section_separators = "",
                component_separators = "",
            },
            sections = {
                lualine_a = { "mode" },
                lualine_b = { "branch", "diff", "diagnostics" },
                lualine_c = { { "filename", path = 1 } },
                lualine_x = { "encoding", "fileformat", "filetype" },
                lualine_y = { "progress" },
                lualine_z = { "location" },
            },
        })
    end,
}

-- Tab 栏
{
    "akinsho/bufferline.nvim",
    event = "VeryLazy",
    config = function()
        require("bufferline").setup({
            options = {
                mode = "buffers",
                diagnostics = "nvim_lsp",
                separator_style = "thin",
                show_buffer_close_icons = true,
            },
        })
        vim.keymap.set("n", "<S-h>", "<cmd>BufferLineCyclePrev<cr>", { desc = "前一个 Buffer" })
        vim.keymap.set("n", "<S-l>", "<cmd>BufferLineCycleNext<cr>", { desc = "后一个 Buffer" })
        vim.keymap.set("n", "<leader>bd", "<cmd>bdelete<cr>", { desc = "关闭 Buffer" })
    end,
}

-- which-key：按键提示
{
    "folke/which-key.nvim",
    event = "VeryLazy",
    config = function()
        require("which-key").setup({
            window = { border = "rounded" },
        })
        require("which-key").register({
            ["<leader>"] = {
                f = { name = "查找", },
                b = { name = "Buffer", },
                g = { name = "Git", },
                l = { name = "LSP", },
                t = { name = "切换", },
                s = { name = "搜索", },
            },
        })
    end,
}

-- 缩进线
{
    "lukas-reineke/indent-blankline.nvim",
    event = "VeryLazy",
    config = function()
        require("ibl").setup({
            indent = { char = "│" },
            scope = { enabled = true },
        })
    end,
}

-- 通知
{
    "rcarriga/nvim-notify",
    event = "VeryLazy",
    config = function()
        vim.notify = require("notify")
        require("notify").setup({ timeout = 2000, max_height = 10 })
    end,
}

-- 仪表盘
{
    "goolord/alpha-nvim",
    event = "VimEnter",
    config = function()
        local alpha = require("alpha")
        local dashboard = require("alpha.themes.dashboard")
        dashboard.section.buttons.val = {
            dashboard.button("f", "查找文件", ":Telescope find_files <CR>"),
            dashboard.button("r", "最近文件", ":Telescope oldfiles <CR>"),
            dashboard.button("e", "新建文件", ":ene <BAR> startinsert <CR>"),
            dashboard.button("q", "退出", ":qa<CR>"),
        }
        alpha.setup(dashboard.config)
    end,
}
```

### 4.7 调试与测试

```lua
-- DAP（Debug Adapter Protocol）
{
    "mfussenegger/nvim-dap",
    dependencies = {
        "rcarriga/nvim-dap-ui",           -- 调试 UI
        "theHamsta/nvim-dap-virtual-text", -- 虚拟文本显示变量
        "nvim-telescope/telescope-dap.nvim",
    },
    keys = {
        { "<leader>db", "<cmd>DapToggleBreakpoint<cr>", desc = "断点" },
        { "<leader>dc", "<cmd>DapContinue<cr>", desc = "继续" },
        { "<leader>di", "<cmd>DapStepInto<cr>", desc = "步入" },
        { "<leader>do", "<cmd>DapStepOver<cr>", desc = "步过" },
        { "<leader>du", "<cmd>lua require('dapui').toggle()<cr>", desc = "调试 UI" },
    },
    config = function()
        local dap = require("dap")
        local dapui = require("dapui")
        dapui.setup()
        dap.listeners.after.event_initialized["dapui_config"] = dapui.open
        dap.listeners.before.event_terminated["dapui_config"] = dapui.close
    end,
}

-- 各语言 DAP 配置
-- C/C++: nvim-dap 调试适配器
-- vim.fn.sign_define("DapBreakpoint", { text = "●", texthl = "DiagnosticSignError" })

-- 测试
{
    "nvim-neotest/neotest",
    dependencies = {
        "nvim-lua/plenary.nvim",
        "nvim-neotest/neotest-python",    -- Python
        "rouge8/neotest-rust",             -- Rust
    },
    keys = {
        { "<leader>tt", function() require("neotest").run.run() end, desc = "运行最近测试" },
        { "<leader>tf", function() require("neotest").run.run(vim.fn.expand("%")) end, desc = "运行当前文件测试" },
        { "<leader>to", function() require("neotest").output.open({ enter = true }) end, desc = "测试输出" },
        { "<leader>ts", function() require("neotest").summary.toggle() end, desc = "测试摘要" },
    },
}
```

### 4.8 格式化与 Lint

```lua
-- none-ls.nvim（原 null-ls）：统一格式化与 lint 接入 LSP
{
    "nvimtools/none-ls.nvim",
    event = { "BufReadPre", "BufNewFile" },
    dependencies = { "nvim-lua/plenary.nvim" },
    config = function()
        local null_ls = require("null-ls")
        null_ls.setup({
            sources = {
                -- 格式化
                null_ls.builtins.formatting.stylua,       -- Lua
                null_ls.builtins.formatting.prettier,     -- JS/TS/CSS/HTML
                null_ls.builtins.formatting.black,        -- Python
                null_ls.builtins.formatting.clang_format, -- C/C++
                null_ls.builtins.formatting.shfmt,        -- Shell
                null_ls.builtins.formatting.goimports,    -- Go imports
                -- Lint
                null_ls.builtins.diagnostics.flake8,      -- Python
                null_ls.builtins.diagnostics.shellcheck,  -- Shell
            },
            on_attach = function(client, bufnr)
                if client.supports_method("textDocument/formatting") then
                    vim.api.nvim_create_autocmd("BufWritePre", {
                        buffer = bufnr,
                        callback = function()
                            vim.lsp.buf.format({ bufnr = bufnr })
                        end,
                    })
                end
            end,
        })
    end,
}

-- conform.nvim：专注格式化（更轻量）
{
    "stevearc/conform.nvim",
    event = { "BufWritePre" },
    cmd = { "ConformInfo" },
    config = function()
        require("conform").setup({
            formatters_by_ft = {
                lua = { "stylua" },
                python = { "black" },
                cpp = { "clang_format" },
                javascript = { "prettier" },
                go = { "gofmt", "goimports" },
                sh = { "shfmt" },
                ["*"] = { "codespell" },
            },
            format_on_save = {
                timeout_ms = 500,
                lsp_fallback = true,
            },
        })
    end,
}
```

### 4.9 终端与项目管理

```lua
-- 终端
{
    "akinsho/toggleterm.nvim",
    version = "*",
    keys = { { "<c-\\>", "<cmd>ToggleTerm<cr>", desc = "终端" } },
    config = function()
        require("toggleterm").setup({
            size = 20,
            open_mapping = [[<c-\>]],
            direction = "float", -- "horizontal" / "vertical" / "float" / "tab"
            float_opts = { border = "rounded" },
        })
    end,
}

-- 项目管理
{
    "ahmedkhalf/project.nvim",
    config = function()
        require("project_nvim").setup({
            detection_methods = { "pattern", ".git" },
            patterns = { ".git", "Makefile", "package.json", "Cargo.toml", "go.mod" },
        })
        require("telescope").load_extension("projects")
    end,
}
```
### 10.2 经典 Vim 插件的 Neovim 替代

| Vim 插件 | Neovim 替代 | 说明 |
|----------|-------------|------|
| ctrlp.vim | telescope.nvim | 模糊搜索 |
| NERDTree | nvim-tree/neo-tree | 文件树 |
| syntastic | nvim-lint / null-ls | 语法检查 |
| YouCompleteMe | nvim-cmp + LSP | 代码补全 |
| airline | lualine.nvim | 状态栏 |
| fzf.vim | telescope.nvim | 模糊搜索 |
| vim-startify | alpha-nvim / dashboard | 启动页 |
| indentLine | indent-blankline | 缩进线 |
| vim-gitgutter | gitsigns.nvim | Git 标记 |

