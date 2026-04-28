# M005 - 配置管理(Config)模块 PRD

## 一、模块概述

### 1.1 基本信息

- **模块ID**: M005
- **模块名称**: 配置管理(Config)
- **优先级**: 高
- **依赖模块**: M001(系统架构与基础设施)

### 1.2 模块目标

提供完整的Hermes配置文件管理功能，自动识别.hermes目录下所有YAML/JSON配置文件，支持在线查看、编辑、保存、备份、还原等操作。配置文件是Hermes运行的核心，本模块让用户可以安全地管理所有配置。

***

## 二、功能需求

### 2.1 功能列表

| 功能ID   | 功能名称     | 功能描述                       | 优先级 |
| ------ | -------- | -------------------------- | --- |
| F5-001 | 配置文件自动识别 | 自动扫描.hermes目录下的YAML/JSON文件 | 高   |
| F5-002 | 配置文件列表展示 | 展示所有配置文件的基本信息              | 高   |
| F5-003 | 在线代码编辑器  | 集成Monaco Editor，支持语法高亮     | 高   |
| F5-004 | 语法校验     | 实时校验YAML/JSON语法            | 高   |
| F5-005 | 代码格式化    | 一键格式化配置文件                  | 中   |
| F5-006 | 编辑前自动备份  | 保存前自动创建备份                  | 高   |
| F5-007 | 备份历史查看   | 查看文件的所有备份版本                | 中   |
| F5-008 | 版本还原     | 从备份还原配置文件                  | 中   |
| F5-009 | 主配置特殊标记  | config.yaml特殊展示和快速访问       | 高   |

### 2.2 功能详细描述

#### F5-001 & F5-002: 配置文件识别与列表

**功能描述**：
自动扫描.hermes目录(包括子目录)下的所有配置文件，并以列表形式展示。

**识别规则**：

- 文件名以 `.yaml` 或 `.yml` 结尾 → YAML配置文件
- 文件名以 `.json` 结尾 → JSON配置文件
- 排除隐藏文件(以 `.` 开头的文件)
- 排除 sessions/、skills/、logs/、backups/ 子目录

**列表字段**：

| 字段名   | 类型       | 描述             |
| ----- | -------- | -------------- |
| 文件名   | string   | 配置文件名(含扩展名)    |
| 路径    | string   | 相对于.hermes的路径  |
| 类型    | enum     | yaml/json      |
| 文件大小  | int      | 文件大小(字节)       |
| 修改时间  | datetime | 最后修改时间         |
| 是否主配置 | boolean  | 是否为config.yaml |
| 操作    | -        | 编辑、查看备份        |

**主配置特殊处理**：

- config.yaml 在列表顶部展示
- 带有特殊标签标记 "主配置"
- 背景色略有不同，突出显示

**前端列表示例**：

```
┌─────────────────────────────────────────────────────────────────┐
│  配置文件管理                                                      │
├─────────────────────────────────────────────────────────────────┤
│  搜索: [__________]    类型: [全部 ▼]                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ ⭐ 主配置  config.yaml              yaml   2.5 KB   刚刚    │  │
│  │     路径: /                                    [编辑] [备份] │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │    models.yaml                      yaml   1.2 KB   昨天    │  │
│  │     路径: /                                    [编辑] [备份] │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │    extensions.json                   json  856 B    3天前   │  │
│  │     路径: /extensions/                        [编辑] [备份] │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

***

#### F5-003: 在线代码编辑器

**功能描述**：
集成Monaco Editor作为在线代码编辑器，支持多语言语法高亮。

**编辑器特性**：

1. **语法高亮**
   - YAML: 完整的YAML语法高亮
   - JSON: 完整的JSON语法高亮 + 格式化
2. **编辑功能**
   - 行号显示
   - 代码折叠
   - 括号匹配
   - 自动缩进
   - 多光标编辑
3. **主题适配**
   - 亮色主题: vs-light
   - 暗色主题: vs-dark
4. **快捷键支持**
   - Ctrl/Cmd + S: 保存
   - Ctrl/Cmd + F: 搜索
   - Ctrl/Cmd + Z: 撤销
   - Ctrl/Cmd + Shift + Z: 重做
   - Ctrl/Cmd + Shift + F: 格式化

**编辑器配置**：

```typescript
// Monaco Editor 配置
const editorOptions = {
  language: 'yaml', // 或 'json'
  theme: 'vs-light', // 或 'vs-dark'
  minimap: { enabled: true },
  lineNumbers: 'on',
  roundedSelection: false,
  scrollBeyondLastLine: false,
  readOnly: false,
  cursorStyle: 'line',
  automaticLayout: true,
  tabSize: 2,
  insertSpaces: true,
  wordWrap: 'on',
  fontSize: 14,
  fontFamily: 'Menlo, Monaco, Courier New, monospace',
}
```

***

#### F5-004 & F5-005: 语法校验与格式化

**功能描述**：
实时校验配置文件的语法正确性，并提供一键格式化功能。

**语法校验内容**：

1. **YAML校验**
   - 基本语法错误检测
   - 缩进一致性检查
   - 特殊字符转义检查
   - 重复键检测
2. **JSON校验**
   - JSON语法格式检查
   - 逗号使用检查
   - 引号匹配检查
   - 结构完整性检查

**实时校验机制**：

- 用户停止输入后 800ms 自动触发校验
- 错误以红色波浪线标记
- 鼠标悬停显示详细错误信息
- 底部状态栏显示校验状态

**格式化功能**：

| 格式   | 格式化能力           |
| ---- | --------------- |
| YAML | 调整缩进、对齐、排序键(可选) |
| JSON | 美化缩进、对齐、排序键(可选) |

**格式化快捷键**：

- 按钮点击: \[格式化]
- 快捷键: Ctrl/Cmd + Shift + F

***

#### F5-006 \~ F5-008: 备份与还原机制

**功能描述**：
为配置文件提供完善的备份和还原机制，确保编辑操作的安全性。

**备份策略**：

1. **自动备份时机**
   - 每次保存前自动备份
   - 编辑页面打开时(可选)
   - 用户手动触发备份
2. **备份存储结构**

```
.hermes/
├── backups/
│   └── configs/
│       ├── config.yaml/
│       │   ├── config.yaml_20260425_143000.yaml
│       │   ├── config.yaml_20260424_100000.yaml
│       │   └── ...
│       ├── models.yaml/
│       │   └── ...
│       └── ...
```

1. **备份保留规则**
   - 最多保留最近 20 个备份
   - 超过数量时自动删除最早的备份
   - 用户可手动清理备份

**备份历史查看**：

```
┌─────────────────────────────────────────────────────────────┐
│  config.yaml - 备份历史                            [关闭]    │
├─────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 备份时间              文件大小    操作                      │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │ 2026-04-25 14:30:00   2.5 KB     [查看] [还原] [删除]   │  │
│  │ 2026-04-24 10:00:00   2.4 KB     [查看] [还原] [删除]   │  │
│  │ 2026-04-23 16:45:00   2.3 KB     [查看] [还原] [删除]   │  │
│  │ ...                                                      │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  [清理所有备份]                                                  │
└─────────────────────────────────────────────────────────────┘
```

**还原流程**：

1. 用户点击备份项的"还原"按钮
2. 弹出确认对话框：
   ```
   确定要还原到此备份版本吗？
   备份时间: 2026-04-25 14:30:00

   当前版本将自动备份，您可以随时回滚。

   [取消]  [确认还原]
   ```
3. 确认后执行还原：
   - 先备份当前版本
   - 然后将备份文件复制到原位置
   - 刷新编辑器内容

***

#### F5-009: 主配置特殊处理

**功能描述**：
config.yaml 作为Hermes的主配置文件，需要特殊处理和快速访问。

**特殊处理项**：

1. **列表展示**
   - 始终位于列表顶部
   - 带有 ⭐ 图标和"主配置"标签
   - 背景色略微突出
2. **快捷入口**
   - 仪表盘页面提供快捷入口
   - 侧边导航可添加快速访问
3. **编辑提示**
   - 编辑主配置时显示提示信息：
     ```
     ⚠️ 您正在编辑主配置文件，修改可能影响Hermes的整体运行。
     建议编辑前确认或先导出备份。
     ```

***

## 三、API接口设计

### 3.1 接口列表

| 接口                                                    | 方法   | 描述           |
| ----------------------------------------------------- | ---- | ------------ |
| /api/v1/configs                                       | GET  | 获取配置文件列表     |
| /api/v1/configs/:filename                             | GET  | 获取配置文件内容     |
| /api/v1/configs/:filename                             | PUT  | 保存配置文件(自动备份) |
| /api/v1/configs/:filename/validate                    | POST | 校验配置文件语法     |
| /api/v1/configs/:filename/format                      | POST | 格式化配置文件      |
| /api/v1/configs/:filename/backups                     | GET  | 获取备份历史列表     |
| /api/v1/configs/:filename/backups/:backup\_id         | GET  | 获取备份文件内容     |
| /api/v1/configs/:filename/backups/:backup\_id/restore | POST | 还原到指定备份      |

### 3.2 接口详情

#### GET /api/v1/configs

**请求参数**：

| 参数      | 类型     | 必填 | 描述               |
| ------- | ------ | -- | ---------------- |
| type    | string | 否  | 文件类型筛选：yaml/json |
| keyword | string | 否  | 文件名搜索关键词         |

**成功响应**：

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 5,
    "items": [
      {
        "filename": "config.yaml",
        "path": "config.yaml",
        "type": "yaml",
        "size": 2560,
        "size_human": "2.5 KB",
        "modified_at": "2026-04-25T14:30:00Z",
        "is_main": true
      },
      {
        "filename": "models.yaml",
        "path": "models.yaml",
        "type": "yaml",
        "size": 1228,
        "size_human": "1.2 KB",
        "modified_at": "2026-04-24T10:00:00Z",
        "is_main": false
      }
    ]
  }
}
```

***

#### GET /api/v1/configs/:filename

**路径参数**：

- filename: 配置文件名(需URL编码)

**请求参数**：

| 参数   | 类型     | 必填 | 描述             |
| ---- | ------ | -- | -------------- |
| path | string | 否  | 文件子路径(如果在子目录中) |

**成功响应**：

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "filename": "config.yaml",
    "path": "config.yaml",
    "type": "yaml",
    "size": 2560,
    "modified_at": "2026-04-25T14:30:00Z",
    "is_main": true,
    "content": "models:\n  default: gpt-4\n  list:\n    - gpt-3.5-turbo\n    - gpt-4\n...",
    "backup_count": 5
  }
}
```

***

#### PUT /api/v1/configs/:filename

**请求体**：

```json
{
  "path": "config.yaml",
  "content": "models:\n  default: gpt-4\n...",
  "create_backup": true
}
```

**成功响应**：

```json
{
  "code": 200,
  "msg": "配置已保存",
  "data": {
    "filename": "config.yaml",
    "modified_at": "2026-04-25T17:00:00Z",
    "backup_path": "/Users/zhouguangsheng/.hermes/backups/configs/config.yaml/config.yaml_20260425_170000.yaml"
  }
}
```

***

#### POST /api/v1/configs/:filename/validate

**请求体**：

```json
{
  "content": "models:\n  default: gpt-4\n...",
  "type": "yaml"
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
    "warnings": []
  }
}
```

**错误响应示例**：

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "valid": false,
    "errors": [
      {
        "line": 5,
        "column": 3,
        "message": "语法错误: 期望缩进但发现 ':'",
        "severity": "error"
      }
    ],
    "warnings": []
  }
}
```

***

#### GET /api/v1/configs/:filename/backups

**成功响应**：

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "filename": "config.yaml",
    "total": 5,
    "backups": [
      {
        "id": "config.yaml_20260425_143000",
        "filename": "config.yaml_20260425_143000.yaml",
        "created_at": "2026-04-25T14:30:00Z",
        "size": 2560,
        "size_human": "2.5 KB"
      }
    ]
  }
}
```

***

#### POST /api/v1/configs/:filename/backups/:backup\_id/restore

**成功响应**：

```json
{
  "code": 200,
  "msg": "已还原到指定备份",
  "data": {
    "filename": "config.yaml",
    "restored_from": "config.yaml_20260425_143000.yaml",
    "current_backup": "/Users/zhouguangsheng/.hermes/backups/configs/config.yaml/config.yaml_20260425_170000.yaml"
  }
}
```

***

## 四、前端页面设计

### 4.1 路由配置

```typescript
const routes = [
  {
    path: '/configs',
    name: 'Configs',
    component: () => import('@/views/Configs/List.vue'),
    meta: { title: '配置管理' }
  },
  {
    path: '/configs/edit',
    name: 'ConfigEdit',
    component: () => import('@/views/Configs/Edit.vue'),
    meta: { title: '编辑配置' }
  }
]
```

### 4.2 列表页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  配置文件管理                                                      │
├─────────────────────────────────────────────────────────────────┤
│  搜索: [__________]    类型: [全部 ▼]                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ═══════════════════════════════════════════════════════════   │
│  ⭐ 主配置                                                      │
│  ═══════════════════════════════════════════════════════════   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ config.yaml                        yaml   2.5 KB   刚刚    │  │
│  │ 路径: /                                    [编辑] [备份] │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ═══════════════════════════════════════════════════════════   │
│  其他配置                                                        │
│  ═══════════════════════════════════════════════════════════   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ models.yaml                        yaml   1.2 KB   昨天    │  │
│  │ 路径: /                                    [编辑] [备份] │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │ extensions.json                 json   856 B    3天前   │  │
│  │ 路径: /extensions/                        [编辑] [备份] │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 编辑页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  ← 返回列表                                    编辑配置           │
├─────────────────────────────────────────────────────────────────┤
│  文件: config.yaml  (yaml)                    [保存] [取消]     │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 1  models:                                                │  │
│  │ 2    default: gpt-4                                       │  │
│  │ 3    list:                                                │  │
│  │ 4      - gpt-3.5-turbo                                   │  │
│  │ 5      - gpt-4                                           │  │
│  │ 6      - claude-3-opus                                   │  │
│  │ 7                                                          │  │
│  │ 8  skills:                                                │  │
│  │ 9    enabled: true                                        │  │
│  │ 10   auto_load: true                                      │  │
│  │                                                           │  │
│  │ (Monaco Editor，带行号、语法高亮)                          │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  状态: [✅ 语法正确]                                            │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  [格式化] [校验语法] [查看备份] [还原...]                        │
└─────────────────────────────────────────────────────────────────┘
```

***

## 五、数据处理逻辑

### 5.1 配置文件扫描

```python
def scan_config_files() -> List[Dict]:
    """
    扫描.hermes目录下的所有配置文件
    """
    hermes_root = get_hermes_root()
    exclude_dirs = ['sessions', 'skills', 'logs', 'backups', '.git']
    config_files = []
    
    for root, dirs, files in os.walk(hermes_root):
        # 排除不需要扫描的目录
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        
        for filename in files:
            # 检查文件扩展名
            ext = os.path.splitext(filename)[1].lower()
            if ext not in ['.yaml', '.yml', '.json']:
                continue
            
            # 排除隐藏文件
            if filename.startswith('.'):
                continue
            
            filepath = os.path.join(root, filename)
            stat = os.stat(filepath)
            
            # 计算相对路径
            rel_path = os.path.relpath(filepath, hermes_root)
            
            config_files.append({
                "filename": filename,
                "path": rel_path,
                "type": "yaml" if ext in ['.yaml', '.yml'] else "json",
                "size": stat.st_size,
                "size_human": format_size(stat.st_size),
                "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "is_main": filename == "config.yaml" and rel_path == "config.yaml"
            })
    
    # 主配置排前面，其他按修改时间倒序
    config_files.sort(key=lambda x: (not x["is_main"], x["modified_at"]), reverse=True)
    
    return config_files
```

### 5.2 配置文件保存与备份

```python
def save_config_file(rel_path: str, content: str, create_backup: bool = True) -> Tuple[bool, str, str]:
    """
    保存配置文件，可选创建备份
    返回: (成功, 备份路径, 错误信息)
    """
    hermes_root = get_hermes_root()
    filepath = os.path.join(hermes_root, rel_path)
    
    # 确保目录存在
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    backup_path = ""
    
    # 如果文件已存在，创建备份
    if create_backup and os.path.exists(filepath):
        backup_dir = os.path.join(
            hermes_root, "backups", "configs", 
            os.path.splitext(os.path.basename(rel_path))[0]
        )
        os.makedirs(backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = os.path.splitext(rel_path)[1]
        backup_filename = f"{os.path.basename(rel_path)}_{timestamp}{ext}"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        try:
            shutil.copy2(filepath, backup_path)
            logger.info(f"已创建备份: {backup_path}")
            
            # 清理旧备份(保留最近20个)
            _cleanup_old_backups(backup_dir, keep_count=20)
        except Exception as e:
            logger.warning(f"创建备份失败: {e}")
            # 备份失败不阻止保存
    
    try:
        # 写入新内容
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"配置文件已保存: {rel_path}")
        return True, backup_path, ""
    except Exception as e:
        logger.error(f"保存配置文件失败: {e}")
        return False, "", str(e)

def _cleanup_old_backups(backup_dir: str, keep_count: int = 20):
    """
    清理旧备份，只保留最近的N个
    """
    if not os.path.exists(backup_dir):
        return
    
    backups = []
    for filename in os.listdir(backup_dir):
        filepath = os.path.join(backup_dir, filename)
        if os.path.isfile(filepath):
            stat = os.stat(filepath)
            backups.append({
                "path": filepath,
                "mtime": stat.st_mtime
            })
    
    # 按修改时间排序，删除最早的
    backups.sort(key=lambda x: x["mtime"])
    
    if len(backups) > keep_count:
        for backup in backups[:len(backups) - keep_count]:
            try:
                os.remove(backup["path"])
                logger.info(f"已删除旧备份: {backup['path']}")
            except Exception as e:
                logger.warning(f"删除旧备份失败: {e}")
```

### 5.3 语法校验

```python
def validate_config_content(content: str, config_type: str) -> Dict:
    """
    校验配置文件内容
    """
    result = {
        "valid": True,
        "errors": [],
        "warnings": []
    }
    
    if config_type == "yaml":
        try:
            yaml.safe_load(content)
        except yaml.YAMLError as e:
            result["valid"] = False
            line = e.problem_mark.line + 1 if hasattr(e, 'problem_mark') else None
            column = e.problem_mark.column + 1 if hasattr(e, 'problem_mark') else None
            result["errors"].append({
                "line": line,
                "column": column,
                "message": str(e),
                "severity": "error"
            })
    elif config_type == "json":
        try:
            json.loads(content)
        except json.JSONDecodeError as e:
            result["valid"] = False
            result["errors"].append({
                "line": e.lineno,
                "column": e.colno,
                "message": e.msg,
                "severity": "error"
            })
    
    return result
```

***

## 六、模块验收标准

### 6.1 功能验收

- [ ] 配置文件自动识别正确(排除sessions/skills等目录)
- [ ] 主配置文件在列表中特殊展示
- [ ] Monaco Editor正确集成并支持YAML/JSON语法高亮
- [ ] 实时语法校验能正确识别错误
- [ ] 代码格式化功能正常工作
- [ ] 保存前自动创建备份
- [ ] 备份历史列表正确展示
- [ ] 从备份还原功能正常

### 6.2 UI验收

- [ ] 列表页布局清晰，主配置突出显示
- [ ] 编辑器主题随全局主题切换
- [ ] 错误信息显示在正确位置
- [ ] 备份历史弹窗样式美观
- [ ] 暗色主题适配正常

### 6.3 安全性验收

- [ ] 保存失败时不会损坏原文件
- [ ] 还原前自动备份当前版本
- [ ] 超过备份数量限制时自动清理旧备份
- [ ] 编辑主配置时有提示信息

