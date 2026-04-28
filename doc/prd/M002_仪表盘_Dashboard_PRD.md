# M002 - 仪表盘(Dashboard)模块 PRD

## 一、模块概述

### 1.1 基本信息
- **模块ID**: M002
- **模块名称**: 仪表盘(Dashboard)
- **优先级**: 高
- **依赖模块**: M001(系统架构与基础设施)

### 1.2 模块目标
作为系统首页，仪表盘负责展示Hermes本地环境的整体运行状态、关键数据统计、快捷功能入口，为用户提供直观的全局视图和便捷的操作入口。

---

## 二、功能需求

### 2.1 功能列表

| 功能ID | 功能名称 | 功能描述 | 优先级 |
|--------|----------|----------|--------|
| F2-001 | 关键数据统计卡片 | 展示总会话数、技能总数、启用技能数等核心指标 | 高 |
| F2-002 | 目录占用统计 | 展示.hermes目录的磁盘占用情况 | 高 |
| F2-003 | 快捷功能入口 | 提供常用功能的快捷访问按钮 | 高 |
| F2-004 | Hermes基础信息 | 展示Hermes版本、配置目录等基础信息 | 中 |
| F2-005 | 最近活动记录 | 展示最近的会话和技能操作记录 | 中 |

### 2.2 功能详细描述

#### F2-001: 关键数据统计卡片

**功能描述**：
在仪表盘顶部展示4个数据统计卡片，以可视化方式呈现核心指标。

**数据项**：
1. **总会话数**
   - 数值：sessions目录下的会话文件总数
   - 趋势：近7天新增会话数(可选)
   - 卡片颜色：蓝色系 (#409EFF)
   - 点击跳转：会话管理页面

2. **技能总数**
   - 数值：skills目录下的技能文件总数
   - 卡片颜色：绿色系 (#67C23A)
   - 点击跳转：技能管理页面

3. **启用技能数**
   - 数值：状态为enabled的技能数量
   - 占比：显示启用技能/总技能的百分比
   - 卡片颜色：橙色系 (#E6A23C)
   - 点击跳转：技能管理页面(筛选启用状态)

4. **日志文件数**
   - 数值：logs目录下的日志文件总数
   - 卡片颜色：紫色系 (#909399)
   - 点击跳转：设置页面(日志查看)

**前端组件**：
```vue
<!-- 统计卡片组件 -->
<el-row :gutter="20">
  <el-col :span="6">
    <StatCard
      title="总会话数"
      :value="stats.sessionCount"
      trend="+12"
      color="#409EFF"
      icon="Message"
      @click="goToSessions"
    />
  </el-col>
  <!-- 其他3个卡片类似 -->
</el-row>
```

---

#### F2-002: 目录占用统计

**功能描述**：
展示.hermes目录的磁盘占用情况，包括各子目录的占用比例。

**数据展示**：
1. **总占用空间**
   - 格式：`1.2 GB (共 512 GB 可用)`
   - 进度条：显示已占用比例

2. **子目录分布**
   - 饼图展示各目录占用比例
   - 目录列表：sessions、skills、logs、其他文件
   - 每项显示：目录名、大小、占比

**后端API设计**：
```python
# GET /api/v1/dashboard/storage
@app.get("/api/v1/dashboard/storage")
async def get_storage_stats():
    """
    获取目录存储统计信息
    """
    hermes_root = get_hermes_root()
    
    # 计算总大小
    total_size = get_directory_size(hermes_root)
    
    # 计算各子目录大小
    subdirs = {
        "sessions": get_directory_size(os.path.join(hermes_root, "sessions")),
        "skills": get_directory_size(os.path.join(hermes_root, "skills")),
        "logs": get_directory_size(os.path.join(hermes_root, "logs")),
    }
    
    # 获取磁盘剩余空间
    disk_usage = shutil.disk_usage(hermes_root)
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total_size": total_size,
            "total_size_human": format_size(total_size),
            "disk_free": disk_usage.free,
            "disk_free_human": format_size(disk_usage.free),
            "disk_used_percent": round((disk_usage.used / disk_usage.total) * 100, 1),
            "subdirs": [
                {
                    "name": name,
                    "size": size,
                    "size_human": format_size(size),
                    "percent": round((size / total_size) * 100, 1) if total_size > 0 else 0
                }
                for name, size in subdirs.items()
            ]
        }
    }
```

---

#### F2-003: 快捷功能入口

**功能描述**：
提供常用功能的快捷访问按钮，方便用户快速进入对应功能页面。

**快捷入口列表**：

| 入口名称 | 图标 | 描述 | 跳转目标 |
|----------|------|------|----------|
| 新建会话 | Plus | 快速开始新的对话 | /sessions/new |
| 技能管理 | MagicStick | 查看和管理所有技能 | /skills |
| 配置编辑 | Setting | 编辑主配置文件 | /configs/config.yaml |
| 目录备份 | Download | 一键备份整个.hermes目录 | /settings (触发备份) |
| 日志查看 | Document | 查看运行日志 | /settings?tab=logs |

**前端布局**：
- 使用图标卡片网格布局
- 鼠标悬停有轻微放大和阴影效果
- 支持键盘快捷键提示

---

#### F2-004: Hermes基础信息

**功能描述**：
展示Hermes环境的基础信息，帮助用户了解当前运行环境。

**信息项**：
| 信息项 | 来源 | 示例值 |
|--------|------|--------|
| 数据目录 | 配置项 | `/Users/zhouguangsheng/.hermes` |
| Hermes版本 | 版本文件/命令 | `v1.2.3` |
| 主配置文件 | 固定路径 | `config.yaml` |
| 默认模型 | 配置读取 | `gpt-4` |
| 运行状态 | 服务检测 | `运行中` |

---

#### F2-005: 最近活动记录

**功能描述**：
展示最近的会话和技能操作记录，让用户快速了解最近的活动情况。

**记录类型**：
1. **最近会话**
   - 显示最近5个会话
   - 每项显示：会话标题(或前50字符)、更新时间、对话轮次
   - 点击可直接进入会话详情

2. **最近修改的技能**
   - 显示最近修改的3个技能
   - 每项显示：技能名称、修改时间、状态
   - 点击可进入技能编辑

---

## 三、API接口设计

### 3.1 接口列表

| 接口 | 方法 | 描述 |
|------|------|------|
| /api/v1/dashboard/stats | GET | 获取仪表盘统计数据 |
| /api/v1/dashboard/storage | GET | 获取存储统计信息 |
| /api/v1/dashboard/recent | GET | 获取最近活动记录 |
| /api/v1/dashboard/info | GET | 获取Hermes基础信息 |

### 3.2 接口详情

#### GET /api/v1/dashboard/stats

**请求参数**：无

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "session_count": 128,
    "skill_count": 15,
    "enabled_skill_count": 12,
    "log_count": 42,
    "recent_session_count": 8
  }
}
```

---

#### GET /api/v1/dashboard/recent

**请求参数**：
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| session_limit | int | 否 | 最近会话数量，默认5 |
| skill_limit | int | 否 | 最近技能数量，默认3 |

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "recent_sessions": [
      {
        "id": "session_001",
        "title": "如何优化Python代码性能",
        "updated_at": "2026-04-25T14:30:00Z",
        "turn_count": 12
      }
    ],
    "recent_skills": [
      {
        "id": "code_review",
        "name": "代码审查助手",
        "updated_at": "2026-04-24T10:00:00Z",
        "status": "enabled"
      }
    ]
  }
}
```

---

#### GET /api/v1/dashboard/info

**请求参数**：无

**成功响应**：
```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "hermes_root": "/Users/zhouguangsheng/.hermes",
    "version": "v1.2.3",
    "main_config": "config.yaml",
    "default_model": "gpt-4",
    "runtime_status": "running"
  }
}
```

---

## 四、前端页面设计

### 4.1 页面布局结构

```
┌─────────────────────────────────────────────────────────────┐
│                        顶部导航栏                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │              关键数据统计卡片区域 (4列)                │  │
│  │  [会话数]  [技能数]  [启用技能]  [日志数]              │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────┬──────────────────────────┐  │
│  │                          │                          │  │
│  │    目录占用统计区域        │    快捷功能入口区域        │  │
│  │    (饼图 + 列表)          │    (图标卡片网格)          │  │
│  │                          │                          │  │
│  ├──────────────────────────┴──────────────────────────┤  │
│  │                                                         │  │
│  │              Hermes基础信息 + 最近活动记录              │  │
│  │         (左侧信息卡片，右侧活动列表)                    │  │
│  │                                                         │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 响应式设计

| 屏幕宽度 | 布局调整 |
|----------|----------|
| >= 1200px | 4列统计卡片，左右分栏布局 |
| 768px - 1199px | 2列统计卡片，上下布局 |
| < 768px | 1列统计卡片，单列流式布局 |

---

## 五、数据处理逻辑

### 5.1 目录大小计算

```python
def get_directory_size(path: str) -> int:
    """
    递归计算目录大小(字节)
    """
    total_size = 0
    if not os.path.exists(path):
        return 0
    
    for entry in os.scandir(path):
        if entry.is_file():
            total_size += entry.stat().st_size
        elif entry.is_dir():
            total_size += get_directory_size(entry.path)
    
    return total_size

def format_size(size_bytes: int) -> str:
    """
    将字节转换为可读格式 (B, KB, MB, GB)
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"
```

### 5.2 最近会话获取

```python
def get_recent_sessions(limit: int = 5) -> List[Dict]:
    """
    获取最近更新的会话列表
    """
    sessions_dir = os.path.join(get_hermes_root(), "sessions")
    if not os.path.exists(sessions_dir):
        return []
    
    sessions = []
    for filename in os.listdir(sessions_dir):
        if filename.endswith(".json"):
            filepath = os.path.join(sessions_dir, filename)
            stat = os.stat(filepath)
            
            # 读取会话内容获取标题和轮次
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                sessions.append({
                    "id": data.get("id", filename[:-5]),
                    "title": data.get("title") or extract_title(data.get("messages", [])),
                    "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "turn_count": len(data.get("messages", [])) // 2
                })
            except:
                continue
    
    # 按更新时间排序，取前N个
    sessions.sort(key=lambda x: x["updated_at"], reverse=True)
    return sessions[:limit]
```

---

## 六、模块验收标准

### 6.1 功能验收
- [ ] 统计卡片正确显示总会话数、技能总数、启用技能数
- [ ] 目录占用统计正确显示总大小和各子目录占比
- [ ] 快捷功能入口可正常点击跳转
- [ ] Hermes基础信息正确展示
- [ ] 最近活动记录按时间正确排序

### 6.2 UI验收
- [ ] 页面布局与设计稿一致
- [ ] 亮色/暗色主题切换正常
- [ ] 响应式布局适配不同屏幕尺寸
- [ ] 统计卡片悬停效果正常
- [ ] 饼图/进度条渲染正确

### 6.3 性能验收
- [ ] 页面加载时间 < 2秒
- [ ] 统计数据获取时间 < 500ms
- [ ] 目录大小计算不会阻塞页面渲染(异步加载)
