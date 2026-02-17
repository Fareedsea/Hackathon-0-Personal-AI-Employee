"""Configuration system for AI Employee."""

import os
from pathlib import Path
from dotenv import load_dotenv


class Config:
    """Load and validate environment configuration."""

    def __init__(self):
        """Load .env file and initialize configuration."""
        # Load .env from project root
        env_path = Path(__file__).parent.parent.parent / ".env"
        load_dotenv(env_path)

        # Load required configuration
        self.vault_path = os.getenv("OBSIDIAN_VAULT_PATH", "./AI_Employee")
        self.watcher_type = os.getenv("WATCHER_TYPE", "filesystem")
        self.watch_directory = os.getenv("WATCH_DIRECTORY", "./watch_folder")
        self.gmail_credentials_file = os.getenv("GMAIL_CREDENTIALS_FILE", "client_secret.json")
        self.gmail_refresh_token = os.getenv("GMAIL_REFRESH_TOKEN", "")
        self.watcher_poll_interval = int(os.getenv("WATCHER_POLL_INTERVAL", "300"))
        self.dry_run = os.getenv("DRY_RUN", "false").lower() == "true"
        self.dev_mode = os.getenv("DEV_MODE", "false").lower() == "true"
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        # Validate configuration
        self._validate()

    def _validate(self):
        """Validate configuration values."""
        # Validate vault path exists
        vault_path = Path(self.vault_path)
        if not vault_path.exists():
            raise ValueError(f"Vault path does not exist: {self.vault_path}")

        # Validate watcher type
        if self.watcher_type not in ("gmail", "filesystem"):
            raise ValueError(f"Invalid WATCHER_TYPE: {self.watcher_type}. Must be 'gmail' or 'filesystem'")

        # Validate poll interval
        if not (60 <= self.watcher_poll_interval <= 300):
            raise ValueError(f"WATCHER_POLL_INTERVAL must be between 60 and 300 seconds")

        # Validate filesystem watcher setup
        if self.watcher_type == "filesystem":
            watch_dir = Path(self.watch_directory)
            if not watch_dir.exists():
                watch_dir.mkdir(parents=True, exist_ok=True)

        # Validate Gmail watcher setup
        if self.watcher_type == "gmail":
            if not Path(self.gmail_credentials_file).exists():
                raise ValueError(f"Gmail credentials file not found: {self.gmail_credentials_file}")

    def __repr__(self):
        """String representation of config."""
        return f"Config(vault={self.vault_path}, watcher={self.watcher_type}, interval={self.watcher_poll_interval}s)"


# Global config instance
config = None


def get_config():
    """Get or create global config instance."""
    global config
    if config is None:
        config = Config()
    return config
