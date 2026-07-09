"""Config Settings Module
========================
Loads and manages configuration from YAML file.
"""

import yaml
import os
from typing import Dict, Any, List


class Settings:
    """Application settings loaded from config.yaml."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """Load configuration from YAML file."""
        config_path = "config.yaml"
        
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value by dot-notation key."""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value

    @property
    def app_name(self) -> str:
        return self.get('app.name', 'AgenticAI')

    @property
    def app_version(self) -> str:
        return self.get('app.version', '1.0.0')

    @property
    def debug(self) -> bool:
        return self.get('app.debug', False)

    @property
    def llm_model(self) -> str:
        return self.get('llm.model', 'gemini-2.5-flash')

    @property
    def llm_temperature(self) -> float:
        return self.get('llm.temperature', 0.7)

    @property
    def memory_type(self) -> str:
        return self.get('memory.type', 'sqlite')

    @property
    def db_path(self) -> str:
        return self.get('memory.db_path', 'data/conversations.db')

    @property
    def enabled_tools(self) -> List[str]:
        return self.get('tools.enabled', [])

    @property
    def log_level(self) -> str:
        return self.get('logging.level', 'INFO')

    @property
    def log_directory(self) -> str:
        return self.get('logging.directory', 'logs')

    @property
    def max_file_size(self) -> int:
        return self.get('security.max_file_size', 1000000)

    def reload(self):
        """Reload configuration from file."""
        self._load_config()
        print(f"[Settings] Configuration reloaded from config.yaml")


# Global settings instance
settings = Settings()