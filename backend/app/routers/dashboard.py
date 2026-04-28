import os
import re
import shutil
import yaml
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from ..config import get_hermes_root, ensure_hermes_dirs
from ..utils import (
    standard_response, format_size, get_directory_size,
    create_backup, cleanup_old_backups, extract_session_title
)

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


def parse_yaml_front_matter(content: str) -> Dict[str, Any]:
    """
    解析 Markdown 文件中的 YAML Front Matter
    返回: front_matter_dict
    """
    front_matter = {}
    
    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.match(pattern, content, re.DOTALL)
    
    if match:
        yaml_content = match.group(1)
        try:
            front_matter = yaml.safe_load(yaml_content) or {}
        except yaml.YAMLError:
            front_matter = {}
    
    return front_matter


def find_skill_md_files(skills_dir: str) -> List[Dict[str, Any]]:
    """
    递归查找 skills 目录下所有的 SKILL.md 文件
    返回: [{skill_id, category, filepath}, ...]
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


def get_all_skills(skills_dir: str) -> List[Dict[str, Any]]:
    """
    获取所有技能（同时支持 SKILL.md 和 YAML 格式）
    返回: [{id, name, status, updated_at, category, source_type}, ...]
    """
    skills = []
    seen_ids = set()
    
    if not os.path.exists(skills_dir):
        return skills
    
    skill_md_files = find_skill_md_files(skills_dir)
    for skill_info in skill_md_files:
        skill_id = skill_info["skill_id"]
        if skill_id in seen_ids:
            continue
        
        try:
            stat = os.stat(skill_info["filepath"])
            with open(skill_info["filepath"], 'r', encoding='utf-8') as f:
                raw_content = f.read()
            
            front_matter = parse_yaml_front_matter(raw_content)
            
            skills.append({
                "id": skill_id,
                "name": front_matter.get("name", skill_id),
                "status": "enabled",
                "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "category": skill_info["category"],
                "source_type": "skill_md",
                "filepath": skill_info["filepath"]
            })
            seen_ids.add(skill_id)
        except:
            continue
    
    for filename in os.listdir(skills_dir):
        if filename.endswith((".yaml", ".yml")):
            skill_id = os.path.splitext(filename)[0]
            if skill_id in seen_ids:
                continue
            
            filepath = os.path.join(skills_dir, filename)
            try:
                stat = os.stat(filepath)
                with open(filepath, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f) or {}
                
                skills.append({
                    "id": skill_id,
                    "name": config.get("name", skill_id),
                    "status": config.get("status", "enabled"),
                    "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "category": config.get("metadata", {}).get("category", "general"),
                    "source_type": "yaml",
                    "filepath": filepath
                })
                seen_ids.add(skill_id)
            except:
                continue
    
    return skills


@router.get("/stats")
async def get_dashboard_stats():
    hermes_root = get_hermes_root()
    ensure_hermes_dirs()
    
    sessions_dir = os.path.join(hermes_root, "sessions")
    skills_dir = os.path.join(hermes_root, "skills")
    logs_dir = os.path.join(hermes_root, "logs")
    
    session_count = 0
    enabled_skill_count = 0
    log_count = 0
    
    if os.path.exists(sessions_dir):
        session_count = len([f for f in os.listdir(sessions_dir) if f.endswith(".json")])
    
    skills = get_all_skills(skills_dir)
    skill_count = len(skills)
    enabled_skill_count = len([s for s in skills if s.get("status") == "enabled"])
    
    if os.path.exists(logs_dir):
        log_count = len([f for f in os.listdir(logs_dir) if f.endswith(".log")])
    
    recent_session_count = session_count
    
    return standard_response(data={
        "session_count": session_count,
        "skill_count": skill_count,
        "enabled_skill_count": enabled_skill_count,
        "log_count": log_count,
        "recent_session_count": recent_session_count
    })


@router.get("/storage")
async def get_storage_stats():
    hermes_root = get_hermes_root()
    
    total_size = get_directory_size(hermes_root)
    
    subdirs = {}
    for dir_name in ["sessions", "skills", "logs"]:
        dir_path = os.path.join(hermes_root, dir_name)
        subdirs[dir_name] = get_directory_size(dir_path)
    
    disk_usage = shutil.disk_usage(hermes_root)
    
    subdirs_list = []
    for name, size in subdirs.items():
        subdirs_list.append({
            "name": name,
            "size": size,
            "size_human": format_size(size),
            "percent": round((size / total_size) * 100, 1) if total_size > 0 else 0
        })
    
    return standard_response(data={
        "total_size": total_size,
        "total_size_human": format_size(total_size),
        "disk_free": disk_usage.free,
        "disk_free_human": format_size(disk_usage.free),
        "disk_used_percent": round((disk_usage.used / disk_usage.total) * 100, 1),
        "subdirs": subdirs_list
    })


@router.get("/recent")
async def get_recent_activities(
    session_limit: int = Query(5, ge=1, le=20),
    skill_limit: int = Query(3, ge=1, le=10)
):
    hermes_root = get_hermes_root()
    
    recent_sessions = []
    sessions_dir = os.path.join(hermes_root, "sessions")
    
    if os.path.exists(sessions_dir):
        sessions = []
        for filename in os.listdir(sessions_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(sessions_dir, filename)
                stat = os.stat(filepath)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    sessions.append({
                        "id": data.get("id", filename[:-5]),
                        "title": data.get("title") or extract_session_title(data.get("messages", [])),
                        "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "turn_count": len(data.get("messages", [])) // 2
                    })
                except:
                    continue
        
        sessions.sort(key=lambda x: x["updated_at"], reverse=True)
        recent_sessions = sessions[:session_limit]
    
    skills_dir = os.path.join(hermes_root, "skills")
    skills = get_all_skills(skills_dir)
    skills.sort(key=lambda x: x["updated_at"], reverse=True)
    recent_skills = skills[:skill_limit]
    
    return standard_response(data={
        "recent_sessions": recent_sessions,
        "recent_skills": recent_skills
    })


@router.get("/info")
async def get_system_info():
    hermes_root = get_hermes_root()
    
    total_size = get_directory_size(hermes_root)
    
    directories = []
    for dir_name in ["sessions", "skills", "logs"]:
        dir_path = os.path.join(hermes_root, dir_name)
        size = get_directory_size(dir_path)
        directories.append({
            "name": dir_name,
            "size": size,
            "size_human": format_size(size),
            "percent": round((size / total_size) * 100, 1) if total_size > 0 else 0
        })
    
    config_count = 0
    for filename in os.listdir(hermes_root):
        if filename.endswith((".yaml", ".yml", ".json")):
            config_count += 1
    
    return standard_response(data={
        "hermes_root": hermes_root,
        "total_size": total_size,
        "total_size_human": format_size(total_size),
        "directories": directories,
        "config_count": config_count,
        "dashboard_version": "1.0.0"
    })
