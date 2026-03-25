"""
Configuration module using envyaml for loading environment variables from YAML.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from envyaml import EnvYAML

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent


# Configuration class to handle envyaml loading
class Config:
    """Configuration manager using envyaml for YAML-based environment configuration."""

    _instance: Config | None = None
    _config: EnvYAML | None = None

    def __new__(cls) -> Config:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._load_config()

    def _load_config(self) -> None:
        """Load configuration from env.yaml file."""
        config_path = PROJECT_ROOT / "env.yaml"

        if not config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}. "
                "Please create env.yaml based on env.yaml.example"
            )

        try:
            self._config = EnvYAML(str(config_path))
        except Exception as e:
            raise RuntimeError(f"Failed to load configuration from {config_path}: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key: Configuration key in dot notation (e.g., 'mongodb.url')
            default: Default value if key is not found

        Returns:
            Configuration value or default
        """
        if self._config is None:
            raise RuntimeError("Configuration not loaded")

        try:
            keys = key.split(".")
            value = self._config

            for k in keys:
                value = value[k]

            return value
        except (KeyError, TypeError):
            return default

    def get_dict(self, key: str, default: Dict | None = None) -> Dict[str, Any]:
        """
        Get configuration section as dictionary.

        Args:
            key: Configuration section key
            default: Default dictionary if key is not found

        Returns:
            Configuration section as dictionary
        """
        result = self.get(key, default or {})
        return result if isinstance(result, dict) else (default or {})

    # Database configuration
    @property
    def mongodb_url(self) -> str:
        return self.get("mongodb.url", "mongodb://localhost:27017")

    @property
    def database_name(self) -> str:
        return self.get("mongodb.db_name", "meey_agents")

    @property
    def user_collection(self) -> str:
        return self.get("mongodb.user_collection", "users")

    @property
    def message_collection(self) -> str:
        return self.get("mongodb.message_collection", "messages")

    @property
    def thread_collection(self) -> str:
        return self.get("mongodb.thread_collection", "threads")

    # Redis configuration
    @property
    def redis_url(self) -> str:
        return self.get("redis.url", "redis://localhost:6379/0")

    # Authentication configuration
    @property
    def secret_key(self) -> str:
        return self.get("auth.secret_key", "your-secret-key-here")

    @property
    def access_token_expire_hours(self) -> int:
        return self.get("auth.access_token_expire_hours", 24)

    @property
    def algorithm(self) -> str:
        return self.get("auth.algorithm", "HS256")

    # Token limit configuration
    @property
    def user_daily_limit(self) -> int:
        """Get daily token limit per user."""
        return self.get("rate_limit.user_daily_limit", 1000000)

    @property
    def global_daily_limit(self) -> int:
        """Get daily token limit for all users."""
        return self.get("rate_limit.global_daily_limit", 3000000)

    @property
    def rate_limit_timezone(self) -> str:
        """Get timezone for rate limit daily reset."""
        return self.get("rate_limit.timezone", "Asia/Ho_Chi_Minh")

    # Rate limiting configuration (requests per minute)
    @property
    def rate_limit_requests_per_minute(self) -> int:
        """Get max requests per minute per user."""
        return self.get("rate_limiting.requests_per_minute", 3)

    @property
    def rate_limit_suspension_duration_minutes(self) -> int:
        """Get suspension duration in minutes when limit exceeded."""
        return self.get("rate_limiting.suspension_duration_minutes", 10)

    @property
    def rate_limit_window_seconds(self) -> int:
        """Get sliding window size in seconds."""
        return self.get("rate_limiting.window_seconds", 60)

    # LLM configuration
    @property
    def openai_api_key(self) -> str | None:
        return self.get("llm.openai.api_key")

    @property
    def ollama_base_url(self) -> str:
        return self.get("llm.ollama.base_url", "http://localhost:11434")

    @property
    def llm_model(self) -> str:
        return self.get("llm.ollama.model", "qwen3:4b")

    @property
    def llm_temperature(self) -> float:
        return self.get("llm.temperature", 0.7)

    @property
    def llm_top_p(self) -> float:
        return self.get("llm.top_p", 0.8)

    @property
    def llm_top_k(self) -> int:
        return self.get("llm.top_k", 20)

    @property
    def llm_min_p(self) -> float:
        return self.get("llm.min_p", 0.0)

    @property
    def llm_reasoning_effort(self) -> str:
        return self.get("llm.reasoning_effort", "low")

    # MCP configuration
    @property
    def firecrawl_api_key(self) -> str | None:
        return self.get("mcp.firecrawl_api_key")

    @property
    def firecrawl_mcp_url(self) -> str:
        return self.get(
            "mcp.firecrawl_mcp_url", "https://mcp.firecrawl.dev/{FIRECRAWL_API_KEY}/sse"
        )

    # Perplexity configuration
    @property
    def perplexity_api_key(self) -> str | None:
        return self.get("perplexity.api_key")

    # Application configuration
    @property
    def debug(self) -> bool:
        return self.get("app.debug", False)

    @property
    def log_level(self) -> str:
        return self.get("app.log_level", "INFO")

    @property
    def cors_origins(self) -> list:
        return self.get("app.cors_origins", ["*"])


# Global configuration instance
config = Config()
