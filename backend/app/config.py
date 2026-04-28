import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "Hermes Dashboard"
    VERSION: str = "1.0.0"
    HOST: str = "127.0.0.1"
    PORT: int = 8080
    DEBUG: bool = True
    
    HERMES_ROOT: str = os.path.expanduser("~/.hermes")
    
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


def get_hermes_root() -> str:
    return settings.HERMES_ROOT


def ensure_hermes_dirs():
    hermes_root = get_hermes_root()
    dirs = [
        hermes_root,
        os.path.join(hermes_root, "sessions"),
        os.path.join(hermes_root, "skills"),
        os.path.join(hermes_root, "logs"),
        os.path.join(hermes_root, "backups"),
        os.path.join(hermes_root, "backups", "sessions"),
        os.path.join(hermes_root, "backups", "skills"),
        os.path.join(hermes_root, "backups", "configs"),
        os.path.join(hermes_root, "backups", "full"),
    ]
    
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    
    config_file = os.path.join(hermes_root, "config.yaml")
    if not os.path.exists(config_file):
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write("""# Hermes 主配置文件
version: "1.0"

models:
  default: "gpt-4"
  list:
    - name: "gpt-3.5-turbo"
      provider: "openai"
    - name: "gpt-4"
      provider: "openai"
    - name: "claude-3-opus"
      provider: "anthropic"

skills:
  enabled: true
  auto_load: true

logs:
  level: "INFO"
  max_size: "10MB"
  backup_count: 7
""")
