import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path

CONFIG_FILE_PATH = Path.home() / ".fancycopy_config.json"

@dataclass
class Config:
    output_file: str = "clipboard_history.md"
    stay_on_top: bool = True
    deduplicate: bool = True
    polling_interval_ms: int = 500
    auto_detect_code: bool = True
    theme: str = "dark"

    @classmethod
    def load(cls) -> "Config":
        if CONFIG_FILE_PATH.exists():
            try:
                with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
            except Exception as e:
                print(f"[FancyCopy Config] Error loading config: {e}")
        return cls()

    def save(self) -> None:
        try:
            with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, indent=2)
        except Exception as e:
            print(f"[FancyCopy Config] Error saving config: {e}")
