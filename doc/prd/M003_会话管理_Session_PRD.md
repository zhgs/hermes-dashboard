# M003 - 会话管理(Session)模块 PRD

## 一、模块概述

### 1.1 基本信息
- **模块ID**: M003
- **模块名称**: 会话管理(Session)
- **优先级**: 高
- **依赖模块**: M001(系统架构与基础设施)

### 1.2 模块目标
提供完整的会话数据管理功能，包括会话列表展示、搜索筛选、会话详情查看、对话内容导出、单会话删除等操作，让用户可以直观地管理和查看与Hermes的所有历史对话。

---

## 二、功能需求

### 2.1 功能列表

| 功能ID | 功能名称 | 功能描述 | 优先级 |
|--------|----------|----------|--------|
| F3-001 | 会话列表展示 | 展示所有会话的基本信息列表 | 高 |
| F3-002 | 搜索功能 | 按关键词搜索会话内容 | 高 |
| F3-003 | 筛选功能 | 按模型、时间范围筛选会话 | 高 |
| F3-004 | 分页功能 | 列表分页展示，提升性能 | 中 |
| F3-005 | 会话详情查看 | 按轮次展示完整对话内容 | 高 |
| F3-006 | 对话内容复制 | 单条消息或完整对话复制 | 中 |
| F3-007 | 会话导出 | 导出为TXT或Markdown格式 | 中 |
| F3-008 | 单会话删除 | 删除单个会话文件 | 高 |
| F3-009 | 批量删除 | 多选会话批量删除 | 中 |

### 2.2 功能详细描述

#### F3-001: 会话列表展示

**功能描述**：
以表格形式展示所有会话的基本信息，支持按更新时间排序。

**列表字段**：
| 字段名 | 类型 | 描述 |
|--------|------|------|
| 会话标题 | string | 会话标题(从首条消息提取或用户设置) |
| 创建时间 | datetime | 会话创建时间 |
| 更新时间 | datetime | 最后更新时间 |
| 使用模型 | string | 该会话使用的模型名称 |
| 关联技能 | array | 关联的技能名称列表(可折叠) |
| 对话轮次 | int | 对话轮次数(user-assistant为一轮) |
| 操作 | - | 查看、删除按钮 |

**列表排序规则**：
- 默认按更新时间倒序(最新的在前)
- 支持点击表头切换排序方向(创建时间、更新时间、轮次)

**前端组件**：
```vue
<el-table :data="sessionList" v-loading="loading">
  <el-table-column prop="title" label="会话标题" min-width="250">
    <template #default="{ row }">
      <div class="session-title" @click="viewSession(row.id)">
        {{ row.title || '无标题会话' }}
      </div>
    </template>
  </el-table-column>
  <el-table-column prop="model" label="使用模型" width="120" />
  <el-table-column prop="skills" label="关联技能" width="150">
    <template #default="{ row }">
      <el-tag v-for="skill in row.skills.slice(0, 2)" :key="skill" size="small" class="mr-1">
        {{ skill }}
      </el-tag>
      <el-tag v-if="row.skills.length > 2" size="small" type="info">
        +{{ row.skills.length - 2 }}
      </el-tag>
    </template>
  </el-table-column>
  <el-table-column prop="turn_count" label="对话轮次" width="100" align="center" />
  <el-table-column prop="updated_at" label="更新时间" width="170">
    <template #default="{ row }">
      {{ formatDate(row.updated_at) }}
    </template>
  </el-table-column>
  <el-table-column label="操作" width="120" fixed="right">
    <template #default="{ row }">
      <el-button type="primary" link @click="viewSession(row.id)">
        查看
      </el-button>
      <el-button type="danger" link @click="deleteSession(row)">
        删除
      </el-button>
    </template>
  </el-table-column>
</el-table>
```

---

#### F3-002: 搜索功能

**功能描述**：
支持按关键词搜索会话标题和对话内容。

**搜索范围**：
1. 会话标题
2. 所有消息内容(user和assistant)

**搜索规则**：
- 支持模糊匹配
- 不区分大小写
- 支持中文搜索

**前端UI**：
```
┌─────────────────────────────────────────────────────────┐
│  🔍 搜索会话...                              [搜索按钮]  │
└─────────────────────────────────────────────────────────┘
```

**后端搜索逻辑**：
```python
def search_sessions(keyword: str) -> List[Dict]:
    """
    按关键词搜索会话
    """
    sessions_dir = os.path.join(get_hermes_root(), "sessions")
    if not os.path.exists(sessions_dir):
        return []
    
    keyword_lower = keyword.lower()
    results = []
    
    for filename in os.listdir(sessions_dir):
        if not filename.endswith(".json"):
            continue
            
        filepath = os.path.join(sessions_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 检查标题
            title = data.get("title", "")
            if keyword_lower in title.lower():
                results.append(data)
                continue
            
            # 检查消息内容
            messages = data.get("messages", [])
            for msg in messages:
                content = msg.get("content", "")
                if keyword_lower in content.lower():
                    results.append(data)
                    break
                    
        except Exception:
            continue
    
    return results
```

---

#### F3-003: 筛选功能

**功能描述**：
支持按模型、时间范围等条件筛选会话列表。

**筛选条件**：

1. **按模型筛选**
   - 下拉选择框
   - 选项：全部、gpt-3.5-turbo、gpt-4、claude-3-opus等
   - 动态获取所有会话中出现过的模型列表

2. **按时间范围筛选**
   - 快捷选项：今天、昨天、最近7天、最近30天、全部
   - 自定义日期范围选择

3. **按关联技能筛选**
   - 多选下拉框
   - 选择一个或多个技能，筛选关联了这些技能的会话

**前端筛选区域布局**：
```
┌─────────────────────────────────────────────────────────────────────┐
│  模型: [全部 ▼]    时间: [最近7天 ▼]    技能: [选择技能...]    [重置] │
└─────────────────────────────────────────────────────────────────────┘
```

---

#### F3-005: 会话详情查看

**功能描述**：
展示单个会话的完整对话内容，按轮次组织，清晰区分用户和助手消息。

**页面结构**：

```
┌─────────────────────────────────────────────────────────────┐
│  ← 返回列表                              会话标题              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  会话信息卡片:                                               │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  创建时间: 2026-04-25 14:30    使用模型: gpt-4      │  │
│  │  更新时间: 2026-04-25 16:45    关联技能: [代码审查]  │  │
│  │  对话轮次: 8 轮                                        │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  对话内容区域(仿ChatGPT风格):                                │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  👤 用户                                              │  │
│  │  ──────────────────────────────────────────────     │  │
│  │  帮我审查一下这段Python代码的性能问题...             │  │
│  │                                                      │  │
│  │  [复制]                                               │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  🤖 助手 (gpt-4)                                      │  │
│  │  ──────────────────────────────────────────────     │  │
│  │  我来帮你分析这段代码...                              │  │
│  │                                                      │  │
│  │  [复制]                                               │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ...更多对话轮次...                                         │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  [导出Markdown]  [导出TXT]  [复制全部]  [删除会话]          │
└─────────────────────────────────────────────────────────────┘
```

**消息展示规则**：
- 用户消息：右对齐或左对齐，浅色背景
- 助手消息：左对齐，深色背景
- 显示消息发送时间
- 显示助手使用的模型
- 长代码块支持滚动
- Markdown内容支持渲染(加粗、列表、代码块等)

---

#### F3-007: 会话导出

**功能描述**：
支持将会话内容导出为TXT或Markdown格式，方便保存和分享。

**导出格式**：

1. **Markdown格式**
```markdown
# 会话标题：如何优化Python代码性能

**创建时间**: 2026-04-25 14:30:00
**使用模型**: gpt-4
**对话轮次**: 8

---

## 第1轮

**用户**:
帮我审查一下这段Python代码的性能问题...

**助手 (gpt-4)**:
我来帮你分析这段代码...

---

## 第2轮
...
```

2. **TXT格式**
```
========================================
会话标题：如何优化Python代码性能
创建时间：2026-04-25 14:30:00
使用模型：gpt-4
对话轮次：8
========================================

【第1轮】

用户:
帮我审查一下这段Python代码的性能问题...

----------------------------------------

助手 (gpt-4):
我来帮你分析这段代码...

========================================

【第2轮】
...
```

**后端导出逻辑**：
```python
def export_session(session_id: str, format: str = "markdown") -> str:
    """
    导出会话内容
    """
    session = get_session_by_id(session_id)
    if not session:
        return None
    
    if format == "markdown":
        return _export_markdown(session)
    elif format == "txt":
        return _export_txt(session)
    else:
        return None

def _export_markdown(session: Dict) -> str:
    lines = []
    
    # 标题
    title = session.get("title", "无标题会话")
    lines.append(f"# 会话标题：{title}")
    lines.append("")
    
    # 元信息
    lines.append(f"**创建时间**: {session.get('created_at', '未知')}")
    lines.append(f"**使用模型**: {session.get('model', '未知')}")
    lines.append(f"**对话轮次**: {len(session.get('messages', [])) // 2}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # 消息内容
    messages = session.get("messages", [])
    turn = 1
    for i in range(0, len(messages), 2):
        user_msg = messages[i] if i < len(messages) else None
        assistant_msg = messages[i + 1] if i + 1 < len(messages) else None
        
        if user_msg:
            lines.append(f"## 第{turn}轮")
            lines.append("")
            lines.append("**用户**:")
            lines.append("")
            lines.append(user_msg.get("content", ""))
            lines.append("")
        
        if assistant_msg:
            model = assistant_msg.get("model", "未知模型")
            lines.append(f"**助手 ({model})**:")
            lines.append("")
            lines.append(assistant_msg.get("content", ""))
            lines.append("")
        
        turn += 1
    
    return "\n".join(lines)
```

---

#### F3-008: 单会话删除

**功能描述**：
删除单个会话文件，删除前需要确认。

**删除流程**：
1. 用户点击删除按钮
2. 弹出确认对话框：
   ```
   确定要删除这个会话吗？
   会话标题：[会话标题]
   此操作不可恢复。
   
   [取消]  [确认删除]
   ```
3. 用户确认后执行删除
4. 刷新列表并显示成功提示

**安全措施**：
- 删除前自动备份到 `.hermes/backups/sessions/` 目录
- 备份文件保留7天
- 删除操作记录到日志

---

## 三、API接口设计

### 3.1 接口列表

| 接口 | 方法 | 描述 |
|------|------|------|
| /api/v1/sessions | GET | 获取会话列表(支持分页、筛选、搜索) |
| /api/v1/sessions/:id | GET | 获取单个会话详情 |
| /api/v1/sessions/:id | DELETE | 删除单个会话 |
| /api/v1/sessions/batch-delete | POST | 批量删除会话 |
| /api/v1/sessions/:id/export | GET | 导出会话 |
| /api/v1/sessions/models | GET | 获取所有使用过的模型列表 |

### 3.2 接口详情

#### GET /api/v1/sessions

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| page | int | 否 | 页码，默认1 |
| page_size | int | 否 | 每页数量，默认20 |
| keyword | string | 否 | 搜索关键词 |
| model | string | 否 | 模型筛选 |
| start_time | string | 否 | 开始时间(ISO格式) |
| end_time | string | 否 | 结束时间(ISO格式) |
| skill_id | string | 否 | 关联技能筛选 |
| sort_by | string | 否 | 排序字段：updated_at/created_at/turn_count |
| sort_order | string | 否 | 排序方向：asc/desc，默认desc |

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 128,
    "page": 1,
    "page_size": 20,
    "total_pages": 7,
    "items": [
      {
        "id": "session_001",
        "title": "如何优化Python代码性能",
        "created_at": "2026-04-25T14:30:00Z",
        "updated_at": "2026-04-25T16:45:00Z",
        "model": "gpt-4",
        "skills": ["code_review", "performance_optimization"],
        "skill_names": ["代码审查", "性能优化"],
        "turn_count": 8
      }
    ]
  }
}
```

---

#### GET /api/v1/sessions/:id

**请求参数**：无

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "id": "session_001",
    "title": "如何优化Python代码性能",
    "created_at": "2026-04-25T14:30:00Z",
    "updated_at": "2026-04-25T16:45:00Z",
    "model": "gpt-4",
    "skills": ["code_review"],
    "skill_names": ["代码审查"],
    "turn_count": 8,
    "messages": [
      {
        "role": "user",
        "content": "帮我审查一下这段Python代码的性能问题...",
        "timestamp": "2026-04-25T14:30:00Z"
      },
      {
        "role": "assistant",
        "content": "我来帮你分析这段代码...",
        "timestamp": "2026-04-25T14:32:00Z",
        "model": "gpt-4"
      }
    ]
  }
}
```

---

#### DELETE /api/v1/sessions/:id

**成功响应**：
```json
{
  "code": 200,
  "msg": "会话已删除",
  "data": {
    "backup_path": "/Users/zhouguangsheng/.hermes/backups/sessions/session_001_20260425_170000.json"
  }
}
```

---

#### GET /api/v1/sessions/:id/export

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| format | string | 否 | 导出格式：markdown/txt，默认markdown |

**成功响应**：
- Content-Type: text/markdown 或 text/plain
- Content-Disposition: attachment; filename="session_xxx.md"

---

## 四、前端页面设计

### 4.1 路由配置

```typescript
const routes = [
  {
    path: '/sessions',
    name: 'Sessions',
    component: () => import('@/views/Sessions/List.vue'),
    meta: { title: '会话管理' }
  },
  {
    path: '/sessions/:id',
    name: 'SessionDetail',
    component: () => import('@/views/Sessions/Detail.vue'),
    meta: { title: '会话详情' }
  }
]
```

### 4.2 列表页布局

```
┌─────────────────────────────────────────────────────────────────┐
│                        顶部导航栏                                  │
├─────────────────────────────────────────────────────────────────┤
│  会话管理                                              [新建会话] │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  搜索: [__________]  模型: [全部▼]  时间: [最近7天▼]    │  │
│  │                                               [批量删除]  │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  □ │ 会话标题         │ 模型  │ 技能  │ 轮次 │ 更新时间 │操作│
│  ├───┼──────────────────┼───────┼───────┼──────┼──────────┼───┤
│  │ □ │ 如何优化Python... │ gpt-4 │ [2个] │  8   │ 16:45    │查删│
│  │ □ │ 代码审查助手使用   │ claude│ [1个] │  5   │ 14:30    │查删│
│  │ ...                                                   ...    │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  [上一页]  1 2 3 4 ... 7  [下一页]        共128条，第1页/共7页 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 详情页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  ← 返回列表                                    会话详情           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  📋 会话信息                                              │  │
│  │  ─────────────────────────────────────────────────────   │  │
│  │  会话标题：如何优化Python代码性能                          │  │
│  │  创建时间：2026-04-25 14:30:00    使用模型：gpt-4       │  │
│  │  更新时间：2026-04-25 16:45:00    关联技能：代码审查     │  │
│  │  对话轮次：8 轮                                           │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │  👤 用户                                          │    │  │
│  │  │  ──────────────────────────────────────────────   │    │  │
│  │  │  帮我审查一下这段Python代码的性能问题...           │    │  │
│  │  │                                          [复制]   │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │  🤖 助手 (gpt-4)                                  │    │  │
│  │  │  ──────────────────────────────────────────────   │    │  │
│  │  │  我来帮你分析这段代码...                            │    │  │
│  │  │                                          [复制]   │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  [导出Markdown]  [导出TXT]  [复制全部]  [删除会话]              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 五、数据处理逻辑

### 5.1 会话文件读取

```python
def get_session_by_id(session_id: str) -> Optional[Dict]:
    """
    按ID读取会话文件
    """
    sessions_dir = os.path.join(get_hermes_root(), "sessions")
    filepath = os.path.join(sessions_dir, f"{session_id}.json")
    
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        logger.error(f"读取会话文件失败: {e}")
        return None
```

### 5.2 会话删除与备份

```python
def delete_session(session_id: str) -> Tuple[bool, str]:
    """
    删除会话，先备份再删除
    """
    sessions_dir = os.path.join(get_hermes_root(), "sessions")
    filepath = os.path.join(sessions_dir, f"{session_id}.json")
    
    if not os.path.exists(filepath):
        return False, "会话不存在"
    
    # 创建备份目录
    backup_dir = os.path.join(get_hermes_root(), "backups", "sessions")
    os.makedirs(backup_dir, exist_ok=True)
    
    # 备份文件
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"{session_id}_{timestamp}.json"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        shutil.copy2(filepath, backup_path)
        os.remove(filepath)
        logger.info(f"会话已删除，备份路径: {backup_path}")
        return True, backup_path
    except Exception as e:
        logger.error(f"删除会话失败: {e}")
        return False, str(e)
```

---

## 六、模块验收标准

### 6.1 功能验收
- [ ] 会话列表正确展示所有会话
- [ ] 搜索功能可按关键词搜索会话标题和内容
- [ ] 筛选功能支持按模型、时间范围筛选
- [ ] 分页功能正常工作
- [ ] 会话详情正确展示完整对话
- [ ] 消息复制功能正常
- [ ] 会话导出Markdown/TXT格式正确
- [ ] 单会话删除带确认提示和备份

### 6.2 UI验收
- [ ] 列表页布局清晰，信息展示完整
- [ ] 详情页对话展示仿ChatGPT风格
- [ ] 用户/助手消息区分明显
- [ ] 时间格式化符合用户习惯
- [ ] 暗色主题适配正常

### 6.3 性能验收
- [ ] 会话列表加载时间 < 1秒(100条以内)
- [ ] 详情页消息渲染流畅
- [ ] 搜索响应时间 < 2秒(100条会话)
