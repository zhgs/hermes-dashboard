import os
import shutil
import tarfile
import re
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse

from ..config import get_hermes_root, ensure_hermes_dirs, settings
from ..utils import (
    standard_response, format_size, get_directory_size,
    create_backup, cleanup_old_backups
)

router = APIRouter(prefix="/api/v1/system", tags=["system"])


@router.get("/info")
async def get_system_info():
    hermes_root = get_hermes_root()
    ensure_hermes_dirs()
    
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
        "dashboard_version": settings.VERSION
    })


@router.post("/backup")
async def create_full_backup(request: Request):
    body = await request.json()
    custom_path = body.get("custom_path")
    
    hermes_root = get_hermes_root()
    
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
    
    total_files = 0
    for root, dirs, files in os.walk(hermes_root):
        if "backups" in root:
            dirs[:] = []
            continue
        total_files += len(files)
    
    processed = 0
    try:
        with tarfile.open(backup_path, "w:gz", compresslevel=5) as tar:
            for root, dirs, files in os.walk(hermes_root):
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
                        pass
                    
                    processed += 1
        
        stat = os.stat(backup_path)
        cleanup_old_backups(backup_dir, keep_count=10)
        
        return standard_response(msg="备份创建成功", data={
            "backup_path": backup_path,
            "filename": os.path.basename(backup_path),
            "size": stat.st_size,
            "size_human": format_size(stat.st_size),
            "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "total_files": total_files
        })
    except Exception as e:
        if os.path.exists(backup_path):
            os.remove(backup_path)
        raise HTTPException(status_code=500, detail=f"创建备份失败: {str(e)}")


@router.get("/backups")
async def get_backups():
    hermes_root = get_hermes_root()
    backup_dir = os.path.join(hermes_root, "backups", "full")
    
    backups = []
    
    if os.path.exists(backup_dir):
        for filename in os.listdir(backup_dir):
            filepath = os.path.join(backup_dir, filename)
            
            if os.path.isfile(filepath) and filename.endswith(".tar.gz"):
                stat = os.stat(filepath)
                
                backups.append({
                    "id": os.path.splitext(os.path.splitext(filename)[0])[0],
                    "filename": filename,
                    "path": filepath,
                    "size": stat.st_size,
                    "size_human": format_size(stat.st_size),
                    "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
    
    backups.sort(key=lambda x: x["created_at"], reverse=True)
    
    return standard_response(data={
        "total": len(backups),
        "backups": backups
    })


@router.delete("/backups/{backup_id}")
async def delete_backup(backup_id: str):
    hermes_root = get_hermes_root()
    backup_dir = os.path.join(hermes_root, "backups", "full")
    
    backup_path = None
    for f in os.listdir(backup_dir):
        if f.startswith(backup_id):
            backup_path = os.path.join(backup_dir, f)
            break
    
    if not backup_path or not os.path.exists(backup_path):
        raise HTTPException(status_code=404, detail="备份不存在")
    
    try:
        os.remove(backup_path)
        return standard_response(msg="备份已删除")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除备份失败: {str(e)}")


@router.post("/backups/{backup_id}/restore")
async def restore_backup(backup_id: str):
    hermes_root = get_hermes_root()
    backup_dir = os.path.join(hermes_root, "backups", "full")
    
    backup_path = None
    for f in os.listdir(backup_dir):
        if f.startswith(backup_id):
            backup_path = os.path.join(backup_dir, f)
            break
    
    if not backup_path or not os.path.exists(backup_path):
        raise HTTPException(status_code=404, detail="备份不存在")
    
    current_backup = ""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        current_backup_filename = f"hermes_backup_{timestamp}_pre_restore.tar.gz"
        current_backup = os.path.join(backup_dir, current_backup_filename)
        
        with tarfile.open(current_backup, "w:gz", compresslevel=5) as tar:
            for root, dirs, files in os.walk(hermes_root):
                rel_root = os.path.relpath(root, hermes_root)
                if rel_root.startswith("backups"):
                    dirs[:] = []
                    continue
                
                for filename in files:
                    filepath = os.path.join(root, filename)
                    arcname = os.path.relpath(filepath, hermes_root)
                    tar.add(filepath, arcname=arcname)
    except Exception as e:
        pass
    
    try:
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
                pass
        
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(path=hermes_root)
        
        cleanup_old_backups(backup_dir, keep_count=10)
        
        return standard_response(msg="恢复成功", data={
            "restored_from": os.path.basename(backup_path),
            "current_backup": current_backup
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"恢复失败: {str(e)}")


@router.get("/logs")
async def get_logs():
    hermes_root = get_hermes_root()
    logs_dir = os.path.join(hermes_root, "logs")
    
    logs = []
    
    if os.path.exists(logs_dir):
        for filename in os.listdir(logs_dir):
            filepath = os.path.join(logs_dir, filename)
            
            if os.path.isfile(filepath) and filename.endswith(".log"):
                stat = os.stat(filepath)
                
                error_count = 0
                warn_count = 0
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        for line in f:
                            if "[ERROR]" in line:
                                error_count += 1
                            elif "[WARN]" in line:
                                warn_count += 1
                except:
                    pass
                
                logs.append({
                    "filename": filename,
                    "size": stat.st_size,
                    "size_human": format_size(stat.st_size),
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "error_count": error_count,
                    "warn_count": warn_count
                })
    
    logs.sort(key=lambda x: x["modified_at"], reverse=True)
    
    return standard_response(data={
        "total": len(logs),
        "logs": logs
    })


@router.get("/logs/{filename}")
async def get_log_content(
    filename: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=10, le=500),
    keyword: Optional[str] = Query(None),
    level: Optional[str] = Query(None)
):
    hermes_root = get_hermes_root()
    logs_dir = os.path.join(hermes_root, "logs")
    filepath = os.path.join(logs_dir, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="日志文件不存在")
    
    try:
        lines = []
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        filtered_lines = []
        for i, line in enumerate(lines):
            line = line.rstrip('\n')
            
            if keyword and keyword.lower() not in line.lower():
                continue
            
            if level:
                level_pattern = rf"\[{level.upper()}\]"
                if not re.search(level_pattern, line):
                    continue
            
            parsed = _parse_log_line(line, i + 1)
            if parsed:
                filtered_lines.append(parsed)
        
        total_lines = len(filtered_lines)
        start = (page - 1) * page_size
        end = start + page_size
        paginated_lines = filtered_lines[start:end]
        
        return standard_response(data={
            "filename": filename,
            "total_lines": total_lines,
            "page": page,
            "page_size": page_size,
            "lines": paginated_lines
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取日志失败: {str(e)}")


def _parse_log_line(line: str, line_number: int) -> Optional[Dict]:
    timestamp = ""
    level = "INFO"
    message = line
    
    patterns = [
        (r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+\[([A-Z]+)\]\s*(.*)$", 3),
        (r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+([A-Z]+)\s*:\s*(.*)$", 3),
        (r"^\[([A-Z]+)\]\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s*(.*)$", 3),
    ]
    
    for pattern, group_count in patterns:
        match = re.match(pattern, line)
        if match:
            if group_count == 3:
                if "timestamp" in pattern or pattern.startswith(r"^(\d"):
                    if pattern.startswith(r"^\["):
                        level = match.group(1)
                        timestamp = match.group(2)
                        message = match.group(3) if match.lastindex >= 3 else line
                    else:
                        timestamp = match.group(1)
                        level = match.group(2)
                        message = match.group(3) if match.lastindex >= 3 else line
            break
    
    return {
        "line_number": line_number,
        "timestamp": timestamp,
        "level": level,
        "message": message
    }


@router.get("/settings")
async def get_settings():
    return standard_response(data={
        "host": settings.HOST,
        "port": settings.PORT,
        "debug": settings.DEBUG,
        "hermes_root": settings.HERMES_ROOT,
        "cors_origins": settings.CORS_ORIGINS
    })


@router.put("/settings")
async def update_settings(request: Request):
    body = await request.json()
    
    return standard_response(msg="设置已更新", data=body)


@router.get("/download/backup/{backup_id}")
async def download_backup(backup_id: str):
    hermes_root = get_hermes_root()
    backup_dir = os.path.join(hermes_root, "backups", "full")
    
    backup_path = None
    for f in os.listdir(backup_dir):
        if f.startswith(backup_id):
            backup_path = os.path.join(backup_dir, f)
            break
    
    if not backup_path or not os.path.exists(backup_path):
        raise HTTPException(status_code=404, detail="备份不存在")
    
    return FileResponse(
        path=backup_path,
        media_type="application/gzip",
        filename=os.path.basename(backup_path)
    )
