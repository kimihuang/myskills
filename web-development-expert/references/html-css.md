# HTML5 与 CSS3 最佳实践

> 遵守 SKILL.md 的输出语言规范、三阶段交付流程与注意事项。

## 三、HTML5 最佳实践

### 3.1 语义化文档结构

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="页面描述，SEO 关键">
    <title>页面标题</title>
    <link rel="stylesheet" href="styles/main.css">
</head>
<body>
    <!-- 页面头部 -->
    <header>
        <nav aria-label="主导航">
            <ul>
                <li><a href="/">首页</a></li>
                <li><a href="/about">关于</a></li>
            </ul>
        </nav>
    </header>

    <!-- 主要内容 -->
    <main>
        <article>
            <h1>文章标题（每个页面只有一个 h1）</h1>
            <section>
                <h2>章节标题</h2>
                <p>段落内容</p>
            </section>
        </article>
    </main>

    <!-- 侧边栏 -->
    <aside>
        <h2>相关内容</h2>
    </aside>

    <!-- 页面底部 -->
    <footer>
        <p>&copy; 2024 Company Name</p>
    </footer>

    <script src="scripts/main.js"></script>
</body>
</html>
```

### 3.2 表单设计

```html
<form id="user-form" novalidate>
    <!-- 文本输入 -->
    <div class="form-field">
        <label for="username">用户名</label>
        <input type="text"
               id="username"
               name="username"
               required
               minlength="3"
               maxlength="20"
               pattern="[a-zA-Z0-9_]+"
               aria-describedby="username-hint">
        <span id="username-hint" class="hint">3-20 个字符，仅字母数字下划线</span>
        <span class="error" role="alert"></span>
    </div>

    <!-- 下拉选择 -->
    <div class="form-field">
        <label for="role">角色</label>
        <select id="role" name="role" required>
            <option value="">请选择</option>
            <option value="admin">管理员</option>
            <option value="user">普通用户</option>
            <option value="viewer">只读用户</option>
        </select>
    </div>

    <!-- 复选框组 -->
    <fieldset>
        <legend>权限</legend>
        <label class="checkbox-label">
            <input type="checkbox" name="permissions" value="read"> 读取
        </label>
        <label class="checkbox-label">
            <input type="checkbox" name="permissions" value="write"> 写入
        </label>
    </fieldset>

    <button type="submit">提交</button>
</form>
```

### 3.3 无障碍核心要素

| ARIA 属性 | 用途 | 示例 |
|-----------|------|------|
| `aria-label` | 为元素提供可访问名称 | `<button aria-label="关闭弹窗">×</button>` |
| `aria-describedby` | 关联描述文本 | `<input aria-describedby="hint1">` |
| `aria-expanded` | 可展开控件状态 | `<button aria-expanded="false">菜单</button>` |
| `aria-hidden` | 从辅助功能树隐藏 | `<span aria-hidden="true">🎉</span>` |
| `aria-live` | 动态内容更新通知 | `<div aria-live="polite">...</div>` |
| `role` | 元素语义角色 | `<div role="alert">错误信息</div>` |
## 四、CSS3 最佳实践

### 4.1 CSS 变量与主题系统

```css
:root {
    /* 颜色系统 */
    --color-primary: #2563eb;
    --color-primary-hover: #1d4ed8;
    --color-danger: #dc2626;
    --color-success: #16a34a;
    --color-warning: #f59e0b;

    /* 中性色 */
    --color-bg: #ffffff;
    --color-bg-secondary: #f9fafb;
    --color-text: #111827;
    --color-text-secondary: #6b7280;
    --color-border: #d1d5db;

    /* 间距 */
    --spacing-xs: 4px;
    --spacing-sm: 8px;
    --spacing-md: 16px;
    --spacing-lg: 24px;
    --spacing-xl: 32px;

    /* 圆角 */
    --radius-sm: 4px;
    --radius-md: 8px;
    --radius-lg: 12px;

    /* 阴影 */
    --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
    --shadow-md: 0 4px 6px rgba(0,0,0,0.1);
    --shadow-lg: 0 10px 15px rgba(0,0,0,0.1);

    /* 字体 */
    --font-sans: system-ui, -apple-system, sans-serif;
    --font-mono: 'Fira Code', monospace;
    --font-size-sm: 0.875rem;
    --font-size-base: 1rem;
    --font-size-lg: 1.125rem;
    --font-size-xl: 1.25rem;
}

/* 暗色主题 */
[data-theme="dark"] {
    --color-bg: #1f2937;
    --color-bg-secondary: #111827;
    --color-text: #f9fafb;
    --color-text-secondary: #9ca3af;
    --color-border: #374151;
}
```

### 4.2 响应式布局策略

```css
/* Mobile First 策略：基础样式为移动端 */

/* --- 基础布局 (Mobile < 640px) --- */
.grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: var(--spacing-md);
    padding: var(--spacing-md);
}

/* --- 平板 (>= 640px) --- */
@media (min-width: 640px) {
    .grid {
        grid-template-columns: repeat(2, 1fr);
    }
}

/* --- 桌面 (>= 1024px) --- */
@media (min-width: 1024px) {
    .grid {
        grid-template-columns: repeat(3, 1fr);
        max-width: 1200px;
        margin: 0 auto;
    }
}

/* --- 容器查询示例 --- */
.card-container {
    container-type: inline-size;
}

@container (min-width: 400px) {
    .card {
        display: flex;
        flex-direction: row;
    }
}
```

### 4.3 常用交互组件样式

```css
/* 按钮系统 */
.btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: var(--spacing-xs);
    padding: var(--spacing-sm) var(--spacing-md);
    border: 1px solid transparent;
    border-radius: var(--radius-md);
    font-size: var(--font-size-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    user-select: none;
}

.btn:focus-visible {
    outline: 2px solid var(--color-primary);
    outline-offset: 2px;
}

.btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.btn-primary {
    background: var(--color-primary);
    color: white;
}

.btn-primary:hover:not(:disabled) {
    background: var(--color-primary-hover);
}

.btn-outline {
    background: transparent;
    border-color: var(--color-border);
    color: var(--color-text);
}

.btn-outline:hover:not(:disabled) {
    background: var(--color-bg-secondary);
}

/* Toast 通知 */
.toast {
    position: fixed;
    top: var(--spacing-lg);
    right: var(--spacing-lg);
    z-index: 1000;
    padding: var(--spacing-md) var(--spacing-lg);
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-lg);
    animation: slideIn 0.3s ease, fadeOut 0.3s ease 2.7s forwards;
}

@keyframes slideIn {
    from { transform: translateX(100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

@keyframes fadeOut {
    from { opacity: 1; }
    to { opacity: 0; }
}

/* Modal / Dialog */
.modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 999;
    animation: fadeIn 0.2s ease;
}

.modal-content {
    background: var(--color-bg);
    border-radius: var(--radius-lg);
    padding: var(--spacing-xl);
    max-width: 500px;
    width: 90%;
    max-height: 85vh;
    overflow-y: auto;
    box-shadow: var(--shadow-lg);
}

/* Loading Spinner */
.spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--color-border);
    border-top-color: var(--color-primary);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* Skeleton 加载占位 */
.skeleton {
    background: linear-gradient(90deg,
        var(--color-bg-secondary) 25%,
        var(--color-border) 50%,
        var(--color-bg-secondary) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: var(--radius-sm);
}

@keyframes shimmer {
    from { background-position: 200% 0; }
    to { background-position: -200% 0; }
}
```

### 4.4 实用工具类

```css
/* 隐藏但保留可访问性 */
.sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}

/* 文本截断 */
.truncate {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* 多行截断 */
.line-clamp-2 {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
```
### 8.1 HTML 规范

- 使用语义化标签（`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>`, `<footer>`）
- 图片必须有 `alt` 属性，装饰性图片用 `alt=""`
- 表单输入必须关联 `<label>`
- 每个页面只有一个 `<h1>`
- 使用 `aria-*` 属性增强无障碍
- `id` 命名使用 `kebab-case`
### 8.2 CSS 规范

- 使用 CSS 变量管理主题色、间距、字体等设计令牌
- 优先使用 Flexbox 和 Grid 布局
- 采用 Mobile First 响应式策略（`min-width` 断点）
- 类名使用 `kebab-case`
- 避免深层嵌套（最多 3 层）
- 动画优先使用 `transform` 和 `opacity`（GPU 加速）
- 使用 `rem` 作为字体单位，`px` 用于边框和精确尺寸
