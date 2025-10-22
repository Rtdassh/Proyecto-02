import os
from dataclasses import dataclass, field
from typing import Dict, Optional, List
from datetime import datetime

from config import FAT_DIR
from docu_handler import read_json, write_json, safe_name


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class FatEntry:
    file_name: str
    first_block_path: Optional[str]
    in_trash: bool
    total_chars: int
    created_at: str
    modified_at: str
    deleted_at: Optional[str]
    owner: str
    permissions: Dict[str, Dict[str, bool]] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            "file_name": self.file_name,
            "first_block_path": self.first_block_path,
            "in_trash": self.in_trash,
            "total_chars": self.total_chars,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "deleted_at": self.deleted_at,
            "owner": self.owner,
            "permissions": self.permissions,
        }

    @staticmethod
    def from_dict(d: Dict) -> "FatEntry":
        return FatEntry(
            file_name=d.get("file_name", ""),
            first_block_path=d.get("first_block_path"),
            in_trash=bool(d.get("in_trash", False)),
            total_chars=int(d.get("total_chars", 0)),
            created_at=d.get("created_at", now_iso()),
            modified_at=d.get("modified_at", d.get("created_at", now_iso())),
            deleted_at=d.get("deleted_at"),
            owner=d.get("owner", ""),
            permissions=d.get("permissions", {}),
        )

    def save(self) -> str:
        path = fat_path_for(self.file_name)
        write_json(path, self.to_dict())
        return path


def fat_path_for(file_name: str) -> str:
    return os.path.join(FAT_DIR, f"{safe_name(file_name)}.json")


def load_all_fats() -> List[FatEntry]:
    fats: List[FatEntry] = []
    if not os.path.isdir(FAT_DIR):
        return fats
    for name in os.listdir(FAT_DIR):
        if not name.endswith(".json"):
            continue
        try:
            d = read_json(os.path.join(FAT_DIR, name))
            fats.append(FatEntry.from_dict(d))
        except Exception:
            continue
    return fats


def find_fat_by_name(file_name: str) -> Optional[FatEntry]:
    path = fat_path_for(file_name)
    if not os.path.exists(path):
        return None
    return FatEntry.from_dict(read_json(path))


def has_permission(fat: FatEntry, user_name: str, perm: str) -> bool:
    if user_name == fat.owner:
        return True
    perms = fat.permissions.get(user_name, {})
    return bool(perms.get(perm, False))
