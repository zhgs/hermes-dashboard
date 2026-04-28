import os
import shutil
import yaml
import json
import re
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request

from ..config import get_hermes_root, ensure_hermes_dirs
from ..utils import (
    standard_response, format_size, create_backup, 
    cleanup_old_backups, get_directory_size
)

router = APIRouter(prefix="/api/v1/configs", tags=["configs"])

EXCLUDE_DIRS = ['sessions', 'skills', 'logs', 'backups', '.git']


@router.get("")
async def get_configs(
    type: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None)
):
    hermes_root = get_hermes_root()
    ensure_hermes_dirs()
    
    config_files = []
    
    for root, dirs, files in os.walk(hermes_root):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]
        
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            
            if ext not in ['.yaml', '.yml', '.json']:
                continue
            
            if filename.startswith('.'):
                continue
            
            if type:
                if type == 'yaml' and ext not in ['.yaml', '.yml']:
                    continue
                if type == 'json' and ext != '.json':
                    continue
            
            if keyword:
                if keyword.lower() not in filename.lower():
                    continue
            
            filepath = os.path.join(root, filename)
            stat = os.stat(filepath)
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
    
    config_files.sort(key=lambda x: (not x["is_main"], x["modified_at"]), reverse=True)
    
    return standard_response(data={
        "total": len(config_files),
        "items": config_files
    })


@router.get("/{filename:path}")
async def get_config(filename: str):
    hermes_root = get_hermes_root()
    
    filepath = os.path.join(hermes_root, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="配置文件不存在")
    
    ext = os.path.splitext(filename)[1].lower()
    
    if ext not in ['.yaml', '.yml', '.json']:
        raise HTTPException(status_code=400, detail="不支持的文件类型")
    
    try:
        stat = os.stat(filepath)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        backup_count = 0
        backup_dir = os.path.join(
            hermes_root, "backups", "configs", 
            os.path.splitext(os.path.basename(filename))[0]
        )
        if os.path.exists(backup_dir):
            backup_count = len([f for f in os.listdir(backup_dir) if os.path.isfile(os.path.join(backup_dir, f))])
        
        return standard_response(data={
            "filename": os.path.basename(filename),
            "path": filename,
            "type": "yaml" if ext in ['.yaml', '.yml'] else "json",
            "size": stat.st_size,
            "size_human": format_size(stat.st_size),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "is_main": os.path.basename(filename) == "config.yaml" and filename == "config.yaml",
            "content": content,
            "backup_count": backup_count
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取配置文件失败: {str(e)}")


@router.put("/{filename:path}")
async def update_config(filename: str, request: Request):
    body = await request.json()
    content = body.get("content", "")
    create_backup_flag = body.get("create_backup", True)
    
    hermes_root = get_hermes_root()
    filepath = os.path.join(hermes_root, filename)
    backups_dir = os.path.join(
        hermes_root, "backups", "configs", 
        os.path.splitext(os.path.basename(filename))[0]
    )
    
    backup_path = ""
    
    if create_backup_flag and os.path.exists(filepath):
        try:
            os.makedirs(backups_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ext = os.path.splitext(filename)[1]
            backup_filename = f"{os.path.splitext(os.path.basename(filename))[0]}_{timestamp}{ext}"
            backup_path = os.path.join(backups_dir, backup_filename)
            
            shutil.copy2(filepath, backup_path)
            
            cleanup_old_backups(backups_dir, keep_count=20)
        except Exception as e:
            pass
    
    try:
        dir_path = os.path.dirname(filepath)
        os.makedirs(dir_path, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        stat = os.stat(filepath)
        
        return standard_response(msg="配置已保存", data={
            "filename": os.path.basename(filename),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "backup_path": backup_path
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存配置文件失败: {str(e)}")


@router.post("/{filename:path}/validate")
async def validate_config(filename: str, request: Request):
    body = await request.json()
    content = body.get("content", "")
    config_type = body.get("type", "yaml")
    
    result = {
        "valid": True,
        "errors": [],
        "warnings": []
    }
    
    try:
        if config_type in ["yaml", "yml"]:
            config = yaml.safe_load(content)
        else:
            config = json.loads(content)
        
        if not config:
            result["warnings"].append({
                "message": "配置为空"
            })
        
    except yaml.YAMLError as e:
        result["valid"] = False
        line = getattr(e, 'problem_mark', None).line + 1 if hasattr(e, 'problem_mark') and e.problem_mark else None
        column = getattr(e, 'problem_mark', None).column + 1 if hasattr(e, 'problem_mark') and e.problem_mark else None
        result["errors"].append({
            "line": line,
            "column": column,
            "message": f"YAML语法错误: {str(e)}",
            "severity": "error"
        })
    except json.JSONDecodeError as e:
        result["valid"] = False
        result["errors"].append({
            "line": e.lineno,
            "column": e.colno,
            "message": e.msg,
            "severity": "error"
        })
    except Exception as e:
        result["valid"] = False
        result["errors"].append({
            "message": str(e),
            "severity": "error"
        })
    
    return standard_response(data=result)


@router.post("/{filename:path}/format")
async def format_config(filename: str, request: Request):
    body = await request.json()
    content = body.get("content", "")
    config_type = body.get("type", "yaml")
    sort_keys = body.get("sort_keys", False)
    
    try:
        if config_type in ["yaml", "yml"]:
            config = yaml.safe_load(content)
            formatted_content = yaml.dump(
                config, 
                default_flow_style=False, 
                allow_unicode=True,
                sort_keys=sort_keys,
                indent=2
            )
        else:
            config = json.loads(content)
            formatted_content = json.dumps(
                config, 
                ensure_ascii=False, 
                indent=2,
                sort_keys=sort_keys
            )
        
        return standard_response(data={
            "formatted": formatted_content
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"格式化失败: {str(e)}")


@router.get("/{filename:path}/backups")
async def get_config_backups(filename: str):
    hermes_root = get_hermes_root()
    
    backup_dir = os.path.join(
        hermes_root, "backups", "configs", 
        os.path.splitext(os.path.basename(filename))[0]
    )
    
    backups = []
    
    if os.path.exists(backup_dir):
        for backup_filename in os.listdir(backup_dir):
            backup_filepath = os.path.join(backup_dir, backup_filename)
            
            if os.path.isfile(backup_filepath):
                stat = os.stat(backup_filepath)
                
                backups.append({
                    "id": os.path.splitext(backup_filename)[0],
                    "filename": backup_filename,
                    "path": backup_filepath,
                    "size": stat.st_size,
                    "size_human": format_size(stat.st_size),
                    "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
    
    backups.sort(key=lambda x: x["created_at"], reverse=True)
    
    return standard_response(data={
        "filename": os.path.basename(filename),
        "total": len(backups),
        "backups": backups
    })


@router.get("/{filename:path}/backups/{backup_id}")
async def get_config_backup(filename: str, backup_id: str):
    hermes_root = get_hermes_root()
    
    backup_dir = os.path.join(
        hermes_root, "backups", "configs", 
        os.path.splitext(os.path.basename(filename))[0]
    )
    
    backup_filepath = None
    for f in os.listdir(backup_dir):
        if f.startswith(backup_id):
            backup_filepath = os.path.join(backup_dir, f)
            break
    
    if not backup_filepath or not os.path.exists(backup_filepath):
        raise HTTPException(status_code=404, detail="备份不存在")
    
    try:
        with open(backup_filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        stat = os.stat(backup_filepath)
        
        return standard_response(data={
            "id": backup_id,
            "filename": os.path.basename(backup_filepath),
            "content": content,
            "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取备份失败: {str(e)}")


@router.post("/{filename:path}/backups/{backup_id}/restore")
async def restore_config_backup(filename: str, backup_id: str):
    hermes_root = get_hermes_root()
    filepath = os.path.join(hermes_root, filename)
    
    backup_dir = os.path.join(
        hermes_root, "backups", "configs", 
        os.path.splitext(os.path.basename(filename))[0]
    )
    
    backup_filepath = None
    for f in os.listdir(backup_dir):
        if f.startswith(backup_id):
            backup_filepath = os.path.join(backup_dir, f)
            break
    
    if not backup_filepath or not os.path.exists(backup_filepath):
        raise HTTPException(status_code=404, detail="备份不存在")
    
    current_backup = ""
    if os.path.exists(filepath):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ext = os.path.splitext(filename)[1]
            current_backup_filename = f"{os.path.splitext(os.path.basename(filename))[0]}_{timestamp}{ext}"
            current_backup = os.path.join(backup_dir, current_backup_filename)
            
            shutil.copy2(filepath, current_backup)
        except Exception as e:
            pass
    
    try:
        shutil.copy2(backup_filepath, filepath)
        
        cleanup_old_backups(backup_dir, keep_count=20)
        
        return standard_response(msg="已还原到指定备份", data={
            "restored_from": os.path.basename(backup_filepath),
            "current_backup": current_backup
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"还原失败: {str(e)}")
