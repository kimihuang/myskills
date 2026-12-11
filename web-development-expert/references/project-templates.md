# 方案输出与页面模板

> 遵守 SKILL.md 的输出语言规范、三阶段交付流程与注意事项。

### 2.2 方案输出模板

分析需求后，按以下模板输出方案：

```markdown
## 需求分析

### 目标用户与场景
<用户画像和核心操作场景>

### 功能清单
| 优先级 | 功能 | 说明 |
|--------|------|------|
| P0 | xxx | 核心功能，必须实现 |
| P1 | xxx | 重要功能，应该实现 |
| P2 | xxx | 锦上添花，可选实现 |

### 数据模型 (JSON Schema)
```json
{
  "type": "object",
  "properties": {
    "key": { "type": "string" }
  }
}
```

### 界面结构
<页面布局 ASCII 图或组件树>

### 技术方案
- 实现方式：纯静态 / 框架 / SPA
- 选择理由：
- 依赖项（如有）：

### 文件结构
```
├── index.html
├── styles/
│   └── main.css
├── scripts/
│   └── main.js
└── data/
    └── config.json
```
### 7.2 单文件完整页面模板

提供一个可落地的完整页面模板，包含所有必要元素：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="页面描述">
    <title>应用标题</title>
    <style>
        /* ========== CSS 变量 ========== */
        :root {
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --bg: #ffffff;
            --bg-secondary: #f9fafb;
            --text: #111827;
            --text-secondary: #6b7280;
            --border: #d1d5db;
            --radius: 8px;
            --shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        /* ========== Reset ========== */
        *, *::before, *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: system-ui, -apple-system, sans-serif;
            color: var(--text);
            background: var(--bg-secondary);
            line-height: 1.6;
            min-height: 100vh;
        }

        /* ========== 布局 ========== */
        .app-container {
            max-width: 800px;
            margin: 0 auto;
            padding: 24px 16px;
        }

        /* ========== 顶部栏 ========== */
        .app-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 16px 0;
            margin-bottom: 24px;
            border-bottom: 1px solid var(--border);
        }

        .app-title { font-size: 1.5rem; font-weight: 700; }

        /* ========== 卡片 ========== */
        .card {
            background: var(--bg);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 24px;
            margin-bottom: 16px;
        }

        /* ========== 表单 ========== */
        .form-group {
            margin-bottom: 16px;
        }

        .form-group label {
            display: block;
            font-size: 0.875rem;
            font-weight: 500;
            margin-bottom: 4px;
            color: var(--text);
        }

        .form-group input,
        .form-group select,
        .form-group textarea {
            width: 100%;
            padding: 8px 12px;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            font-size: 0.9375rem;
            transition: border-color 0.2s;
            background: var(--bg);
            color: var(--text);
        }

        .form-group input:focus,
        .form-group select:focus,
        .form-group textarea:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(37,99,235,0.1);
        }

        .form-group .error {
            color: #dc2626;
            font-size: 0.8125rem;
            margin-top: 4px;
            display: none;
        }

        .form-group input.invalid + .error {
            display: block;
        }

        /* ========== 按钮 ========== */
        .btn {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 8px 16px;
            border: none;
            border-radius: var(--radius);
            font-size: 0.875rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }

        .btn-primary {
            background: var(--primary);
            color: white;
        }

        .btn-primary:hover { background: var(--primary-hover); }

        .btn-danger {
            background: #dc2626;
            color: white;
        }

        /* ========== 列表 ========== */
        .item-list {
            list-style: none;
        }

        .item-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid var(--border);
        }

        .item-row:last-child { border-bottom: none; }

        /* ========== 空状态 ========== */
        .empty-state {
            text-align: center;
            padding: 48px 24px;
            color: var(--text-secondary);
        }

        .empty-state svg {
            width: 64px;
            height: 64px;
            margin-bottom: 16px;
            opacity: 0.3;
        }

        /* ========== Toast ========== */
        .toast-container {
            position: fixed;
            top: 24px;
            right: 24px;
            z-index: 1000;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .toast {
            padding: 12px 20px;
            border-radius: var(--radius);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            animation: toastIn 0.3s ease;
            font-size: 0.875rem;
        }

        .toast-success { background: #16a34a; color: white; }
        .toast-error { background: #dc2626; color: white; }
        .toast-info { background: var(--primary); color: white; }

        @keyframes toastIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }

        /* ========== 响应式 ========== */
        @media (max-width: 640px) {
            .app-container { padding: 16px 12px; }
            .card { padding: 16px; }
        }
    </style>
</head>
<body>
    <div class="app-container">
        <header class="app-header">
            <h1 class="app-title">应用标题</h1>
        </header>

        <!-- 表单区域 -->
        <div class="card" id="form-card">
            <h2>添加项目</h2>
            <form id="main-form">
                <div class="form-group">
                    <label for="title">标题</label>
                    <input type="text" id="title" required
                           placeholder="请输入标题">
                    <span class="error"></span>
                </div>
                <div class="form-group">
                    <label for="desc">描述</label>
                    <textarea id="desc" rows="3" placeholder="请输入描述"></textarea>
                </div>
                <button type="submit" class="btn btn-primary">提交</button>
            </form>
        </div>

        <!-- 列表区域 -->
        <div class="card" id="list-card">
            <h2>项目列表 (<span id="item-count">0</span>)</h2>
            <ul class="item-list" id="item-list"></ul>
            <div class="empty-state" id="empty-state">
                <svg viewBox="0 0 24 24" fill="currentColor">
                    <path d="M19 5v14H5V5h14m0-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/>
                </svg>
                <p>暂无项目，添加第一个吧</p>
            </div>
        </div>
    </div>

    <div class="toast-container" id="toast-container"></div>

    <script>
        // ========== 数据管理层 ==========
        const STORAGE_KEY = 'app_items';

        function loadItems() {
            try {
                const raw = localStorage.getItem(STORAGE_KEY);
                return raw ? JSON.parse(raw) : [];
            } catch {
                return [];
            }
        }

        function saveItems(items) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
        }

        // ========== Toast 通知 ==========
        function showToast(message, type = 'info') {
            const container = document.getElementById('toast-container');
            const toast = document.createElement('div');
            toast.className = `toast toast-${type}`;
            toast.textContent = message;
            container.appendChild(toast);
            setTimeout(() => {
                toast.style.opacity = '0';
                toast.style.transition = 'opacity 0.3s';
                setTimeout(() => toast.remove(), 300);
            }, 3000);
        }

        // ========== 渲染 ==========
        function renderList(items) {
            const listEl = document.getElementById('item-list');
            const emptyEl = document.getElementById('empty-state');
            const countEl = document.getElementById('item-count');

            countEl.textContent = items.length;

            if (items.length === 0) {
                listEl.innerHTML = '';
                emptyEl.style.display = 'block';
                return;
            }

            emptyEl.style.display = 'none';
            listEl.innerHTML = items.map((item, index) => `
                <li class="item-row">
                    <div>
                        <strong>${escapeHtml(item.title)}</strong>
                        ${item.desc ? `<p style="color:var(--text-secondary);font-size:0.875rem">${escapeHtml(item.desc)}</p>` : ''}
                        <small style="color:var(--text-secondary)">${new Date(item.createdAt).toLocaleString()}</small>
                    </div>
                    <button class="btn btn-danger"
                            onclick="deleteItem(${index})"
                            aria-label="删除 ${escapeHtml(item.title)}">
                        删除
                    </button>
                </li>
            `).join('');
        }

        function escapeHtml(str) {
            const div = document.createElement('div');
            div.textContent = str;
            return div.innerHTML;
        }

        // ========== 操作 ==========
        function addItem(title, desc) {
            const items = loadItems();
            items.unshift({
                id: crypto.randomUUID(),
                title: title.trim(),
                desc: desc.trim(),
                createdAt: new Date().toISOString()
            });
            saveItems(items);
            renderList(items);
            showToast('添加成功', 'success');
        }

        function deleteItem(index) {
            const items = loadItems();
            const deleted = items.splice(index, 1)[0];
            saveItems(items);
            renderList(items);
            showToast(`已删除 "${deleted.title}"`, 'info');
        }

        // ========== 表单处理 ==========
        document.getElementById('main-form').addEventListener('submit', function(e) {
            e.preventDefault();
            const titleInput = document.getElementById('title');

            if (!titleInput.value.trim()) {
                titleInput.classList.add('invalid');
                titleInput.parentElement.querySelector('.error').textContent = '标题不能为空';
                return;
            }

            titleInput.classList.remove('invalid');
            addItem(titleInput.value, document.getElementById('desc').value);
            this.reset();
        });

        // ========== 初始化 ==========
        document.addEventListener('DOMContentLoaded', () => {
            renderList(loadItems());
        });
    </script>
</body>
</html>
```
