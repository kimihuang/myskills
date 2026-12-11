# Vim/Neovim 工作流参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 1.1 Vim 编辑模型

Vim 基于 **模式（Mode）** 编辑模型：

| 模式 | 用途 | 进入方式 | 退出方式 |
|------|------|----------|----------|
| Normal | 导航与操作 | 默认 | — |
| Insert | 文本输入 | `i/a/o/O/s` | `Esc` |
| Visual | 文本选择 | `v/V/Ctrl-v` | `Esc` |
| Command-line | 命令执行 | `:/?!` | `Enter/Esc` |
| Replace | 文本替换 | `R` | `Esc` |
| Select | 选择模式 | `gh` | `Esc` |

**核心语法**：`[count][operator][motion]` 或 `[count][motion][operator]`（操作符待决模式）

```
d2w    → 删除 2 个单词
3dd    → 删除 3 行
ci"    → 修改双引号内内容
yt,    → 复制到逗号前
```

### 6.4 常用命令

```vim
" 替换
:s/old/new/g          " 当前行替换
:%s/old/new/gc        " 全文替换（确认）
:5,10s/old/new/g      " 范围替换
:'<,'>s/old/new/g     " 选中区域替换

" 排序
:sort                 " 行排序
:sort!                " 逆序
:sort /pattern/       " 按匹配内容排序

" 全局命令
:g/pattern/d          " 删除匹配行
:g!/pattern/d         " 删除不匹配行
:g/pattern/norm @q    " 匹配行执行宏

" 外部命令
:%!python -m json.tool  " 格式化 JSON
:'<,'>!clang-format     " 格式化选中区域
:read !ls               " 插入命令输出
```
### 11.1 C/C++ 嵌入式开发

```lua
-- 核心插件
-- clangd + cmake-tools + nvim-dap (cppdbg)
{
    "Civitasv/cmake-tools.nvim",
    ft = { "cmake", "c", "cpp" },
    config = function()
        require("cmake-tools").setup({})
    end,
}

-- clangd 配置
lspconfig.clangd.setup({
    cmd = { "clangd", "--background-index", "--clang-tidy",
            "--header-insertion=never", "--compile-commands-dir=build" },
    on_attach = on_attach,
    capabilities = capabilities,
})
```

### 11.2 Python 开发

```lua
-- pyright + black + isort + debugpy
lspconfig.pyright.setup({})
null_ls.register({
    null_ls.builtins.formatting.black,
    null_ls.builtins.formatting.isort,
    null_ls.builtins.diagnostics.flake8,
})
-- DAP: debugpy
dap.adapters.python = {
    type = "executable",
    command = "python",
    args = { "-m", "debugpy.adapter" },
}
```

### 11.3 Go 开发

```lua
-- gopls + gofmt + goimports + delve
lspconfig.gopls.setup({
    settings = { gopls = { analyses = { unusedparams = true }, staticcheck = true } },
})
-- conform
formatters_by_ft = { go = { "gofmt", "goimports" } }
-- DAP: delve
dap.adapters.delve = {
    type = "server",
    port = "${port}",
    executable = { command = "dlv", args = { "dap", "-l", "127.0.0.1:${port}" } },
}
```

### 11.4 Rust 开发

```lua
-- rust-analyzer + cargo + rustfmt
lspconfig.rust_analyzer.setup({
    settings = {
        ["rust-analyzer"] = {
            checkOnSave = { command = "clippy" },
            cargo = { allFeatures = true },
            procMacro = { enable = true },
        },
    },
})
```

### 11.5 前端开发

```lua
-- ts_ls + eslint + prettier
lspconfig.ts_ls.setup({})
lspconfig.eslint.setup({})
formatters_by_ft = {
    javascript = { "prettier" },
    typescript = { "prettier" },
    css = { "prettier" },
    html = { "prettier" },
}
-- tailwindcss
lspconfig.tailwindcss.setup({})
```
### 12.1 远程 Neovim

```lua
-- remote-nvim.nvim：远程 Neovim 开发
{
    "amitds1997/remote-nvim.nvim",
    version = "*",
    dependencies = { "nvim-lua/plenary.nvim", "MunifTanjim/nui.nvim" },
    config = true,
}
-- :RemoteStart 开始远程连接
```

### 12.2 SSH 远程编辑

```bash
# 本地 Neovim 编辑远程文件（通过 sshfs）
sshfs user@host:/path /mnt/remote

# 或使用 vim 的内置远程编辑
# 在远程机器上运行 nvim，本地通过 SSH 连接
ssh -t user@host "nvim"
```
