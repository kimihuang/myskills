# Vim/Neovim 性能优化与排错参考

> 遵守 SKILL.md 的输出语言规范与分析指导原则。

### 8.1 启动速度诊断

```lua
-- 检查启动时间
-- vim --startuptime /tmp/nvim_start.log

-- 使用 lazy.nvim 内置分析
-- :Lazy profile

-- 使用 impatient（旧版，Neovim 0.9+ 已内置）
-- Neovim 0.9+ 自动启用 Lua 缓存
```

### 8.2 优化策略

1. **延迟加载**：非即用插件必须设置 `lazy = true` + 加载条件
2. **禁用内置插件**：`disabled_plugins` 剔除不需要的
3. **减少 VimScript**：Neovim 用 Lua 替代 VimScript 配置
4. **减少 `Plug`/`use` 调用**：合并小配置
5. **避免同步操作**：不使用 `system()` 等阻塞调用
6. **按需加载 LSP**：不是所有语言都需启动
7. **使用内置功能**：能用内置不用插件（如 `vim.lsp` vs coc.nvim）

### 8.3 常见性能陷阱

| 问题 | 原因 | 解决 |
|------|------|------|
| 启动慢 | 全量加载插件 | 使用延迟加载 |
| Insert 卡顿 | 补全源太多 | 减少补全源，设置 `vim.opt.pumheight` |
| 大文件卡顿 | Treesitter 解析巨大文件 | 设置 `vim.opt.max_filesize`，大文件禁用 TS |
| 搜索慢 | `grep` 遍历大目录 | 配置 `file_ignore_patterns`，使用 `rg` |
| 光标移动卡 | `cursorline` 重绘 | 大文件禁用 |

```lua
-- 大文件性能保护
vim.api.nvim_create_autocmd("BufReadPre", {
    callback = function()
        local filesize = vim.fn.getfsize(vim.fn.expand("<afile>"))
        if filesize > 1024 * 1024 then  -- > 1MB
            vim.opt_local.eventignore = "all"
            vim.opt_local.foldmethod = "manual"
            vim.b.large_file = true
        end
    end,
})
```
### 9.1 配置问题

| 问题 | 排查方法 |
|------|----------|
| 插件不加载 | `:Lazy load <plugin>` 或检查延迟加载条件 |
| LSP 不启动 | `:LspInfo` 查看状态，`:Mason` 检查安装 |
| 补全不工作 | `:CmpStatus`（nvim-cmp），检查 `capabilities` |
| 主题不生效 | 确认 `termguicolors` 已开启，终端支持真彩色 |
| 键位冲突 | `:verbose map <key>` 查看映射来源 |
| Treesitter 高亮异常 | `:TSInstall <lang>` 安装解析器，`:TSUpdate` 更新 |

### 9.2 调试技巧

```lua
-- 查看运行时路径
:echo &rtp

-- 查看已加载脚本
:scriptnames

-- 查看映射
:map <leader>f
:verbose map <leader>f  -- 显示定义位置

-- 查看高亮组
:Inspect

-- 查看 LSP 日志
:lua vim.cmd('edit ' .. vim.lsp.get_log_path())

-- 检查健康状态
:checkhealth
:checkhealth lsp
:checkhealth treesitter

-- 查看插件加载时间
:Lazy profile

-- 查看事件触发
:au BufReadPost
```
