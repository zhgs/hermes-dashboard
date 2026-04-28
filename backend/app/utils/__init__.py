import os
import shutil
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

from ..config import get_hermes_root

logger = logging.getLogger(__name__)


def format_size(size_bytes: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def get_directory_size(path: str) -> int:
    total_size = 0
    if not os.path.exists(path):
        return 0
    
    for entry in os.scandir(path):
        if entry.is_file():
            total_size += entry.stat().st_size
        elif entry.is_dir():
            total_size += get_directory_size(entry.path)
    
    return total_size


def standard_response(code: int = 200, msg: str = "success", data: Any = None) -> Dict:
    return {
        "code": code,
        "msg": msg,
        "data": data
    }


def create_backup(source_path: str, backup_dir: str, prefix: str = "") -> Optional[str]:
    if not os.path.exists(source_path):
        return None
    
    os.makedirs(backup_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(source_path)
    name, ext = os.path.splitext(filename)
    
    if prefix:
        backup_filename = f"{prefix}_{name}_{timestamp}{ext}"
    else:
        backup_filename = f"{name}_{timestamp}{ext}"
    
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        if os.path.isdir(source_path):
            shutil.copytree(source_path, backup_path)
        else:
            shutil.copy2(source_path, backup_path)
        
        logger.info(f"Created backup: {backup_path}")
        return backup_path
    except Exception as e:
        logger.error(f"Failed to create backup: {e}")
        return None


def cleanup_old_backups(backup_dir: str, keep_count: int = 20):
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
    
    backups.sort(key=lambda x: x["mtime"])
    
    if len(backups) > keep_count:
        for backup in backups[:len(backups) - keep_count]:
            try:
                os.remove(backup["path"])
                logger.info(f"Removed old backup: {backup['path']}")
            except Exception as e:
                logger.warning(f"Failed to remove old backup: {e}")


def extract_session_title(messages: List[Dict]) -> str:
    if not messages:
        return "无标题会话"
    
    for msg in messages:
        if msg.get("role") == "user":
            content = msg.get("content", "")
            if content:
                return content[:50] + ("..." if len(content) > 50 else "")
    
    return "无标题会话"


def list_files_by_extension(directory: str, extensions: List[str]) -> List[str]:
    if not os.path.exists(directory):
        return []
    
    files = []
    for filename in os.listdir(directory):
        ext = os.path.splitext(filename)[1].lower()
        if ext in extensions:
            files.append(filename)
    
    return files


def safe_read_json(filepath: str, default: Any = None) -> Any:
    if not os.path.exists(filepath):
        return default
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to read JSON file {filepath}: {e}")
        return default


def safe_write_json(filepath: str, data: Any) -> bool:
    try:
        dir_path = os.path.dirname(filepath)
        os.makedirs(dir_path, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return True
    except Exception as e:
        logger.error(f"Failed to write JSON file {filepath}: {e}")
        return False
