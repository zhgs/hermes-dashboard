from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class Message(BaseModel):
    role: str
    content: str
    timestamp: str
    model: Optional[str] = None


class Session(BaseModel):
    id: str
    title: str = "无标题会话"
    created_at: str
    updated_at: str
    model: str = "unknown"
    skills: List[str] = []
    skill_names: List[str] = []
    turn_count: int = 0
    messages: List[Message] = []


class SkillConfig(BaseModel):
    name: str
    description: str = ""
    triggers: Optional[List[str]] = None
    prompt: Optional[str] = None
    rules: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class Skill(BaseModel):
    id: str
    name: str
    description: str = ""
    status: str = "enabled"
    triggers: List[str] = []
    prompt: str = ""
    rules: List[str] = []
    metadata: Dict[str, Any] = {}
    raw_content: str = ""
    created_at: str
    updated_at: str


class ConfigFile(BaseModel):
    filename: str
    path: str
    type: str
    size: int
    size_human: str
    modified_at: str
    is_main: bool = False
    content: Optional[str] = None
    backup_count: int = 0


class DirectoryStats(BaseModel):
    name: str
    size: int
    size_human: str
    percent: float


class SystemInfo(BaseModel):
    hermes_root: str
    total_size: int
    total_size_human: str
    directories: List[DirectoryStats]
    config_count: int
    dashboard_version: str


class DashboardStats(BaseModel):
    session_count: int
    skill_count: int
    enabled_skill_count: int
    log_count: int
    recent_session_count: int


class StorageStats(BaseModel):
    total_size: int
    total_size_human: str
    disk_free: int
    disk_free_human: str
    disk_used_percent: float
    subdirs: List[DirectoryStats]


class ValidationResult(BaseModel):
    valid: bool
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []


class BackupItem(BaseModel):
    id: str
    filename: str
    path: str
    size: int
    size_human: str
    created_at: str


class LogLine(BaseModel):
    line_number: int
    timestamp: str
    level: str
    message: str


class LogFile(BaseModel):
    filename: str
    size: int
    size_human: str
    modified_at: str
    error_count: int = 0
    warn_count: int = 0
