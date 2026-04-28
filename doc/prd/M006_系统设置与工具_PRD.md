# M006 - 系统设置与工具模块 PRD

## 一、模块概述

### 1.1 基本信息
- **模块ID**: M006
- **模块名称**: 系统设置与工具
- **优先级**: 中
- **依赖模块**: M001(系统架构与基础设施)

### 1.2 模块目标
提供系统级别的设置和辅助工具功能，包括明暗主题切换、整体目录一键备份、基础系统设置、目录路径展示、日志查看等辅助功能，为用户提供便捷的系统管理能力。

---

## 二、功能需求

### 2.1 功能列表

| 功能ID | 功能名称 | 功能描述 | 优先级 |
|--------|----------|----------|--------|
| F6-001 | 明暗主题切换 | 在亮色/暗色主题间切换，持久化保存 | 高 |
| F6-002 | 目录路径展示 | 显示Hermes数据目录的完整路径和基本信息 | 高 |
| F6-003 | 整体目录一键备份 | 备份整个.hermes目录到指定位置 | 高 |
| F6-004 | 备份管理 | 查看、管理、删除目录备份 | 中 |
| F6-005 | 日志查看 | 查看Hermes运行日志 | 中 |
| F6-006 | 基础设置 | 端口配置、语言设置等基础选项 | 中 |
| F6-007 | 关于信息 | 版本信息、项目信息展示 | 低 |

### 2.2 功能详细描述

#### F6-001: 明暗主题切换

**功能描述**：
提供全局主题切换功能，支持亮色主题和暗色主题，用户偏好持久化保存。

**主题切换方式**：
1. **设置页开关**：设置页面提供明确的主题切换选项
2. **快捷切换**：顶部导航栏提供主题切换图标按钮
3. **系统跟随**：可选跟随系统主题自动切换

**主题持久化**：
- 使用 localStorage 存储用户主题偏好
- 页面刷新后保持用户选择的主题
- 首次访问默认使用系统主题

**前端实现**：
```typescript
// 主题管理 store
import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  const theme = ref<'light' | 'dark' | 'system'>('system')
  
  // 从 localStorage 恢复
  const savedTheme = localStorage.getItem('theme')
  if (savedTheme) {
    theme.value = savedTheme as 'light' | 'dark' | 'system'
  }
  
  // 应用主题
  function applyTheme(newTheme: string) {
    const root = document.documentElement
    
    if (newTheme === 'system') {
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      root.classList.toggle('dark', prefersDark)
    } else {
      root.classList.toggle('dark', newTheme === 'dark')
    }
  }
  
  // 设置主题
  function setTheme(newTheme: 'light' | 'dark' | 'system') {
    theme.value = newTheme
    localStorage.setItem('theme', newTheme)
    applyTheme(newTheme)
  }
  
  // 监听系统主题变化(当选择system时)
  if (theme.value === 'system') {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
      if (theme.value === 'system') {
        applyTheme('system')
      }
    })
  }
  
  applyTheme(theme.value)
  
  return {
    theme,
    setTheme
  }
})
```

**主题切换UI**：
```
┌─────────────────────────────────────┐
│  主题设置                             │
│  ─────────────────────────────────── │
│                                     │
│  ○ 亮色主题    ● 暗色主题    ○ 跟随系统 │
│                                     │
│  [亮色预览]  [暗色预览]              │
│                                     │
└─────────────────────────────────────┘
```

---

#### F6-002: 目录路径展示

**功能描述**：
展示Hermes数据目录的完整路径和基本信息，方便用户了解数据存储位置。

**展示信息**：
| 信息项 | 描述 | 示例值 |
|--------|------|--------|
| 数据根目录 | .hermes目录的完整路径 | /Users/zhouguangsheng/.hermes |
| 总大小 | 目录占用空间 | 1.2 GB |
| 会话目录 | sessions目录大小 | 856 MB |
| 技能目录 | skills目录大小 | 12 MB |
| 日志目录 | logs目录大小 | 256 MB |
| 配置文件 | 配置文件数量 | 5 个 |

**额外功能**：
- 点击路径可复制到剪贴板
- 提供"在Finder中打开"按钮(MacOS特有)
- 显示各子目录的大小统计

**前端UI**：
```
┌─────────────────────────────────────────────────────────────┐
│  📁 数据目录                                                   │
│  ─────────────────────────────────────────────────────────── │
│                                                             │
│  路径: /Users/zhouguangsheng/.hermes          [复制] [打开] │
│                                                             │
│  总大小: 1.2 GB                                              │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ 子目录统计:                                            │  │
│  │  📂 sessions    856 MB  (71%)  [████████████░░░░]   │  │
│  │  📂 logs        256 MB  (21%)  [████░░░░░░░░░░░░]   │  │
│  │  📂 skills       12 MB  (1%)   [█░░░░░░░░░░░░░░░]   │  │
│  │  📄 配置文件      5 个                                 │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

#### F6-003 & F6-004: 整体目录备份与管理

**功能描述**：
提供一键备份整个.hermes目录的功能，以及备份历史的查看和管理。

**备份功能**：

1. **一键备份**
   - 点击按钮即可开始备份
   - 显示备份进度条
   - 完成后显示备份文件信息

2. **备份选项**
   - 备份位置：默认 `.hermes/backups/full/`
   - 可选自定义备份路径
   - 备份文件名格式：`hermes_backup_YYYYMMDD_HHMMSS.tar.gz`

3. **备份进度展示**
```
┌─────────────────────────────────────────────────────────────┐
│  🔄 正在备份...                                               │
│  ─────────────────────────────────────────────────────────── │
│                                                             │
│  进度: [████████████████████████████░░░░]  85%              │
│                                                             │
│  当前文件: sessions/session_001.json                        │
│                                                             │
│  已处理: 1,234 个文件 / 总计 1,452 个文件                   │
│  已压缩: 985 MB / 预计 1.2 GB                               │
│                                                             │
│                                      [取消]                  │
└─────────────────────────────────────────────────────────────┘
```

**备份管理功能**：

1. **备份列表展示**
| 备份名称 | 时间 | 大小 | 操作 |
|----------|------|------|------|
| hermes_backup_20260425_143000.tar.gz | 2026-04-25 14:30 | 1.2 GB | [恢复] [下载] [删除] |
| hermes_backup_20260420_100000.tar.gz | 2026-04-20 10:00 | 1.1 GB | [恢复] [下载] [删除] |

2. **恢复功能**
   - 点击恢复按钮
   - 确认对话框警告
   - 先备份当前状态
   - 解压覆盖.hermes目录
   - 完成后提示刷新页面

3. **自动备份策略(可选)**
   - 可设置定期自动备份
   - 备份周期：每天/每周/每月
   - 保留数量：最近N个备份

**后端备份实现**：
```python
import tarfile
import tempfile
from datetime import datetime

def create_full_backup(custom_path: str = None) -> Dict:
    """
    创建整个.hermes目录的完整备份
    """
    hermes_root = get_hermes_root()
    
    # 确定备份路径
    if custom_path:
        backup_dir = os.path.dirname(custom_path)
        os.makedirs(backup_dir, exist_ok=True)
        backup_path = custom_path
    else:
        backup_dir = os.path.join(hermes_root, "backups", "full")
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"hermes_backup_{timestamp}.tar.gz"
        backup_path = os.path.join(backup_dir, backup_filename)
    
    # 统计文件数量(用于进度)
    total_files = 0
    for root, dirs, files in os.walk(hermes_root):
        # 排除backups目录本身
        if "backups" in root and root.endswith("backups"):
            dirs[:] = []
            continue
        total_files += len(files)
    
    # 创建压缩包
    processed = 0
    with tarfile.open(backup_path, "w:gz", compresslevel=5) as tar:
        for root, dirs, files in os.walk(hermes_root):
            # 排除backups目录
            rel_root = os.path.relpath(root, hermes_root)
            if rel_root.startswith("backups"):
                dirs[:] = []
                continue
            
            for filename in files:
                filepath = os.path.join(root, filename)
                arcname = os.path.relpath(filepath, hermes_root)
                
                try:
                    tar.add(filepath, arcname=arcname)
                except Exception as e:
                    logger.warning(f"跳过文件 {filepath}: {e}")
                
                processed += 1
                # 可通过某种机制报告进度...
    
    # 获取备份文件信息
    stat = os.stat(backup_path)
    
    return {
        "success": True,
        "backup_path": backup_path,
        "filename": os.path.basename(backup_path),
        "size": stat.st_size,
        "size_human": format_size(stat.st_size),
        "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "total_files": total_files
    }

def restore_full_backup(backup_path: str) -> Dict:
    """
    从备份恢复整个.hermes目录
    """
    hermes_root = get_hermes_root()
    
    if not os.path.exists(backup_path):
        return {"success": False, "error": "备份文件不存在"}
    
    # 1. 先备份当前状态
    logger.info("创建当前状态备份...")
    current_backup = create_full_backup()
    
    # 2. 清空.hermes目录(保留backups)
    logger.info("清理当前目录...")
    for item in os.listdir(hermes_root):
        if item == "backups":
            continue
        item_path = os.path.join(hermes_root, item)
        try:
            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
            else:
                os.remove(item_path)
        except Exception as e:
            logger.warning(f"清理失败 {item_path}: {e}")
    
    # 3. 解压备份
    logger.info("解压备份文件...")
    try:
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(path=hermes_root)
    except Exception as e:
        logger.error(f"解压失败: {e}")
        # 尝试恢复
        if current_backup.get("success"):
            logger.info("尝试恢复到之前的状态...")
            with tarfile.open(current_backup["backup_path"], "r:gz") as tar:
                tar.extractall(path=hermes_root)
        return {"success": False, "error": str(e)}
    
    return {
        "success": True,
        "current_backup": current_backup.get("backup_path"),
        "restored_from": backup_path
    }
```

---

#### F6-005: 日志查看

**功能描述**：
提供Hermes运行日志的在线查看功能，方便用户排查问题。

**日志功能**：

1. **日志列表**
   - 显示logs目录下的所有日志文件
   - 按时间倒序排列
   - 显示文件名、大小、修改时间

2. **日志查看器**
   - 支持大文件分页加载
   - 支持关键词搜索
   - 支持日志级别过滤(INFO/WARN/ERROR)
   - 支持行号显示
   - 支持一键复制

3. **日志文件信息**
| 字段 | 描述 |
|------|------|
| 文件名 | log_20260425.log |
| 文件大小 | 2.5 MB |
| 修改时间 | 2026-04-25 17:30:00 |
| 行数 | 12,456 行 |
| 错误数 | 5 个 |
| 警告数 | 23 个 |

**日志查看器UI**：
```
┌─────────────────────────────────────────────────────────────────┐
│  log_20260425.log                                    [下载] [复制] │
├─────────────────────────────────────────────────────────────────┤
│  搜索: [__________]    级别: [全部 ▼]    [刷新]                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 1  2026-04-25 10:00:01 [INFO] Hermes启动成功             │  │
│  │ 2  2026-04-25 10:00:02 [INFO] 加载配置文件: config.yaml  │  │
│  │ 3  2026-04-25 10:00:03 [INFO] 已加载 15 个技能           │  │
│  │ 4  2026-04-25 10:05:23 [WARN] 会话 session_001 超时      │  │
│  │ 5  2026-04-25 10:10:45 [ERROR] 模型调用失败: API超时     │  │
│  │ 6  ...                                                   │  │
│  │                                                           │  │
│  │ (Monaco Editor或自定义日志查看器)                          │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  [上一页]  1 2 3 4 ... 15  [下一页]        行 1-100 / 共 12456 行 │
└─────────────────────────────────────────────────────────────────┘
```

---

#### F6-006: 基础设置

**功能描述**：
提供Dashboard应用的基础设置选项。

**设置项**：

1. **应用设置**
   - 服务端口：后端服务端口(默认8080)
   - 前端端口：前端开发服务端口(默认5173)
   - 语言：界面语言(中文/英文)

2. **列表设置**
   - 默认分页数量：10/20/50/100
   - 默认排序字段
   - 默认排序方向

3. **编辑器设置**
   - 字体大小
   - 制表符宽度
   - 是否显示行号
   - 是否自动换行

**设置持久化**：
- 前端设置：localStorage存储
- 后端设置：配置文件存储
- 设置修改后需要重启服务的需提示

---

#### F6-007: 关于信息

**功能描述**：
展示应用版本信息、项目信息等。

**展示内容**：
| 项目 | 信息 |
|------|------|
| 应用名称 | Hermes Dashboard |
| 版本号 | v1.0.0 |
| 构建时间 | 2026-04-25 |
| 技术栈 | Vue 3 + FastAPI |
| 项目仓库 | (可选链接) |

---

## 三、API接口设计

### 3.1 接口列表

| 接口 | 方法 | 描述 |
|------|------|------|
| /api/v1/system/info | GET | 获取系统信息 |
| /api/v1/system/backup | POST | 创建完整备份 |
| /api/v1/system/backups | GET | 获取备份列表 |
| /api/v1/system/backups/:id | GET | 获取备份详情 |
| /api/v1/system/backups/:id | DELETE | 删除备份 |
| /api/v1/system/backups/:id/restore | POST | 恢复备份 |
| /api/v1/system/logs | GET | 获取日志文件列表 |
| /api/v1/system/logs/:filename | GET | 获取日志内容 |
| /api/v1/system/settings | GET | 获取系统设置 |
| /api/v1/system/settings | PUT | 更新系统设置 |

### 3.2 接口详情

#### GET /api/v1/system/info

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "hermes_root": "/Users/zhouguangsheng/.hermes",
    "total_size": 1288490188,
    "total_size_human": "1.2 GB",
    "directories": [
      {
        "name": "sessions",
        "size": 897581056,
        "size_human": "856 MB",
        "percent": 71
      },
      {
        "name": "logs",
        "size": 268435456,
        "size_human": "256 MB",
        "percent": 21
      },
      {
        "name": "skills",
        "size": 12582912,
        "size_human": "12 MB",
        "percent": 1
      }
    ],
    "config_count": 5,
    "dashboard_version": "1.0.0"
  }
}
```

---

#### POST /api/v1/system/backup

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| custom_path | string | 否 | 自定义备份路径 |

**成功响应**：
```json
{
  "code": 200,
  "msg": "备份创建成功",
  "data": {
    "backup_path": "/Users/zhouguangsheng/.hermes/backups/full/hermes_backup_20260425_143000.tar.gz",
    "filename": "hermes_backup_20260425_143000.tar.gz",
    "size": 1288490188,
    "size_human": "1.2 GB",
    "created_at": "2026-04-25T14:30:00Z"
  }
}
```

---

#### GET /api/v1/system/backups

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 3,
    "backups": [
      {
        "id": "hermes_backup_20260425_143000",
        "filename": "hermes_backup_20260425_143000.tar.gz",
        "path": "/Users/zhouguangsheng/.hermes/backups/full/hermes_backup_20260425_143000.tar.gz",
        "size": 1288490188,
        "size_human": "1.2 GB",
        "created_at": "2026-04-25T14:30:00Z"
      }
    ]
  }
}
```

---

#### POST /api/v1/system/backups/:id/restore

**成功响应**：
```json
{
  "code": 200,
  "msg": "恢复成功",
  "data": {
    "restored_from": "hermes_backup_20260425_143000.tar.gz",
    "current_backup": "/Users/zhouguangsheng/.hermes/backups/full/hermes_backup_20260425_170000.tar.gz"
  }
}
```

---

#### GET /api/v1/system/logs

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "total": 7,
    "logs": [
      {
        "filename": "log_20260425.log",
        "size": 2621440,
        "size_human": "2.5 MB",
        "modified_at": "2026-04-25T17:30:00Z",
        "error_count": 5,
        "warn_count": 23
      }
    ]
  }
}
```

---

#### GET /api/v1/system/logs/:filename

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| page | int | 否 | 页码，默认1 |
| page_size | int | 否 | 每页行数，默认100 |
| keyword | string | 否 | 搜索关键词 |
| level | string | 否 | 日志级别过滤：INFO/WARN/ERROR |

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "filename": "log_20260425.log",
    "total_lines": 12456,
    "page": 1,
    "page_size": 100,
    "lines": [
      {
        "line_number": 1,
        "timestamp": "2026-04-25 10:00:01",
        "level": "INFO",
        "message": "Hermes启动成功"
      },
      {
        "line_number": 5,
        "timestamp": "2026-04-25 10:10:45",
        "level": "ERROR",
        "message": "模型调用失败: API超时"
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
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Settings/Index.vue'),
    meta: { title: '系统设置' },
    children: [
      {
        path: '',
        redirect: '/settings/general'
      },
      {
        path: 'general',
        name: 'SettingsGeneral',
        component: () => import('@/views/Settings/General.vue')
      },
      {
        path: 'backup',
        name: 'SettingsBackup',
        component: () => import('@/views/Settings/Backup.vue')
      },
      {
        path: 'logs',
        name: 'SettingsLogs',
        component: () => import('@/views/Settings/Logs.vue')
      },
      {
        path: 'about',
        name: 'SettingsAbout',
        component: () => import('@/views/Settings/About.vue')
      }
    ]
  }
]
```

### 4.2 设置页布局

```
┌─────────────────────────────────────────────────────────────────┐
│  系统设置                                                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┬──────────────────────────────────────────┐  │
│  │              │                                          │  │
│  │  ○ 通用设置   │      通用设置内容                       │  │
│  │  ○ 备份管理   │                                          │  │
│  │  ○ 日志查看   │                                          │  │
│  │  ○ 关于       │                                          │  │
│  │              │                                          │  │
│  └──────────────┴──────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 通用设置页

```
┌─────────────────────────────────────────────────────────────┐
│  通用设置                                                       │
├─────────────────────────────────────────────────────────────┤
│                                                                 │
│  外观设置                                                       │
│  ───────────────────────────────────────────────────────────  │
│  主题: ○ 亮色  ● 暗色  ○ 跟随系统                              │
│                                                                 │
│  列表设置                                                       │
│  ───────────────────────────────────────────────────────────  │
│  每页显示数量: [20 ▼]                                          │
│  默认排序: [更新时间 ▼]  方向: [降序 ▼]                        │
│                                                                 │
│  编辑器设置                                                     │
│  ───────────────────────────────────────────────────────────  │
│  字体大小: [14px ▼]    制表符宽度: [2 ▼]                      │
│  ☑ 显示行号    ☑ 自动换行                                      │
│                                                                 │
│  数据目录                                                       │
│  ───────────────────────────────────────────────────────────  │
│  路径: /Users/zhouguangsheng/.hermes        [复制] [打开]     │
│  总大小: 1.2 GB                                                 │
│                                                                 │
│                                              [保存设置]         │
└─────────────────────────────────────────────────────────────┘
```

### 4.4 备份管理页

```
┌─────────────────────────────────────────────────────────────┐
│  备份管理                                                       │
├─────────────────────────────────────────────────────────────┤
│                                                                 │
│  [立即备份]  一键备份整个.hermes目录                            │
│                                                                 │
│  备份历史                                                       │
│  ───────────────────────────────────────────────────────────  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ 备份名称                    大小      时间          操作   │  │
│  ├─────────────────────────────────────────────────────┤  │
│  │ hermes_backup_20260425_143000.tar.gz              │  │
│  │                             1.2 GB   2026-04-25   │  │
│  │                                           [恢复][删除]│  │
│  ├─────────────────────────────────────────────────────┤  │
│  │ hermes_backup_20260420_100000.tar.gz              │  │
│  │                             1.1 GB   2026-04-20   │  │
│  │                                           [恢复][删除]│  │
│  └─────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 五、模块验收标准

### 5.1 功能验收
- [ ] 主题切换功能正常，亮色/暗色主题正确切换
- [ ] 主题偏好持久化保存，刷新页面后保持
- [ ] 目录路径正确展示，可复制和在Finder中打开
- [ ] 一键备份功能正常工作，进度显示正确
- [ ] 备份列表正确展示所有备份文件
- [ ] 备份恢复功能正常(需谨慎测试)
- [ ] 日志文件列表正确展示
- [ ] 日志内容支持分页查看和搜索
- [ ] 基础设置可保存和恢复

### 5.2 UI验收
- [ ] 主题切换后所有组件样式正确
- [ ] 设置页布局清晰，分组合理
- [ ] 备份进度条显示正确
- [ ] 日志查看器支持滚动和搜索
- [ ] 暗色主题适配正常

### 5.3 性能验收
- [ ] 主题切换无明显闪烁
- [ ] 目录大小计算响应时间 < 500ms
- [ ] 日志分页加载响应时间 < 200ms
- [ ] 备份操作不阻塞UI(异步执行)
