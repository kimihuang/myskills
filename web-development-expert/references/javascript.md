# JavaScript 最佳实践与场景

> 遵守 SKILL.md 的输出语言规范、三阶段交付流程与注意事项。

## 五、JavaScript 最佳实践

### 5.1 设计模式应用

```javascript
/**
 * 发布订阅模式 (PubSub) — 用于组件间解耦通信
 */
class PubSub {
    constructor() {
        this.events = new Map();
    }

    on(event, callback) {
        if (!this.events.has(event)) {
            this.events.set(event, new Set());
        }
        this.events.get(event).add(callback);
        // 返回取消订阅函数
        return () => this.off(event, callback);
    }

    off(event, callback) {
        this.events.get(event)?.delete(callback);
    }

    emit(event, data) {
        this.events.get(event)?.forEach(cb => {
            try {
                cb(data);
            } catch (e) {
                console.error(`[PubSub] Error in "${event}" handler:`, e);
            }
        });
    }
}

// 全局事件总线
const bus = new PubSub();
```

```javascript
/**
 * 状态机模式 — 用于管理表单/UI 组件的复杂状态
 */
class StateMachine {
    constructor(initialState, transitions) {
        this.state = initialState;
        this.transitions = transitions;
        this.listeners = new Set();
    }

    transition(event) {
        const currentTransitions = this.transitions[this.state];
        if (!currentTransitions || !currentTransitions[event]) {
            console.warn(`无效转换: ${this.state} -> ${event}`);
            return false;
        }

        const prevState = this.state;
        this.state = currentTransitions[event];
        this._notify(prevState, this.state);
        return true;
    }

    onChange(callback) {
        this.listeners.add(callback);
        return () => this.listeners.delete(callback);
    }

    _notify(from, to) {
        this.listeners.forEach(cb => cb(from, to));
    }
}

// 示例：下载按钮状态机
const downloadFsm = new StateMachine('idle', {
    idle:    { start: 'downloading' },
    downloading: { complete: 'done', error: 'error' },
    error:   { retry: 'downloading', reset: 'idle' },
    done:    { reset: 'idle' }
});
```

### 5.2 DOM 操作封装

```javascript
/**
 * 轻量级 DOM 工具
 */
const $ = (selector, parent = document) => parent.querySelector(selector);
const $$ = (selector, parent = document) => [...parent.querySelectorAll(selector)];

/**
 * 创建带属性的元素
 */
function createElement(tag, attrs = {}, children = []) {
    const el = document.createElement(tag);

    for (const [key, value] of Object.entries(attrs)) {
        if (key === 'className') {
            el.className = value;
        } else if (key === 'dataset') {
            Object.assign(el.dataset, value);
        } else if (key.startsWith('on') && typeof value === 'function') {
            el.addEventListener(key.slice(2).toLowerCase(), value);
        } else if (key === 'style' && typeof value === 'object') {
            Object.assign(el.style, value);
        } else if (key === 'html') {
            el.innerHTML = value;
        } else {
            el.setAttribute(key, value);
        }
    }

    for (const child of children) {
        if (typeof child === 'string') {
            el.appendChild(document.createTextNode(child));
        } else if (child instanceof Node) {
            el.appendChild(child);
        }
    }

    return el;
}

// 使用示例
const card = createElement('div', { className: 'card' }, [
    createElement('h3', {}, ['标题']),
    createElement('p', {}, ['描述内容']),
    createElement('button', {
        className: 'btn btn-primary',
        onClick: () => console.log('clicked')
    }, ['操作'])
]);
```

### 5.3 事件委托模式

```javascript
/**
 * 事件委托 — 适用于动态添加的元素、列表项
 */
class Delegate {
    constructor(element) {
        this.element = element;
        this.handlers = new Map();
    }

    on(eventType, selector, handler) {
        const wrappedHandler = (e) => {
            const target = e.target.closest(selector);
            if (target && this.element.contains(target)) {
                handler.call(target, e, target);
            }
        };

        if (!this.handlers.has(eventType)) {
            this.handlers.set(eventType, new Map());
        }
        this.handlers.get(eventType).set(handler, wrappedHandler);

        this.element.addEventListener(eventType, wrappedHandler);
    }

    off(eventType, handler) {
        const wrappedHandler = this.handlers.get(eventType)?.get(handler);
        if (wrappedHandler) {
            this.element.removeEventListener(eventType, wrappedHandler);
            this.handlers.get(eventType).delete(handler);
        }
    }
}

// 使用示例
const delegate = new Delegate(document.getElementById('list'));
delegate.on('click', '.item .delete-btn', function(e) {
    this.closest('.item').remove();
});
```

### 5.4 表单验证

```javascript
/**
 * 声明式表单验证
 */
class FormValidator {
    constructor(formElement) {
        this.form = formElement;
        this.rules = new Map();
        this.errors = new Map();
        this._init();
    }

    _init() {
        // 收集所有带 data-validate 属性的字段
        this.form.querySelectorAll('[data-validate]').forEach(field => {
            const rules = field.dataset.validate.split('|');
            this.rules.set(field, rules);
        });

        // 实时验证（失焦时）
        this.form.addEventListener('blur', (e) => {
            if (this.rules.has(e.target)) {
                this.validateField(e.target);
            }
        }, true);

        // 提交时全量验证
        this.form.addEventListener('submit', (e) => {
            const isValid = this.validateAll();
            if (!isValid) e.preventDefault();
        });
    }

    validateField(field) {
        const rules = this.rules.get(field);
        const value = field.value.trim();

        for (const rule of rules) {
            if (rule === 'required' && !value) {
                return this._setError(field, '此字段为必填项');
            }
            if (rule === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
                return this._setError(field, '请输入有效的邮箱地址');
            }
            if (rule.startsWith('min:')) {
                const min = parseInt(rule.split(':')[1]);
                if (value.length < min) {
                    return this._setError(field, `最少需要 ${min} 个字符`);
                }
            }
            if (rule.startsWith('max:')) {
                const max = parseInt(rule.split(':')[1]);
                if (value.length > max) {
                    return this._setError(field, `最多允许 ${max} 个字符`);
                }
            }
        }

        return this._clearError(field);
    }

    validateAll() {
        let isValid = true;
        this.rules.forEach((_, field) => {
            if (!this.validateField(field)) isValid = false;
        });
        return isValid;
    }

    _setError(field, message) {
        this.errors.set(field, message);
        field.classList.add('invalid');
        // 查找关联的错误信息元素
        const errorEl = field.parentElement.querySelector('.error');
        if (errorEl) errorEl.textContent = message;
        return false;
    }

    _clearError(field) {
        this.errors.delete(field);
        field.classList.remove('invalid');
        const errorEl = field.parentElement.querySelector('.error');
        if (errorEl) errorEl.textContent = '';
        return true;
    }
}
```

### 5.5 本地存储封装

```javascript
/**
 * LocalStorage 封装 — 支持 JSON 序列化、过期时间、命名空间
 */
class Storage {
    constructor(prefix = 'app_') {
        this.prefix = prefix;
    }

    set(key, value, ttlMs = null) {
        const item = {
            value,
            timestamp: Date.now(),
            ttl: ttlMs
        };
        localStorage.setItem(this.prefix + key, JSON.stringify(item));
    }

    get(key) {
        const raw = localStorage.getItem(this.prefix + key);
        if (!raw) return null;

        try {
            const item = JSON.parse(raw);
            if (item.ttl && Date.now() - item.timestamp > item.ttl) {
                this.remove(key);
                return null;
            }
            return item.value;
        } catch {
            return null;
        }
    }

    remove(key) {
        localStorage.removeItem(this.prefix + key);
    }

    clear() {
        Object.keys(localStorage)
            .filter(k => k.startsWith(this.prefix))
            .forEach(k => localStorage.removeItem(k));
    }
}
```

### 5.6 HTTP 请求封装

```javascript
/**
 * 轻量级 HTTP 客户端
 */
class HttpClient {
    constructor(baseURL = '', defaultOptions = {}) {
        this.baseURL = baseURL;
        this.defaultOptions = {
            headers: { 'Content-Type': 'application/json' },
            ...defaultOptions
        };
        this.interceptors = {
            request: [],
            response: []
        };
    }

    async request(url, options = {}) {
        const mergedOptions = this._mergeOptions(options);
        let request = { url: this.baseURL + url, options: mergedOptions };

        // 请求拦截器
        for (const interceptor of this.interceptors.request) {
            request = await interceptor(request);
        }

        try {
            const response = await fetch(request.url, request.options);

            if (!response.ok) {
                const error = new Error(`HTTP ${response.status}: ${response.statusText}`);
                error.status = response.status;
                error.response = response;
                throw error;
            }

            let result = {
                data: null,
                status: response.status,
                headers: response.headers
            };

            const contentType = response.headers.get('content-type');
            if (contentType?.includes('application/json')) {
                result.data = await response.json();
            } else if (contentType?.includes('text')) {
                result.data = await response.text();
            } else {
                result.data = await response.blob();
            }

            // 响应拦截器
            for (const interceptor of this.interceptors.response) {
                result = await interceptor(result);
            }

            return result;
        } catch (error) {
            if (error.status) throw error;
            throw new Error(`网络请求失败: ${error.message}`);
        }
    }

    get(url, params = {}) {
        const query = new URLSearchParams(params).toString();
        const fullUrl = query ? `${url}?${query}` : url;
        return this.request(fullUrl, { method: 'GET' });
    }

    post(url, data) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    put(url, data) {
        return this.request(url, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    delete(url) {
        return this.request(url, { method: 'DELETE' });
    }

    _mergeOptions(options) {
        return {
            ...this.defaultOptions,
            ...options,
            headers: {
                ...this.defaultOptions.headers,
                ...options.headers
            }
        };
    }
}

// 使用示例
const api = new HttpClient('https://api.example.com/v1');
api.interceptors.request.push(async (req) => {
    const token = localStorage.getItem('token');
    req.options.headers.Authorization = `Bearer ${token}`;
    return req;
});
api.interceptors.response.push(async (res) => {
    if (res.status === 401) {
        window.location.href = '/login';
    }
    return res;
});
```
### 8.3 JavaScript 规范

- 使用 `const` 和 `let`，禁用 `var`
- 优先使用 `===` 而非 `==`
- 使用模板字符串而非字符串拼接
- 异步操作统一使用 `async/await`
- 错误必须处理（`.catch()` 或 `try/catch`）
- 函数保持单一职责（不超过 30 行为佳）
- 使用 `addEventListener` 而非 `onclick` 属性
- DOM 操作缓存查询结果
- 避免在循环中进行 DOM 操作（使用 `DocumentFragment` 或批量更新）
## 九、常见场景实现方案速查

### 9.1 深色模式切换

```javascript
function initDarkMode() {
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');
    const savedTheme = localStorage.getItem('theme');

    function applyTheme(theme) {
        if (theme === 'dark' || (theme === 'system' && prefersDark.matches)) {
            document.documentElement.setAttribute('data-theme', 'dark');
        } else {
            document.documentElement.removeAttribute('data-theme');
        }
    }

    // 初始应用
    applyTheme(savedTheme || 'system');

    // 监听系统主题变化
    prefersDark.addEventListener('change', () => {
        if (!localStorage.getItem('theme') || localStorage.getItem('theme') === 'system') {
            applyTheme('system');
        }
    });

    // 切换按钮
    document.getElementById('theme-toggle').addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        localStorage.setItem('theme', next);
        applyTheme(next);
    });
}
```

### 9.2 无限滚动

```javascript
function initInfiniteScroll(loadMoreCallback) {
    const options = {
        root: null,
        rootMargin: '200px',
        threshold: 0
    };

    let isLoading = false;

    const observer = new IntersectionObserver(async (entries) => {
        if (entries[0].isIntersecting && !isLoading) {
            isLoading = true;
            await loadMoreCallback();
            isLoading = false;
        }
    }, options);

    const sentinel = document.getElementById('scroll-sentinel');
    if (sentinel) observer.observe(sentinel);

    return () => observer.disconnect();
}
```

### 9.3 文件拖拽上传

```javascript
function initDragDrop(element, onFilesDrop) {
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        element.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
        });
    });

    element.addEventListener('dragover', () => {
        element.classList.add('drag-over');
    });

    element.addEventListener('dragleave', () => {
        element.classList.remove('drag-over');
    });

    element.addEventListener('drop', (e) => {
        element.classList.remove('drag-over');
        const files = [...e.dataTransfer.files];
        onFilesDrop(files);
    });
}
```

### 9.4 防抖与节流

```javascript
function debounce(fn, delay = 300) {
    let timer;
    return function(...args) {
        clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), delay);
    };
}

function throttle(fn, interval = 300) {
    let lastTime = 0;
    return function(...args) {
        const now = Date.now();
        if (now - lastTime >= interval) {
            lastTime = now;
            fn.apply(this, args);
        }
    };
}

// 使用示例
const handleSearch = debounce((query) => {
    console.log('搜索:', query);
}, 500);

const handleScroll = throttle(() => {
    console.log('滚动位置:', window.scrollY);
}, 100);
```

### 9.5 剪贴板操作

```javascript
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        return { success: true };
    } catch {
        // 降级方案
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        try {
            document.execCommand('copy');
            return { success: true };
        } catch {
            return { success: false, error: '复制失败' };
        } finally {
            textarea.remove();
        }
    }
}
```
