# M001 - 系统架构与基础设施模块 PRD

## 一、模块概述

### 1.1 基本信息
- **模块ID**: M001
- **模块名称**: 系统架构与基础设施
- **优先级**: 高
- **依赖模块**: 无（基础模块）

### 1.2 模块目标
本模块负责整个Hermes本地可视化面板的架构设计、技术选型、项目结构规范、API接口规范定义、部署配置等基础设施建设。为其他所有功能模块提供统一的技术底座和运行环境。

---

## 二、技术选型

### 2.1 后端技术栈
| 技术项 | 选型 | 说明 |
|--------|------|------|
| 运行时 | Python 3.9+ | 与Hermes生态兼容 |
| Web框架 | FastAPI | 轻量级、高性能、自动生成API文档 |
| ASGI服务器 | Uvicorn | FastAPI推荐的ASGI服务器 |
| YAML解析 | PyYAML | 标准YAML库 |
| 文件备份 | shutil | Python标准库 |

### 2.2 前端技术栈
| 技术项 | 选型 | 说明 |
|--------|------|------|
| 框架 | Vue 3 + Composition API | 现代前端框架 |
| 构建工具 | Vite | 快速开发构建 |
| UI组件库 | Element Plus | Vue3生态成熟组件库 |
| 代码编辑器 | Monaco Editor | VSCode同款编辑器，支持多语言语法高亮 |
| 状态管理 | Pinia | Vue3官方推荐状态管理 |
| 路由 | Vue Router 4 | Vue3官方路由 |
| HTTP客户端 | Axios | 统一HTTP请求封装 |

### 2.3 项目运行环境
- **操作系统**: MacOS (适配Hermes原生环境)
- **运行端口**: 可配置，默认 `8080`
- **数据根目录**: 固定 `/Users/zhouguangsheng/.hermes/`
- **浏览器支持**: Chrome、Safari、Edge 最新版

---

## 三、项目目录结构

### 3.1 整体目录结构
```
hermes-dashboard/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI入口
│   │   ├── config.py          # 配置管理
│   │   ├── models/            # 数据模型
│   │   ├── routers/           # API路由
│   │   ├── services/          # 业务逻辑
│   │   └── utils/             # 工具函数
│   ├── requirements.txt       # Python依赖
│   └── .env.example           # 环境变量示例
│
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── main.js            # 入口文件
│   │   ├── App.vue            # 根组件
│   │   ├── router/            # 路由配置
│   │   ├── stores/            # Pinia状态管理
│   │   ├── views/             # 页面组件
│   │   │   ├── Dashboard/
│   │   │   ├── Sessions/
│   │   │   ├── Skills/
│   │   │   ├── Configs/
│   │   │   └── Settings/
│   │   ├── components/        # 公共组件
│   │   ├── api/               # API接口封装
│   │   ├── utils/             # 工具函数
│   │   └── assets/            # 静态资源
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
│
├── scripts/                    # 部署脚本
│   ├── start.sh               # 一键启动脚本
│   ├── stop.sh                # 停止脚本
│   └── install.sh             # 依赖安装脚本
│
├── doc/
│   └── prd/                   # PRD文档目录
│
└── README.md
```

### 3.2 后端路由模块划分
```
backend/app/routers/
├── __init__.py
├── dashboard.py    # 仪表盘API
├── sessions.py     # 会话管理API
├── skills.py       # 技能管理API
├── configs.py      # 配置文件API
└── system.py       # 系统功能API
```

### 3.3 前端页面路由结构
```
/                    # 仪表盘首页
/sessions            # 会话列表
/sessions/:id        # 会话详情
/skills              # 技能列表
/skills/:id          # 技能详情/编辑
/configs             # 配置文件列表
/configs/:filename   # 配置文件编辑
/settings            # 系统设置
```

---

## 四、API接口规范

### 4.1 统一接口前缀
- **前缀**: `/api/v1`

### 4.2 统一返回格式
```json
{
  "code": 200,
  "msg": "success",
  "data": {}
}
```

### 4.3 错误码定义
| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 501 | 文件操作失败 |
| 502 | 配置格式错误 |

### 4.4 HTTP方法规范
| 方法 | 用途 |
|------|------|
| GET | 查询数据 |
| POST | 创建数据、提交表单 |
| PUT | 更新数据 |
| DELETE | 删除数据 |

---

## 五、统一数据模型

### 5.1 会话(Session)数据结构
```typescript
interface Session {
  id: string;                    // 会话ID
  created_at: string;            // 创建时间 (ISO格式)
  updated_at: string;            // 更新时间
  model: string;                 // 使用的模型
  skills: string[];              // 关联的技能ID列表
  turn_count: number;            // 对话轮次
  title?: string;                // 会话标题(可选)
  messages: Message[];           // 消息列表
}

interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  model?: string;               // 仅assistant消息有
}
```

### 5.2 技能(Skill)数据结构
```typescript
interface Skill {
  id: string;                    // 技能ID
  name: string;                  // 技能名称
  description: string;           // 描述
  status: 'enabled' | 'disabled'; // 状态
  created_at: string;            // 创建时间
  updated_at: string;            // 更新时间
  config: SkillConfig;           // 完整配置
  raw_content: string;           // 原始YAML内容
}

interface SkillConfig {
  name: string;
  description: string;
  triggers?: string[];           // 触发关键词
  prompt?: string;               // 系统提示词
  rules?: string[];              // 规则列表
  source?: string;               // 源码(如果有)
  metadata?: Record<string, any>;
}
```

### 5.3 配置文件(Config)数据结构
```typescript
interface ConfigFile {
  filename: string;              // 文件名
  path: string;                  // 完整路径
  size: number;                  // 文件大小(字节)
  modified_at: string;           // 修改时间
  type: 'yaml' | 'json';         // 文件类型
  content: string;               // 文件内容
  is_main: boolean;              // 是否为主配置(config.yaml)
}
```

---

## 六、前端主题规范

### 6.1 亮色主题 (Light)
| 变量名 | 值 | 用途 |
|--------|-----|------|
| --bg-primary | #FFFFFF | 主背景 |
| --bg-secondary | #F5F7FA | 次级背景 |
| --text-primary | #303133 | 主文字 |
| --text-secondary | #606266 | 次级文字 |
| --border-color | #DCDFE6 | 边框色 |
| --primary-color | #409EFF | 主色调(蓝) |
| --success-color | #67C23A | 成功色 |
| --warning-color | #E6A23C | 警告色 |
| --danger-color | #F56C6C | 危险色 |

### 6.2 暗色主题 (Dark)
| 变量名 | 值 | 用途 |
|--------|-----|------|
| --bg-primary | #1E1E1E | 主背景 |
| --bg-secondary | #252526 | 次级背景 |
| --text-primary | #E0E0E0 | 主文字 |
| --text-secondary | #A0A0A0 | 次级文字 |
| --border-color | #3C3C3C | 边框色 |
| --primary-color | #569CD6 | 主色调(蓝) |
| --success-color | #4EC9B0 | 成功色 |
| --warning-color | #DCDCAA | 警告色 |
| --danger-color | #F14C4C | 危险色 |

---

## 七、部署与启动配置

### 7.1 环境变量配置 (.env)
```env
# 后端配置
HOST=127.0.0.1
PORT=8080
DEBUG=true

# Hermes目录
HERMES_ROOT=/Users/zhouguangsheng/.hermes

# 前端配置
VITE_API_BASE_URL=http://localhost:8080
```

### 7.2 一键启动脚本 (start.sh)
```bash
#!/bin/bash

echo "🚀 启动 Hermes Dashboard..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 请先安装 Python 3.9+"
    exit 1
fi

# 检查并安装后端依赖
cd backend
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

# 启动后端
echo "🔧 启动后端服务 (端口 8080)..."
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload &
BACKEND_PID=$!

# 等待后端启动
sleep 2

# 启动前端
cd ../frontend
echo "🎨 启动前端服务..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ Hermes Dashboard 已启动!"
echo "📍 访问地址: http://localhost:5173"
echo "📖 API文档: http://localhost:8080/docs"
echo ""
echo "按 Ctrl+C 停止服务"

# 等待用户中断
trap "echo ''; echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT

wait
```

---

## 八、模块验收标准

### 8.1 功能验收
- [ ] 后端服务可正常启动并监听指定端口
- [ ] 前端服务可正常启动并访问
- [ ] API文档自动生成 (FastAPI /docs)
- [ ] 前后端跨域配置正常
- [ ] 亮色/暗色主题切换正常
- [ ] 统一返回格式正确

### 8.2 代码质量
- [ ] 后端代码遵循PEP8规范
- [ ] 前端代码使用ESLint规范
- [ ] 项目结构清晰，模块划分合理
- [ ] 关键代码有必要注释

### 8.3 文档
- [ ] README.md 包含项目说明和启动指南
- [ ] 各模块PRD文档完整
- [ ] API接口文档自动生成
