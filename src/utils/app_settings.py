import json
from dataclasses import asdict, dataclass
from pathlib import Path


SETTINGS_FILE_NAME = "settings.json"


@dataclass
class AppSettings:
    """User preferences that persist between Mason Vault sessions."""

    theme: str = "Dark"
    auto_lock_minutes: int = 15
    clipboard_clear_seconds: int = 30
    window_geometry: str = ""

    @classmethod
    def load(cls, data_directory: Path) -> "AppSettings":
        settings_path = data_directory / SETTINGS_FILE_NAME

        if not settings_path.exists():
            return cls()

        try:
            data = json.loads(settings_path.read_text(encoding="utf-8"))
            return cls(
                theme=str(data.get("theme", "Dark")),
                auto_lock_minutes=int(data.get("auto_lock_minutes", 15)),
                clipboard_clear_seconds=int(data.get("clipboard_clear_seconds", 30)),
                window_geometry=str(data.get("window_geometry", "")),
            )
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return cls()

    def save(self, data_directory: Path) -> None:
        data_directory.mkdir(parents=True, exist_ok=True)
        settings_path = data_directory / SETTINGS_FILE_NAME
        settings_path.write_text(json.dumps(asdict(self), indent=4), encoding="utf-8")

    def appearance_mode(self) -> str:
        return {
            "Dark": "dark",
            "Light": "light",
            "System": "system",
        }.get(self.theme, "dark")
