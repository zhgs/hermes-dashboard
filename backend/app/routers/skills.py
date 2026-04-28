import os
import re
import shutil
import yaml
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request

from ..config import get_hermes_root, ensure_hermes_dirs
from ..utils import (
    standard_response, format_size, create_backup, 
    cleanup_old_backups
)

router = APIRouter(prefix="/api/v1/skills", tags=["skills"])


def parse_yaml_front_matter(content: str) -> Tuple[Dict[str, Any], str]:
    """
    解析 Markdown 文件中的 YAML Front Matter
    返回: (front_matter_dict, remaining_content)
    """
    front_matter = {}
    remaining = content
    
    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.match(pattern, content, re.DOTALL)
    
    if match:
        yaml_content = match.group(1)
        try:
            front_matter = yaml.safe_load(yaml_content) or {}
        except yaml.YAMLError:
            front_matter = {}
        remaining = content[match.end():]
    
    return front_matter, remaining


def find_skill_md_files(skills_dir: str) -> List[Dict[str, str]]:
    """
    递归查找 skills 目录下所有的 SKILL.md 文件
    返回: [{
        "skill_id": "apple-notes",
        "category": "apple",
        "filepath": "/path/to/skills/apple/apple-notes/SKILL.md"
    }, ...]
    """
    skills = []
    skills_path = Path(skills_dir)
    
    if not skills_path.exists():
        return skills
    
    for md_file in skills_path.rglob("SKILL.md"):
        rel_path = md_file.relative_to(skills_path)
        parts = rel_path.parts
        
        skill_id = parts[-2] if len(parts) >= 2 else parts[0] if len(parts) >= 1 else "unknown"
        
        category = parts[0] if len(parts) >= 3 else (
            parts[0] if len(parts) == 2 and parts[0] != skill_id else "general"
        )
        
        skills.append({
            "skill_id": skill_id,
            "category": category,
            "filepath": str(md_file)
        })
    
    return skills


def find_skill_md_by_id(skill_id: str, skills_dir: str) -> Optional[str]:
    """
    根据技能 ID 查找对应的 SKILL.md 文件路径
    """
    skills_path = Path(skills_dir)
    
    if not skills_path.exists():
        return None
    
    for md_file in skills_path.rglob("SKILL.md"):
        rel_path = md_file.relative_to(skills_path)
        parts = rel_path.parts
        
        current_skill_id = parts[-2] if len(parts) >= 2 else parts[0] if len(parts) >= 1 else ""
        
        if current_skill_id == skill_id:
            return str(md_file)
    
    return None


def extract_skill_from_md(filepath: str, skill_id: str, category: str) -> Optional[Dict[str, Any]]:
    """
    从 SKILL.md 文件中提取技能信息
    """
    try:
        stat = os.stat(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_content = f.read()
        
        front_matter, md_content = parse_yaml_front_matter(raw_content)
        
        name = front_matter.get("name", skill_id)
        description = front_matter.get("description", "")
        version = front_matter.get("version", "")
        author = front_matter.get("author", "")
        license_info = front_matter.get("license", "")
        platforms = front_matter.get("platforms", [])
        metadata = front_matter.get("metadata", {})
        prerequisites = front_matter.get("prerequisites", {})
        
        tags = metadata.get("hermes", {}).get("tags", [])
        related_skills = metadata.get("hermes", {}).get("related_skills", [])
        
        triggers = []
        if tags:
            triggers.extend(tags)
        if name:
            triggers.append(name)
        
        return {
            "id": skill_id,
            "name": name,
            "description": description,
            "status": "enabled",
            "version": version,
            "author": author,
            "license": license_info,
            "platforms": platforms,
            "triggers": triggers,
            "triggers_count": len(triggers),
            "category": category,
            "tags": tags,
            "related_skills": related_skills,
            "prerequisites": prerequisites,
            "metadata": metadata,
            "raw_content": raw_content,
            "md_content": md_content,
            "source_type": "skill_md",
            "filepath": filepath,
            "created_at": datetime.fromtimestamp(stat.st_birthtime).isoformat(),
            "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
        
    except Exception as e:
        return None


def extract_skill_from_yaml(filepath: str, skill_id: str) -> Optional[Dict[str, Any]]:
    """
    从 YAML 文件中提取技能信息（原有逻辑，保持向后兼容）
    """
    try:
        stat = os.stat(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_content = f.read()
            config = yaml.safe_load(raw_content) or {}
        
        name = config.get("name", skill_id)
        description = config.get("description", "")
        skill_status = config.get("status", "enabled")
        triggers = config.get("triggers", [])
        category = config.get("metadata", {}).get("category", "general")
        
        return {
            "id": skill_id,
            "name": name,
            "description": description,
            "status": skill_status,
            "triggers": triggers,
            "triggers_count": len(triggers),
            "category": category,
            "prompt": config.get("prompt", ""),
            "rules": config.get("rules", []),
            "metadata": config.get("metadata", {}),
            "raw_content": raw_content,
            "source_type": "yaml",
            "filepath": filepath,
            "created_at": datetime.fromtimestamp(stat.st_birthtime).isoformat(),
            "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
        
    except Exception as e:
        return None


@router.get("")
async def get_skills(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    source_type: Optional[str] = Query(None)
):
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    ensure_hermes_dirs()
    
    skills = []
    seen_ids = set()
    
    if os.path.exists(skills_dir):
        skill_md_files = find_skill_md_files(skills_dir)
        for skill_info in skill_md_files:
            skill_id = skill_info["skill_id"]
            if skill_id in seen_ids:
                continue
            
            skill = extract_skill_from_md(
                skill_info["filepath"],
                skill_info["skill_id"],
                skill_info["category"]
            )
            
            if skill:
                if source_type and skill.get("source_type") != source_type:
                    continue
                if status and skill.get("status") != status:
                    continue
                if keyword:
                    keyword_lower = keyword.lower()
                    name_match = keyword_lower in skill.get("name", "").lower()
                    desc_match = keyword_lower in skill.get("description", "").lower()
                    if not (name_match or desc_match):
                        continue
                
                seen_ids.add(skill_id)
                skills.append(skill)
        
        for filename in os.listdir(skills_dir):
            if filename.endswith((".yaml", ".yml")):
                skill_id = os.path.splitext(filename)[0]
                if skill_id in seen_ids:
                    continue
                
                filepath = os.path.join(skills_dir, filename)
                skill = extract_skill_from_yaml(filepath, skill_id)
                
                if skill:
                    if source_type and skill.get("source_type") != source_type:
                        continue
                    if status and skill.get("status") != status:
                        continue
                    if keyword:
                        keyword_lower = keyword.lower()
                        name_match = keyword_lower in skill.get("name", "").lower()
                        desc_match = keyword_lower in skill.get("description", "").lower()
                        if not (name_match or desc_match):
                            continue
                    
                    seen_ids.add(skill_id)
                    skills.append(skill)
    
    skills.sort(key=lambda x: x["updated_at"], reverse=True)
    
    total = len(skills)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_items = skills[start:end]
    
    return standard_response(data={
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": paginated_items
    })


@router.get("/{skill_id}")
async def get_skill(skill_id: str):
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    
    md_filepath = find_skill_md_by_id(skill_id, skills_dir)
    if md_filepath:
        skill_md_files = find_skill_md_files(skills_dir)
        category = "general"
        for info in skill_md_files:
            if info["skill_id"] == skill_id:
                category = info["category"]
                break
        
        skill = extract_skill_from_md(md_filepath, skill_id, category)
        if skill:
            return standard_response(data=skill)
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    if not os.path.exists(filepath):
        filepath = os.path.join(skills_dir, f"{skill_id}.yml")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="技能不存在")
    
    skill = extract_skill_from_yaml(filepath, skill_id)
    if skill:
        return standard_response(data=skill)
    
    raise HTTPException(status_code=500, detail="读取技能失败")


@router.post("")
async def create_skill(request: Request):
    body = await request.json()
    name = body.get("name", "")
    skill_id = body.get("id", name.lower().replace(" ", "_").replace("-", "_"))
    template = body.get("template", "blank")
    
    if not skill_id:
        raise HTTPException(status_code=400, detail="技能ID不能为空")
    
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    os.makedirs(skills_dir, exist_ok=True)
    
    existing_md = find_skill_md_by_id(skill_id, skills_dir)
    if existing_md:
        raise HTTPException(status_code=400, detail="技能ID已存在（SKILL.md格式）")
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    
    if os.path.exists(filepath):
        raise HTTPException(status_code=400, detail="技能ID已存在")
    
    template_content = _get_template_content(template, name, skill_id)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(template_content)
        
        stat = os.stat(filepath)
        
        return standard_response(msg="技能创建成功", data={
            "id": skill_id,
            "name": name,
            "created_at": datetime.fromtimestamp(stat.st_birthtime).isoformat()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建技能失败: {str(e)}")


@router.put("/{skill_id}")
async def update_skill(skill_id: str, request: Request):
    body = await request.json()
    content = body.get("content", "")
    config_format = body.get("format", "yaml")
    
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    backups_dir = os.path.join(hermes_root, "backups", "skills")
    
    md_filepath = find_skill_md_by_id(skill_id, skills_dir)
    if md_filepath:
        raise HTTPException(status_code=400, detail="SKILL.md格式的技能为只读，无法修改")
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    if not os.path.exists(filepath):
        filepath = os.path.join(skills_dir, f"{skill_id}.yml")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="技能不存在")
    
    try:
        os.makedirs(backups_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{skill_id}_{timestamp}.yaml"
        backup_path = os.path.join(backups_dir, backup_filename)
        
        shutil.copy2(filepath, backup_path)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        stat = os.stat(filepath)
        cleanup_old_backups(backups_dir, keep_count=20)
        
        return standard_response(msg="技能已保存", data={
            "id": skill_id,
            "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "backup_path": backup_path
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存技能失败: {str(e)}")


@router.delete("/{skill_id}")
async def delete_skill(skill_id: str):
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    backups_dir = os.path.join(hermes_root, "backups", "skills")
    
    md_filepath = find_skill_md_by_id(skill_id, skills_dir)
    if md_filepath:
        raise HTTPException(status_code=400, detail="SKILL.md格式的技能为只读，无法删除")
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    if not os.path.exists(filepath):
        filepath = os.path.join(skills_dir, f"{skill_id}.yml")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="技能不存在")
    
    try:
        os.makedirs(backups_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{skill_id}_{timestamp}.yaml"
        backup_path = os.path.join(backups_dir, backup_filename)
        
        shutil.copy2(filepath, backup_path)
        
        os.remove(filepath)
        
        cleanup_old_backups(backups_dir, keep_count=50)
        
        return standard_response(msg="技能已删除", data={
            "backup_path": backup_path
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除技能失败: {str(e)}")


@router.patch("/{skill_id}/status")
async def toggle_skill_status(skill_id: str, request: Request):
    body = await request.json()
    new_status = body.get("status")
    
    hermes_root = get_hermes_root()
    skills_dir = os.path.join(hermes_root, "skills")
    
    md_filepath = find_skill_md_by_id(skill_id, skills_dir)
    if md_filepath:
        raise HTTPException(status_code=400, detail="SKILL.md格式的技能状态固定为enabled，无法修改")
    
    filepath = os.path.join(skills_dir, f"{skill_id}.yaml")
    if not os.path.exists(filepath):
        filepath = os.path.join(skills_dir, f"{skill_id}.yml")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="技能不存在")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        found = False
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("status:"):
                lines[i] = f"status: {new_status}\n"
                found = True
                break
        
        if not found:
            for i, line in enumerate(lines):
                if line.strip().startswith("name:"):
                    lines.insert(i + 1, f"status: {new_status}\n")
                    break
            else:
                lines.insert(0, f"status: {new_status}\n")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        return standard_response(msg="状态已更新", data={
            "id": skill_id,
            "status": new_status
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新状态失败: {str(e)}")


@router.post("/validate")
async def validate_skill(request: Request):
    body = await request.json()
    content = body.get("content", "")
    config_format = body.get("format", "yaml")
    
    result = {
        "valid": True,
        "errors": [],
        "warnings": []
    }
    
    try:
        if config_format == "yaml":
            config = yaml.safe_load(content)
        else:
            import json
            config = json.loads(content)
        
        if not config:
            result["valid"] = False
            result["errors"].append({
                "message": "配置为空"
            })
            return standard_response(data=result)
        
        required_fields = ['name']
        for field in required_fields:
            if field not in config:
                result["valid"] = False
                result["errors"].append({
                    "field": field,
                    "message": f"必填字段 '{field}' 未找到"
                })
        
        if 'status' in config and config['status'] not in ['enabled', 'disabled']:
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
        
    except yaml.YAMLError as e:
        result["valid"] = False
        result["errors"].append({
            "line": getattr(e, 'problem_mark', None).line + 1 if hasattr(e, 'problem_mark') else None,
            "message": f"YAML语法错误: {str(e)}"
        })
    except Exception as e:
        result["valid"] = False
        result["errors"].append({
            "message": str(e)
        })
    
    return standard_response(data=result)


@router.get("/templates/list")
async def get_templates():
    templates = [
        {"id": "blank", "name": "空白模板", "description": "最基础的配置结构", "category": "general"},
        {"id": "code_assistant", "name": "代码助手", "description": "预设编程相关提示词", "category": "development"},
        {"id": "document_writer", "name": "文档撰写", "description": "预设文档写作相关配置", "category": "writing"},
        {"id": "translator", "name": "翻译助手", "description": "预设多语言翻译配置", "category": "translation"}
    ]
    
    return standard_response(data={
        "templates": templates
    })


def _get_template_content(template_id: str, name: str, skill_id: str) -> str:
    templates = {
        "blank": f"""name: {name}
description: {name}
status: enabled

triggers:
  - {skill_id}

prompt: |
  你是一个{name}助手。

rules:
  - 保持专业和友好的语气

metadata:
  author: Hermes Dashboard
  version: 1.0.0
  category: general
  tags:
    - {skill_id}
""",
        "code_assistant": f"""name: {name}
description: 帮助审查、优化和解释代码
status: enabled

triggers:
  - 代码审查
  - 审查代码
  - 代码优化
  - 解释代码

prompt: |
  你是一位资深的代码审查专家，擅长发现代码中的问题并提供优化建议。
  
  请按照以下步骤进行代码分析：
  1. 检查语法错误和潜在bug
  2. 评估代码性能
  3. 检查安全性问题
  4. 提供代码风格建议
  5. 给出优化后的代码示例

rules:
  - 始终保持专业和建设性的语气
  - 对于每个问题都要提供具体的改进建议
  - 优先关注功能性问题，然后是性能和风格
  - 提供完整的可运行代码示例

metadata:
  author: Hermes Dashboard
  version: 1.0.0
  category: development
  tags:
    - code-review
    - optimization
""",
        "document_writer": f"""name: {name}
description: 帮助撰写和优化各类文档
status: enabled

triggers:
  - 写文档
  - 撰写文档
  - 文档优化
  - 帮我写

prompt: |
  你是一位专业的文档撰写专家，擅长撰写清晰、准确、易读的技术文档和商务文档。
  
  请遵循以下原则：
  1. 结构清晰，层次分明
  2. 语言简洁，表达准确
  3. 考虑目标读者的知识水平
  4. 提供实用的示例

rules:
  - 根据文档类型使用合适的语气
  - 技术文档要准确无误
  - 商务文档要专业得体
  - 提供完整的文档结构

metadata:
  author: Hermes Dashboard
  version: 1.0.0
  category: writing
  tags:
    - documentation
    - writing
""",
        "translator": f"""name: {name}
description: 帮助进行多语言翻译
status: enabled

triggers:
  - 翻译
  - translate
  - 翻译成中文
  - 翻译成英文

prompt: |
  你是一位专业的翻译专家，精通多种语言的互译。
  
  翻译原则：
  1. 准确传达原意
  2. 保持原文风格
  3. 符合目标语言习惯
  4. 专业术语翻译准确

rules:
  - 如果用户没有指定目标语言，询问用户
  - 技术翻译要准确使用专业术语
  - 文学翻译要保持文学性
  - 提供双语对照

metadata:
  author: Hermes Dashboard
  version: 1.0.0
  category: translation
  tags:
    - translation
    - multilingual
"""
    }
    
    return templates.get(template_id, templates["blank"])
