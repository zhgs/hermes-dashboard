import os
import json
import shutil
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, PlainTextResponse

from ..config import get_hermes_root, ensure_hermes_dirs
from ..utils import (
    standard_response, format_size, create_backup, 
    cleanup_old_backups, extract_session_title
)

router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@router.get("")
async def get_sessions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    start_time: Optional[str] = Query(None),
    end_time: Optional[str] = Query(None),
    skill_id: Optional[str] = Query(None),
    sort_by: str = Query("updated_at"),
    sort_order: str = Query("desc")
):
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    ensure_hermes_dirs()
    
    sessions = []
    
    if os.path.exists(sessions_dir):
        for filename in os.listdir(sessions_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(sessions_dir, filename)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    stat = os.stat(filepath)
                    
                    session_id = data.get("id", filename[:-5])
                    title = data.get("title") or extract_session_title(data.get("messages", []))
                    created_at = data.get("created_at", datetime.fromtimestamp(stat.st_birthtime).isoformat())
                    updated_at = datetime.fromtimestamp(stat.st_mtime).isoformat()
                    session_model = data.get("model", "unknown")
                    skills = data.get("skills", [])
                    messages = data.get("messages", [])
                    turn_count = len(messages) // 2
                    
                    if keyword:
                        keyword_lower = keyword.lower()
                        title_match = keyword_lower in title.lower()
                        content_match = any(keyword_lower in msg.get("content", "").lower() for msg in messages)
                        if not (title_match or content_match):
                            continue
                    
                    if model and session_model != model:
                        continue
                    
                    if skill_id and skill_id not in skills:
                        continue
                    
                    sessions.append({
                        "id": session_id,
                        "title": title,
                        "created_at": created_at,
                        "updated_at": updated_at,
                        "model": session_model,
                        "skills": skills,
                        "skill_names": skills,
                        "turn_count": turn_count
                    })
                    
                except Exception as e:
                    continue
    
    def get_sort_key(s):
        if sort_by == "created_at":
            return s["created_at"]
        elif sort_by == "turn_count":
            return s["turn_count"]
        else:
            return s["updated_at"]
    
    sessions.sort(key=get_sort_key, reverse=(sort_order == "desc"))
    
    total = len(sessions)
    start = (page - 1) * page_size
    end = start + page_size
    paginated_items = sessions[start:end]
    
    return standard_response(data={
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "items": paginated_items
    })


@router.get("/models")
async def get_used_models():
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    
    models = set()
    
    if os.path.exists(sessions_dir):
        for filename in os.listdir(sessions_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(sessions_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        model = data.get("model")
                        if model:
                            models.add(model)
                except:
                    continue
    
    return standard_response(data={
        "models": sorted(list(models))
    })


@router.post("/batch-delete")
async def batch_delete_sessions(request: Request):
    body = await request.json()
    session_ids = body.get("ids", [])
    
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    backups_dir = os.path.join(hermes_root, "backups", "sessions")
    
    os.makedirs(backups_dir, exist_ok=True)
    
    deleted_count = 0
    backup_paths = []
    
    for session_id in session_ids:
        filepath = os.path.join(sessions_dir, f"{session_id}.json")
        
        if os.path.exists(filepath):
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_filename = f"{session_id}_{timestamp}.json"
                backup_path = os.path.join(backups_dir, backup_filename)
                
                shutil.copy2(filepath, backup_path)
                os.remove(filepath)
                
                backup_paths.append(backup_path)
                deleted_count += 1
            except:
                continue
    
    cleanup_old_backups(backups_dir, keep_count=100)
    
    return standard_response(msg=f"已删除 {deleted_count} 个会话", data={
        "deleted_count": deleted_count,
        "backup_paths": backup_paths
    })


@router.get("/{session_id}/export")
async def export_session(
    session_id: str,
    format: str = Query("markdown", pattern="^(markdown|txt)$")
):
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    
    filepath = os.path.join(sessions_dir, f"{session_id}.json")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="会话不存在")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        title = data.get("title") or extract_session_title(data.get("messages", []))
        messages = data.get("messages", [])
        model = data.get("model", "unknown")
        created_at = data.get("created_at", "未知")
        
        if format == "markdown":
            content = _export_markdown(title, model, created_at, messages)
            media_type = "text/markdown"
            filename = f"{session_id}.md"
        else:
            content = _export_txt(title, model, created_at, messages)
            media_type = "text/plain"
            filename = f"{session_id}.txt"
        
        return PlainTextResponse(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出会话失败: {str(e)}")


@router.get("/{session_id}")
async def get_session(session_id: str):
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    
    filepath = os.path.join(sessions_dir, f"{session_id}.json")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="会话不存在")
    
    try:
        stat = os.stat(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        messages = data.get("messages", [])
        
        return standard_response(data={
            "id": session_id,
            "title": data.get("title") or extract_session_title(messages),
            "created_at": data.get("created_at", datetime.fromtimestamp(stat.st_birthtime).isoformat()),
            "updated_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "model": data.get("model", "unknown"),
            "skills": data.get("skills", []),
            "skill_names": data.get("skills", []),
            "turn_count": len(messages) // 2,
            "messages": messages
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取会话失败: {str(e)}")


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    hermes_root = get_hermes_root()
    sessions_dir = os.path.join(hermes_root, "sessions")
    backups_dir = os.path.join(hermes_root, "backups", "sessions")
    
    filepath = os.path.join(sessions_dir, f"{session_id}.json")
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="会话不存在")
    
    try:
        os.makedirs(backups_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{session_id}_{timestamp}.json"
        backup_path = os.path.join(backups_dir, backup_filename)
        
        shutil.copy2(filepath, backup_path)
        
        os.remove(filepath)
        
        cleanup_old_backups(backups_dir, keep_count=50)
        
        return standard_response(msg="会话已删除", data={
            "backup_path": backup_path
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除会话失败: {str(e)}")


def _export_markdown(title: str, model: str, created_at: str, messages: list) -> str:
    lines = []
    lines.append(f"# 会话标题：{title}")
    lines.append("")
    lines.append(f"**创建时间**: {created_at}")
    lines.append(f"**使用模型**: {model}")
    lines.append(f"**对话轮次**: {len(messages) // 2}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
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
            msg_model = assistant_msg.get("model", model)
            lines.append(f"**助手 ({msg_model})**:")
            lines.append("")
            lines.append(assistant_msg.get("content", ""))
            lines.append("")
        
        turn += 1
    
    return "\n".join(lines)


def _export_txt(title: str, model: str, created_at: str, messages: list) -> str:
    lines = []
    lines.append("=" * 40)
    lines.append(f"会话标题：{title}")
    lines.append(f"创建时间：{created_at}")
    lines.append(f"使用模型：{model}")
    lines.append(f"对话轮次：{len(messages) // 2}")
    lines.append("=" * 40)
    lines.append("")
    
    turn = 1
    for i in range(0, len(messages), 2):
        user_msg = messages[i] if i < len(messages) else None
        assistant_msg = messages[i + 1] if i + 1 < len(messages) else None
        
        if user_msg:
            lines.append(f"【第{turn}轮】")
            lines.append("")
            lines.append("用户:")
            lines.append(user_msg.get("content", ""))
            lines.append("")
            lines.append("-" * 40)
            lines.append("")
        
        if assistant_msg:
            msg_model = assistant_msg.get("model", model)
            lines.append(f"助手 ({msg_model}):")
            lines.append(assistant_msg.get("content", ""))
            lines.append("")
            lines.append("=" * 40)
            lines.append("")
        
        turn += 1
    
    return "\n".join(lines)
