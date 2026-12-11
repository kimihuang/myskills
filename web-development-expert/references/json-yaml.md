# JSON/YAML 配置处理

> 遵守 SKILL.md 的输出语言规范、三阶段交付流程与注意事项。

## 六、JSON / YAML 配置处理

### 6.1 JSON Schema 设计指南

```json
{
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://example.com/schemas/user-profile.json",
    "title": "用户配置",
    "description": "用户个人资料和应用偏好配置",
    "type": "object",
    "required": ["id", "username", "email"],
    "properties": {
        "id": {
            "type": "string",
            "format": "uuid",
            "description": "用户唯一标识"
        },
        "username": {
            "type": "string",
            "minLength": 3,
            "maxLength": 20,
            "pattern": "^[a-zA-Z0-9_]+$",
            "description": "用户名，3-20个字符"
        },
        "email": {
            "type": "string",
            "format": "email"
        },
        "role": {
            "type": "string",
            "enum": ["admin", "editor", "viewer"],
            "default": "viewer"
        },
        "preferences": {
            "type": "object",
            "properties": {
                "theme": {
                    "type": "string",
                    "enum": ["light", "dark", "system"],
                    "default": "system"
                },
                "language": {
                    "type": "string",
                    "enum": ["zh-CN", "en-US", "ja-JP"],
                    "default": "zh-CN"
                },
                "notifications": {
                    "type": "object",
                    "properties": {
                        "email": { "type": "boolean", "default": true },
                        "browser": { "type": "boolean", "default": false }
                    }
                }
            }
        },
        "tags": {
            "type": "array",
            "items": { "type": "string" },
            "maxItems": 10,
            "uniqueItems": true
        },
        "createdAt": {
            "type": "string",
            "format": "date-time"
        }
    }
}
```

### 6.2 JavaScript JSON Schema 验证

```javascript
/**
 * 轻量级 JSON Schema 验证器（支持常用关键字）
 */
class JsonValidator {
    constructor(schema) {
        this.schema = schema;
    }

    validate(data) {
        this.errors = [];
        this._validate(data, this.schema, '');
        return {
            valid: this.errors.length === 0,
            errors: this.errors
        };
    }

    _validate(data, schema, path) {
        if (schema.type && typeof data !== schema.type) {
            this.errors.push(`${path}: 期望类型 ${schema.type}，实际 ${typeof data}`);
            return;
        }

        switch (schema.type) {
            case 'object':
                this._validateObject(data, schema, path);
                break;
            case 'array':
                this._validateArray(data, schema, path);
                break;
            case 'string':
                this._validateString(data, schema, path);
                break;
            case 'number':
            case 'integer':
                this._validateNumber(data, schema, path);
                break;
        }
    }

    _validateObject(data, schema, path) {
        if (schema.required) {
            for (const key of schema.required) {
                if (!(key in data)) {
                    this.errors.push(`${path}.${key}: 缺少必需字段`);
                }
            }
        }

        if (schema.properties) {
            for (const [key, propSchema] of Object.entries(schema.properties)) {
                if (key in data) {
                    this._validate(data[key], propSchema, `${path}.${key}`);
                }
            }
        }
    }

    _validateArray(data, schema, path) {
        if (schema.minItems && data.length < schema.minItems) {
            this.errors.push(`${path}: 数组元素不能少于 ${schema.minItems} 个`);
        }
        if (schema.maxItems && data.length > schema.maxItems) {
            this.errors.push(`${path}: 数组元素不能多于 ${schema.maxItems} 个`);
        }
        if (schema.uniqueItems && new Set(data).size !== data.length) {
            this.errors.push(`${path}: 数组元素必须唯一`);
        }
        if (schema.items) {
            data.forEach((item, i) => this._validate(item, schema.items, `${path}[${i}]`));
        }
    }

    _validateString(data, schema, path) {
        if (schema.minLength && data.length < schema.minLength) {
            this.errors.push(`${path}: 字符串长度不能少于 ${schema.minLength}`);
        }
        if (schema.maxLength && data.length > schema.maxLength) {
            this.errors.push(`${path}: 字符串长度不能多于 ${schema.maxLength}`);
        }
        if (schema.pattern && !new RegExp(schema.pattern).test(data)) {
            this.errors.push(`${path}: 不匹配模式 ${schema.pattern}`);
        }
        if (schema.enum && !schema.enum.includes(data)) {
            this.errors.push(`${path}: 值必须是 [${schema.enum.join(', ')}] 之一`);
        }
        if (schema.format === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data)) {
            this.errors.push(`${path}: 无效的邮箱格式`);
        }
        if (schema.format === 'date-time' && isNaN(Date.parse(data))) {
            this.errors.push(`${path}: 无效的日期时间格式`);
        }
    }

    _validateNumber(data, schema, path) {
        if (schema.minimum !== undefined && data < schema.minimum) {
            this.errors.push(`${path}: 值不能小于 ${schema.minimum}`);
        }
        if (schema.maximum !== undefined && data > schema.maximum) {
            this.errors.push(`${path}: 值不能大于 ${schema.maximum}`);
        }
    }
}
```

### 6.3 YAML 配置设计指南

```yaml
# 应用配置文件 (config.yaml)
# YAML 支持注释，推荐用于复杂配置

# --- 服务配置 ---
server:
  host: '0.0.0.0'
  port: 8080
  cors:
    origins:
      - 'http://localhost:3000'
      - 'https://example.com'
    methods: &allowed_methods  # 锚点：可被引用
      - GET
      - POST
      - PUT
      - DELETE
    maxAge: 86400  # 预检请求缓存时间(秒)

# --- 数据库配置 ---
database:
  default: &default_db  # 锚点定义
    driver: postgresql
    host: localhost
    port: 5432
    pool:
      min: 2
      max: 10
      idleTimeout: 30000

  # 不同环境的数据库配置
  development:
    <<: *default_db  # 合并默认配置
    database: myapp_dev
    username: dev_user
    password: dev_pass

  production:
    <<: *default_db
    database: myapp_prod
    username: prod_user
    password: ${DB_PASSWORD}  # 环境变量引用（需运行时替换）

  test:
    driver: sqlite
    database: ':memory:'

# --- 日志配置 ---
logging:
  level: info  # debug | info | warn | error
  format: json  # json | text
  outputs:
    - type: console
      level: info
    - type: file
      level: warn
      path: /var/log/myapp/error.log
      maxSize: 10MB
      maxFiles: 5

# --- 应用特性开关 ---
features:
  darkMode: true
  analytics: false
  beta:
    newDashboard: false
    experimentalAPI: false

# --- 多文档示例（用 --- 分隔）---
# ---
# 第二个文档
# another_key: value
```

### 6.4 JavaScript YAML 解析与生成

```javascript
/**
 * 简易 YAML 解析器（核心子集）
 * 完整场景建议使用 js-yaml 库
 */
class SimpleYaml {
    static parse(yamlString) {
        const lines = yamlString.split('\n');
        const result = {};
        const anchors = new Map();
        let currentPath = [];
        let currentIndent = 0;
        let currentObj = result;
        const indentStack = [{ obj: result, indent: 0 }];

        for (let i = 0; i < lines.length; i++) {
            let line = lines[i];

            // 跳过空行和注释
            if (!line.trim() || line.trim().startsWith('#')) continue;
            // 多文档分隔符
            if (line.trim() === '---') continue;

            const indent = line.search(/\S/);
            const trimmed = line.trim();

            // 处理锚点定义 &anchor
            const anchorMatch = trimmed.match(/^(\w+):\s*&(\w+)\s*$/);
            if (anchorMatch) {
                const [, key, anchor] = anchorMatch;
                const value = this._parseValue('');
                anchors.set(anchor, value);
                currentObj[key] = value;
                continue;
            }

            // 处理锚点引用 *anchor
            const refMatch = trimmed.match(/^(\w+):\s*\*(\w+)\s*$/);
            if (refMatch) {
                const [, key, ref] = refMatch;
                currentObj[key] = anchors.get(ref);
                continue;
            }

            // 处理缩进变化
            if (indent < currentIndent) {
                while (indentStack.length > 1 &&
                       indentStack[indentStack.length - 1].indent >= indent) {
                    indentStack.pop();
                }
                currentObj = indentStack[indentStack.length - 1].obj;
            }
            currentIndent = indent;

            // 解析键值对
            const kvMatch = trimmed.match(/^([\w-]+):\s*(.*)$/);
            if (kvMatch) {
                const [, key, valueStr] = kvMatch;
                const value = this._parseValue(valueStr);

                if (value === undefined && this._isNextLineArray(lines, i)) {
                    // 数组块
                    currentObj[key] = this._parseBlockArray(lines, i + 1);
                } else if (value === undefined && this._hasMoreIndented(lines, i, indent)) {
                    // 嵌套对象
                    const newObj = {};
                    currentObj[key] = newObj;
                    indentStack.push({ obj: newObj, indent });
                    currentObj = newObj;
                } else {
                    currentObj[key] = value;
                }
            }

            // 处理数组项 - item
            const itemMatch = trimmed.match(/^-\s*(.*)$/);
            if (itemMatch && Array.isArray(currentObj)) {
                currentObj.push(this._parseValue(itemMatch[1]));
            }
        }

        return result;
    }

    static _parseValue(str) {
        if (!str || str === '~') return str === '~' ? null : undefined;
        if (str === 'true') return true;
        if (str === 'false') return false;
        if (/^\d+$/.test(str)) return parseInt(str);
        if (/^\d+\.\d+$/.test(str)) return parseFloat(str);
        if ((str.startsWith('"') && str.endsWith('"')) ||
            (str.startsWith("'") && str.endsWith("'"))) {
            return str.slice(1, -1);
        }
        return str;
    }

    static _isNextLineArray(lines, index) {
        if (index + 1 >= lines.length) return false;
        return lines[index + 1].trim().startsWith('- ');
    }

    static _parseBlockArray(lines, start) {
        const result = [];
        for (let i = start; i < lines.length; i++) {
            const trimmed = lines[i].trim();
            if (!trimmed || trimmed.startsWith('#')) continue;
            if (trimmed.startsWith('- ')) {
                result.push(this._parseValue(trimmed.slice(2)));
            } else {
                break;
            }
        }
        return result;
    }

    static _hasMoreIndented(lines, index, baseIndent) {
        if (index + 1 >= lines.length) return false;
        const nextIndent = lines[index + 1].search(/\S/);
        return nextIndent > baseIndent;
    }

    /**
     * 将 JavaScript 对象序列化为 YAML
     */
    static stringify(obj, indent = 0) {
        const prefix = '  '.repeat(indent);
        const lines = [];

        if (Array.isArray(obj)) {
            for (const item of obj) {
                if (typeof item === 'object' && item !== null) {
                    const childLines = this.stringify(item, indent + 1);
                    lines.push(`${prefix}- ${childLines[0].trim()}`);
                    lines.push(...childLines.slice(1));
                } else {
                    lines.push(`${prefix}- ${this._formatScalar(item)}`);
                }
            }
        } else if (typeof obj === 'object' && obj !== null) {
            for (const [key, value] of Object.entries(obj)) {
                if (typeof value === 'object' && value !== null) {
                    lines.push(`${prefix}${key}:`);
                    lines.push(...this.stringify(value, indent + 1));
                } else {
                    lines.push(`${prefix}${key}: ${this._formatScalar(value)}`);
                }
            }
        }

        return lines;
    }

    static _formatScalar(value) {
        if (value === null) return '~';
        if (value === undefined) return '~';
        if (typeof value === 'boolean') return value ? 'true' : 'false';
        if (typeof value === 'number') return String(value);
        if (typeof value === 'string' && /[:#{}[\]&*!|>'"@`]/.test(value)) {
            return `"${value}"`;
        }
        return String(value);
    }
}
```
### 8.4 JSON/YAML 规范

- JSON 文件使用 2 空格缩进
- JSON key 必须使用双引号
- JSON 文件末尾不要有逗号
- YAML 文件使用 2 空格缩进（不用 Tab）
- YAML 配置项使用 `kebab-case` 命名
- 复杂配置提供 JSON Schema 描述
