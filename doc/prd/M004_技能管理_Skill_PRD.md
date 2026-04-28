# M004 - 技能管理(Skill)模块 PRD

## 一、模块概述

### 1.1 基本信息
- **模块ID**: M004
- **模块名称**: 技能管理(Skill)
- **优先级**: 高
- **依赖模块**: M001(系统架构与基础设施)

### 1.2 模块目标
提供完整的技能配置管理功能，包括技能列表展示、技能详情查看、在线编辑(表单+代码双模式)、启用/禁用切换、技能删除、语法校验等操作。技能是Hermes的核心扩展机制，本模块让用户可以直观地管理和编辑所有技能。

---

## 二、功能需求

### 2.1 功能列表

| 功能ID | 功能名称 | 功能描述 | 优先级 |
|--------|----------|----------|--------|
| F4-001 | 技能列表展示 | 展示所有技能的基本信息列表 | 高 |
| F4-002 | 技能状态筛选 | 按启用/禁用状态筛选技能 | 高 |
| F4-003 | 技能搜索 | 按名称/描述搜索技能 | 高 |
| F4-004 | 技能详情查看 | 查看技能完整配置 | 高 |
| F4-005 | 表单模式编辑 | 使用表单界面编辑技能配置 | 高 |
| F4-006 | 代码模式编辑 | 使用代码编辑器编辑YAML | 高 |
| F4-007 | 语法校验 | 编辑时实时校验YAML语法 | 高 |
| F4-008 | 启用/禁用 | 切换技能启用状态 | 高 |
| F4-009 | 技能删除 | 删除技能文件 | 中 |
| F4-010 | 新建技能 | 创建新技能模板 | 中 |

### 2.2 功能详细描述

#### F4-001: 技能列表展示

**功能描述**：
以卡片或表格形式展示所有技能的基本信息，支持快速查看状态和基本属性。

**列表字段**：
| 字段名 | 类型 | 描述 |
|--------|------|------|
| 技能名称 | string | 技能显示名称 |
| 技能ID | string | 技能唯一标识(文件名) |
| 状态 | enum | enabled/disabled |
| 描述 | string | 技能简要描述 |
| 创建时间 | datetime | 技能创建时间 |
| 更新时间 | datetime | 最后更新时间 |
| 操作 | - | 编辑、启用/禁用、删除 |

**展示形式**：
支持两种展示模式切换：
1. **卡片模式**(默认)：每个技能一个卡片，展示名称、状态、描述、快捷操作
2. **表格模式**：传统表格，信息更紧凑

**前端卡片示例**：
```
┌─────────────────────────────────────────────┐
│  🔧 代码审查助手          [启用] 绿色标签    │
│  ─────────────────────────────────────────── │
│  智能审查代码质量，提供优化建议和最佳实践     │
│                                              │
│  创建: 2026-04-01    更新: 2026-04-24      │
│                                              │
│  [编辑]  [禁用]  [删除]                       │
└─────────────────────────────────────────────┘
```

**状态标签样式**：
- 启用状态：绿色背景 `#67C23A`，文字"启用"
- 禁用状态：灰色背景 `#909399`，文字"禁用"

---

#### F4-005 & F4-006: 双模式编辑

**功能描述**：
提供两种编辑模式，满足不同用户习惯：
- **表单模式**：适合新手，可视化表单界面
- **代码模式**：适合高级用户，直接编辑YAML

**技能配置数据结构**：
```yaml
# 技能配置文件示例 (code_review.yaml)
name: 代码审查助手
description: 智能审查代码质量，提供优化建议和最佳实践
status: enabled

# 触发规则
triggers:
  - 代码审查
  - 审查代码
  - 代码优化
  - code review

# 系统提示词
prompt: |
  你是一位资深代码审查专家，擅长发现代码中的问题并提供优化建议。
  请按照以下步骤进行代码审查：
  1. 检查语法错误和潜在bug
  2. 评估代码性能
  3. 检查安全性问题
  4. 提供代码风格建议
  5. 给出优化后的代码示例

# 执行规则
rules:
  - 始终保持专业和建设性的语气
  - 对于每个问题都要提供具体的改进建议
  - 优先关注功能性问题，然后是性能和风格

# 元数据
metadata:
  author: Hermes Team
  version: 1.0.0
  category: development
  tags:
    - code-review
    - optimization
    - best-practices
```

**表单模式界面**：
```
┌─────────────────────────────────────────────────────────────────┐
│  基本信息                                                        │
│  ─────────────────────────────────────────────────────────────  │
│  技能名称: [代码审查助手________________________]               │
│  技能ID:   [code_review________________________] (自动生成)     │
│  状态:     [启用 ▼]                    [禁用]  [启用]           │
│  描述:     [智能审查代码质量...________________________________] │
│              (多行文本框)                                         │
├─────────────────────────────────────────────────────────────────┤
│  触发关键词                                                      │
│  ─────────────────────────────────────────────────────────────  │
│  [代码审查] [x]  [审查代码] [x]  [代码优化] [x]                 │
│  [+ 添加关键词]                                                  │
├─────────────────────────────────────────────────────────────────┤
│  系统提示词 (Prompt)                                             │
│  ─────────────────────────────────────────────────────────────  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 你是一位资深代码审查专家...                               │  │
│  │                                                           │  │
│  │ (大文本框，支持Markdown语法高亮)                          │  │
│  └─────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  执行规则                                                        │
│  ─────────────────────────────────────────────────────────────  │
│  1. [始终保持专业和建设性的语气____________________] [删除]     │
│  2. [对于每个问题都要提供具体的改进建议____________] [删除]     │
│  [+ 添加规则]                                                    │
├─────────────────────────────────────────────────────────────────┤
│  元数据 (可选)                                                   │
│  ─────────────────────────────────────────────────────────────  │
│  作者: [Hermes Team________]    版本: [1.0.0_______]          │
│  分类: [development ▼]                                          │
│  标签: [code-review] [optimization] [+]                         │
├─────────────────────────────────────────────────────────────────┤
│                                          [预览] [保存] [取消]   │
└─────────────────────────────────────────────────────────────────┘
```

**代码模式界面**：
```
┌─────────────────────────────────────────────────────────────────┐
│  代码编辑模式                                  [切换到表单模式]  │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 1  name: 代码审查助手                                     │  │
│  │ 2  description: 智能审查代码质量...                       │  │
│  │ 3  status: enabled                                        │  │
│  │ 4                                                          │  │
│  │ 5  triggers:                                               │  │
│  │ 6    - 代码审查                                           │  │
│  │ 7    - 审查代码                                           │  │
│  │ 8                                                          │  │
│  │ 9  prompt: |                                              │  │
│  │ 10   你是一位资深代码审查专家...                          │  │
│  │                                                           │  │
│  │ (Monaco Editor，YAML语法高亮，行号显示)                   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  状态: [✅ YAML语法正确]                                        │
│                                                                 │
│  [语法校验] [预览效果] [保存] [取消]                            │
└─────────────────────────────────────────────────────────────────┘
```

**模式切换逻辑**：
1. 表单模式 → 代码模式：将表单数据序列化为YAML字符串
2. 代码模式 → 表单模式：解析YAML并填充表单字段
3. 切换时如果有未保存的更改，提示用户确认

---

#### F4-007: 语法校验

**功能描述**：
在编辑技能配置时，实时校验YAML语法和配置结构的正确性。

**校验内容**：
1. **YAML语法校验**
   - 检查基本语法错误
   - 检查缩进问题
   - 检查特殊字符转义

2. **配置结构校验**
   - 必填字段检查：`name`, `description`, `status`
   - 字段类型检查：`triggers`应为数组，`status`应为enabled/disabled
   - 引用检查：确保没有引用不存在的资源

3. **实时校验时机**
   - 代码模式：用户停止输入后500ms自动校验
   - 表单模式：字段失焦时校验
   - 保存前：强制完整校验

**校验反馈**：
```
┌─────────────────────────────────────────┐
│  ❌ 校验失败 (2个错误)                   │
│  ─────────────────────────────────────── │
│  🔴 第15行: YAML语法错误 - 缩进不正确     │
│  🔴 字段缺失: 必填字段 'name' 未找到      │
│  🟡 警告: 'triggers' 字段为空数组         │
└─────────────────────────────────────────┘
```

**后端校验逻辑**：
```python
def validate_skill_config(content: str, is_yaml: bool = True) -> Dict:
    """
    校验技能配置
    返回: {valid: bool, errors: [], warnings: []}
    """
    result = {
        "valid": True,
        "errors": [],
        "warnings": []
    }
    
    # 1. 解析YAML
    if is_yaml:
        try:
            config = yaml.safe_load(content)
        except yaml.YAMLError as e:
            result["valid"] = False
            result["errors"].append({
                "line": e.problem_mark.line if hasattr(e, 'problem_mark') else None,
                "message": f"YAML语法错误: {str(e)}"
            })
            return result
    else:
        config = content
    
    # 2. 检查必填字段
    required_fields = ['name', 'description', 'status']
    for field in required_fields:
        if field not in config:
            result["valid"] = False
            result["errors"].append({
                "field": field,
                "message": f"必填字段 '{field}' 未找到"
            })
    
    # 3. 检查字段类型
    if 'status' in config:
        if config['status'] not in ['enabled', 'disabled']:
            result["valid"] = False
            result["errors"].append({
                "field": "status",
                "message": "status 必须是 'enabled' 或 'disabled'"
            })
    
    if 'triggers' in config:
        if not isinstance(config['triggers'], list):
            result["valid"] = False
            result["errors"].append({
                "field": "triggers",
                "message": "triggers 必须是数组类型"
            })
        elif len(config['triggers']) == 0:
            result["warnings"].append({
                "field": "triggers",
                "message": "triggers 数组为空，技能可能无法被触发"
            })
    
    return result
```

---

#### F4-008: 启用/禁用

**功能描述**：
快速切换技能的启用状态，控制技能是否参与对话。

**实现方式**：
- 技能状态存储在配置文件的 `status` 字段
- enabled: 技能可用，会被匹配和调用
- disabled: 技能禁用，不会被触发

**操作流程**：
1. 用户点击"启用/禁用"按钮或状态标签
2. 读取技能配置文件
3. 修改 `status` 字段值
4. 写入文件
5. 刷新列表显示新状态

**快捷操作**：
- 列表页支持点击状态标签快速切换
- 编辑页支持表单选择或代码修改

---

#### F4-010: 新建技能

**功能描述**：
提供技能模板，快速创建新技能。

**模板选项**：
| 模板名称 | 描述 | 适用场景 |
|----------|------|----------|
| 空白模板 | 最基础的配置结构 | 自定义技能 |
| 代码助手 | 预设编程相关提示词 | 代码审查、重构等 |
| 文档撰写 | 预设文档写作相关配置 | 写文档、报告等 |
| 翻译助手 | 预设多语言翻译配置 | 翻译任务 |

**新建流程**：
1. 用户点击"新建技能"按钮
2. 选择模板或空白
3. 填写基本信息(名称、描述)
4. 系统自动生成技能ID(基于名称的kebab-case)
5. 进入编辑页面，预填充模板内容
6. 用户编辑后保存

---

## 三、API接口设计

### 3.1 接口列表

| 接口 | 方法 | 描述 |
|------|------|------|
| /api/v1/skills | GET | 获取技能列表 |
| /api/v1/skills | POST | 创建新技能 |
| /api/v1/skills/:id | GET | 获取单个技能详情 |
| /api/v1/skills/:id | PUT | 更新技能配置 |
| /api/v1/skills/:id | DELETE | 删除技能 |
| /api/v1/skills/:id/status | PATCH | 切换技能状态 |
| /api/v1/skills/validate | POST | 校验技能配置 |
| /api/v1/skills/templates | GET | 获取技能模板列表 |

### 3.2 接口详情

#### GET /api/v1/skills

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| status | string | 否 | 状态筛选：enabled/disabled |
| keyword | string | 否 | 搜索关键词 |
| page | int | 否 | 页码，默认1 |
| page_size | int | 否 | 每页数量，默认20 |

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 15,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": "code_review",
        "name": "代码审查助手",
        "description": "智能审查代码质量，提供优化建议",
        "status": "enabled",
        "created_at": "2026-04-01T10:00:00Z",
        "updated_at": "2026-04-24T15:30:00Z",
        "triggers_count": 4,
        "category": "development"
      }
    ]
  }
}
```

---

#### GET /api/v1/skills/:id

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "id": "code_review",
    "name": "代码审查助手",
    "description": "智能审查代码质量，提供优化建议",
    "status": "enabled",
    "triggers": ["代码审查", "审查代码", "代码优化", "code review"],
    "prompt": "你是一位资深代码审查专家...",
    "rules": ["始终保持专业和建设性的语气", ...],
    "metadata": {
      "author": "Hermes Team",
      "version": "1.0.0",
      "category": "development",
      "tags": ["code-review", "optimization"]
    },
    "raw_content": "name: 代码审查助手\ndescription: ...",
    "created_at": "2026-04-01T10:00:00Z",
    "updated_at": "2026-04-24T15:30:00Z"
  }
}
```

---

#### PUT /api/v1/skills/:id

**请求体**：
```json
{
  "content": "name: 代码审查助手\ndescription: ...",
  "format": "yaml"
}
```

**成功响应**：
```json
{
  "code": 200,
  "msg": "技能已保存",
  "data": {
    "id": "code_review",
    "updated_at": "2026-04-25T17:00:00Z",
    "backup_path": "/Users/zhouguangsheng/.hermes/backups/skills/code_review_20260425_170000.yaml"
  }
}
```

---

#### POST /api/v1/skills/validate

**请求体**：
```json
{
  "content": "name: 代码审查助手\ndescription: ...",
  "format": "yaml"
}
```

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "valid": true,
    "errors": [],
    "warnings": [
      {
        "field": "triggers",
        "message": "triggers 数组为空，技能可能无法被触发"
      }
    ]
  }
}
```

---

## 四、前端页面设计

### 4.1 路由配置

```typescript
const routes = [
  {
    path: '/skills',
    name: 'Skills',
    component: () => import('@/views/Skills/List.vue'),
    meta: { title: '技能管理' }
  },
  {
    path: '/skills/new',
    name: 'SkillNew',
    component: () => import('@/views/Skills/Edit.vue'),
    meta: { title: '新建技能' }
  },
  {
    path: '/skills/:id',
    name: 'SkillEdit',
    component: () => import('@/views/Skills/Edit.vue'),
    meta: { title: '编辑技能' }
  }
]
```

### 4.2 列表页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  技能管理                                              [新建技能] │
├─────────────────────────────────────────────────────────────────┤
│  搜索: [__________]    状态: [全部 ▼]    视图: [卡片 ▼]       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐│
│  │ 🔧 代码审查助手  │  │ 📝 文档撰写助手  │  │ 🌐 翻译助手     ││
│  │ [启用]          │  │ [启用]          │  │ [禁用]          ││
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤│
│  │ 智能审查代码质量  │  │ 帮助撰写各类文档  │  │ 多语言翻译      ││
│  │                 │  │                 │  │                 ││
│  │ 创建: 04-01     │  │ 创建: 04-05     │  │ 创建: 04-10     ││
│  │ 更新: 04-24     │  │ 更新: 04-20     │  │ 更新: 04-15     ││
│  │ [编辑] [禁用]   │  │ [编辑] [禁用]   │  │ [编辑] [启用]   ││
│  └─────────────────┘  └─────────────────┘  └─────────────────┘│
│                                                                 │
│  ...更多技能卡片...                                             │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  [上一页]  1 2  [下一页]                                        │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 编辑页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  ← 返回列表                                    编辑技能           │
├─────────────────────────────────────────────────────────────────┤
│  技能ID: code_review                              [保存] [取消] │
├─────────────────────────────────────────────────────────────────┤
│  [表单模式]  [代码模式]                                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │                                                           │  │
│  │   表单模式内容 (参考F4-005的表单界面)                    │  │
│  │   或                                                      │  │
│  │   代码模式内容 (参考F4-006的代码界面)                    │  │
│  │                                                           │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  状态: [✅ YAML语法正确]                                        │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  [语法校验] [预览效果] [保存] [取消]                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 五、数据处理逻辑

### 5.1 技能文件读写

```python
def get_skill_by_id(skill_id: str) -> Optional[Dict]:
    """
    按ID读取技能配置
    """
    skills_dir = os.path.join(get_hermes_root(), "skills")
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    
    if not os.path.exists(filepath):
        # 尝试查找 .yml 扩展名
        filepath = os.path.join(skills_dir, f"{skill_id}.yml")
        if not os.path.exists(filepath):
            return None
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_content = f.read()
            config = yaml.safe_load(raw_content)
        
        stat = os.stat(filepath)
        
        return {
            "id": skill_id,
            "name": config.get("name", skill_id),
            "description": config.get("description", ""),
            "status": config.get("status", "enabled"),
            "triggers": config.get("triggers", []),
            "prompt": config.get("prompt", ""),
            "rules": config.get("rules", []),
            "metadata": config.get("metadata", {}),
            "raw_content": raw_content,
            "created_at": datetime.fromtimestamp(stat.st_birthtime).isoformat(),
            "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
    except Exception as e:
        logger.error(f"读取技能配置失败: {e}")
        return None

def save_skill(skill_id: str, content: str, format: str = "yaml") -> Tuple[bool, str]:
    """
    保存技能配置，先备份再保存
    """
    skills_dir = os.path.join(get_hermes_root(), "skills")
    os.makedirs(skills_dir, exist_ok=True)
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    
    # 如果文件已存在，先备份
    backup_path = None
    if os.path.exists(filepath):
        backup_dir = os.path.join(get_hermes_root(), "backups", "skills")
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f"{skill_id}_{timestamp}.yaml")
        shutil.copy2(filepath, backup_path)
    
    try:
        # 写入新内容
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"技能已保存: {skill_id}")
        return True, backup_path or ""
    except Exception as e:
        logger.error(f"保存技能失败: {e}")
        # 恢复备份
        if backup_path and os.path.exists(backup_path):
            shutil.copy2(backup_path, filepath)
        return False, str(e)
```

### 5.2 技能状态切换

```python
def toggle_skill_status(skill_id: str) -> Optional[str]:
    """
    切换技能启用/禁用状态
    返回新状态或None(失败)
    """
    skill = get_skill_by_id(skill_id)
    if not skill:
        return None
    
    # 读取原始YAML并修改
    skills_dir = os.path.join(get_hermes_root(), "skills")
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 查找并替换 status 行
    new_status = "disabled" if skill["status"] == "enabled" else "enabled"
    for i, line in enumerate(lines):
        if line.strip().startswith("status:"):
            lines[i] = f"status: {new_status}\n"
            break
    else:
        # 没有找到status字段，添加到文件开头
        lines.insert(0, f"status: {new_status}\n")
    
    # 写入文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    return new_status
```

---

## 六、模块验收标准

### 6.1 功能验收
- [ ] 技能列表正确展示所有技能
- [ ] 状态筛选和关键词搜索正常工作
- [ ] 表单模式编辑可正常保存
- [ ] 代码模式编辑支持YAML语法高亮
- [ ] 实时语法校验能正确识别错误
- [ ] 启用/禁用切换能正确更新配置文件
- [ ] 技能删除带确认提示和备份
- [ ] 新建技能可基于模板创建

### 6.2 UI验收
- [ ] 卡片/表格视图切换正常
- [ ] 状态标签颜色区分明显
- [ ] 表单布局清晰，字段分组合理
- [ ] 代码编辑器语法高亮正确
- [ ] 暗色主题适配正常

### 6.3 性能验收
- [ ] 技能列表加载时间 < 500ms(20个技能以内)
- [ ] 语法校验响应时间 < 200ms
- [ ] 保存操作不会阻塞UI(异步保存)
