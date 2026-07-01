from dataclasses import dataclass, asdict


@dataclass
class VaultEntry:
    """
    Represents one saved login inside Mason Vault.
    """

    website: str
    username: str
    password: str
    notes: str = ""
    category: str = "Personal"

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "VaultEntry":
        return VaultEntry(
            website=data.get("website", ""),
            username=data.get("username", ""),
            password=data.get("password", ""),
            notes=data.get("notes", ""),
            category=data.get("category", "Personal") or "Personal",
        )
