# Neovim LSP 与补全参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 4.2 代码补全与 LSP

#### LSP 配置（Neovim 原生）

```lua
-- mason.nvim：LSP/DAP/Linter/Formatter 安装管理
{
    "williamboman/mason.nvim",
    build = ":MasonUpdate",
    config = function()
        require("mason").setup({
            ui = { border = "rounded", icons = {
                package_installed = "✓",
                package_pending = "➜",
                package_uninstalled = "✗",
            }},
        })
    end,
}

-- mason-lspconfig：桥接 mason 与 lspconfig
{
    "williamboman/mason-lspconfig.nvim",
    dependencies = { "williamboman/mason.nvim", "neovim/nvim-lspconfig" },
    config = function()
        require("mason-lspconfig").setup({
            ensure_installed = {
                "lua_ls", "pyright", "clangd",
                "gopls", "ts_ls", "rust_analyzer",
            },
            automatic_installation = true,
        })
    end,
}

-- nvim-lspconfig：LSP 客户端配置
{
    "neovim/nvim-lspconfig",
    event = { "BufReadPre", "BufNewFile" },
    config = function()
        local lspconfig = require("lspconfig")
        local util = require("lspconfig.util")

        -- 通用 on_attach 回调
        local on_attach = function(client, bufnr)
            local map = function(keys, func, desc)
                vim.keymap.set("n", keys, func, { buffer = bufnr, desc = "LSP: " .. desc })
            end
            map("gd", vim.lsp.buf.definition, "跳转定义")
            map("gD", vim.lsp.buf.declaration, "跳转声明")
            map("gr", vim.lsp.buf.references, "查找引用")
            map("gi", vim.lsp.buf.implementation, "跳转实现")
            map("K", vim.lsp.buf.hover, "悬浮文档")
            map("<leader>rn", vim.lsp.buf.rename, "重命名")
            map("<leader>ca", vim.lsp.buf.code_action, "代码操作")
            map("<leader>f", function() vim.lsp.buf.format({ async = true }) end, "格式化")
        end

        -- 通用 capabilities（配合 nvim-cmp）
        local capabilities = require("cmp_nvim_lsp").default_capabilities()

        -- 各语言 LSP 配置
        local servers = {
            lua_ls = {
                settings = {
                    Lua = {
                        runtime = { version = "LuaJIT" },
                        diagnostics = { globals = { "vim" } },
                        workspace = { library = vim.api.nvim_get_runtime_file("", true) },
                        telemetry = { enable = false },
                    },
                },
            },
            pyright = {},
            clangd = {
                cmd = { "clangd", "--background-index", "--clang-tidy" },
            },
            gopls = {},
            ts_ls = {},
            rust_analyzer = {
                settings = { ["rust-analyzer"] = { checkOnSave = { command = "clippy" } } },
            },
        }

        for server, opts in pairs(servers) do
            lspconfig[server].setup(vim.tbl_deep_extend("force", {
                on_attach = on_attach,
                capabilities = capabilities,
            }, opts))
        end
    end,
}
```

#### 补全配置（nvim-cmp）

```lua
{
    "hrsh7th/nvim-cmp",
    event = "InsertEnter",
    dependencies = {
        "hrsh7th/cmp-nvim-lsp",       -- LSP 补全源
        "hrsh7th/cmp-buffer",          -- Buffer 补全源
        "hrsh7th/cmp-path",            -- 路径补全源
        "hrsh7th/cmp-cmdline",         -- 命令行补全
        "L3MON4D3/LuaSnip",            -- 代码片段引擎
        "saadparwaiz1/cmp_luasnip",    -- LuaSnip 补全源
        "rafamadriz/friendly-snippets", -- 预置代码片段
    },
    config = function()
        local cmp = require("cmp")
        local luasnip = require("luasnip")

        cmp.setup({
            snippet = {
                expand = function(args) luasnip.lsp_expand(args.body) end,
            },
            mapping = cmp.mapping.preset.insert({
                ["<C-b>"] = cmp.mapping.scroll_docs(-4),
                ["<C-f>"] = cmp.mapping.scroll_docs(4),
                ["<C-Space>"] = cmp.mapping.complete(),
                ["<C-e>"] = cmp.mapping.abort(),
                ["<CR>"] = cmp.mapping.confirm({ select = true }),
                ["<Tab>"] = cmp.mapping(function(fallback)
                    if cmp.visible() then
                        cmp.select_next_item()
                    elseif luasnip.expand_or_jumpable() then
                        luasnip.expand_or_jump()
                    else
                        fallback()
                    end
                end, { "i", "s" }),
                ["<S-Tab>"] = cmp.mapping(function(fallback)
                    if cmp.visible() then
                        cmp.select_prev_item()
                    elseif luasnip.jumpable(-1) then
                        luasnip.jump(-1)
                    else
                        fallback()
                    end
                end, { "i", "s" }),
            }),
            sources = cmp.config.sources({
                { name = "nvim_lsp", priority = 1000 },
                { name = "luasnip", priority = 750 },
                { name = "buffer", priority = 500 },
                { name = "path", priority = 250 },
            }),
            formatting = {
                format = function(entry, vim_item)
                    local source_names = {
                        nvim_lsp = "[LSP]",
                        luasnip = "[Snip]",
                        buffer = "[Buf]",
                        path = "[Path]",
                    }
                    vim_item.menu = source_names[entry.source.name] or ""
                    return vim_item
                end,
            },
        })

        -- 命令行补全
        cmp.setup.cmdline(":", {
            mapping = cmp.mapping.preset.cmdline(),
            sources = cmp.config.sources({ { name = "path" } }, { { name = "cmdline" } }),
        })
    end,
}
```

#### Vim LSP 方案：coc.nvim

```vim
" coc.nvim — VS Code 补全体验的 Vim 版
Plug 'neoclide/coc.nvim', {'branch': 'release'}

" 常用扩展安装
" :CocInstall coc-clangd coc-pyright coc-go coc-rust-analyzer coc-json coc-yaml coc-lua

" Tab 补全
inoremap <silent><expr> <TAB>
      \ coc#pum#visible() ? coc#pum#next(1) :
      \ CheckBackspace() ? "\<Tab>" :
      \ coc#refresh()
inoremap <expr><S-TAB> coc#pum#visible() ? coc#pum#prev(1) : "\<C-h>"

" 跳转定义
nmap <silent> gd <Plug>(coc-definition)
nmap <silent> gy <Plug>(coc-type-definition)
nmap <silent> gi <Plug>(coc-implementation)
nmap <silent> gr <Plug>(coc-references)
nnoremap <silent> K :call ShowDocumentation()<CR>
```

