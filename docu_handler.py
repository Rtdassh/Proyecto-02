import os
import json
import uuid
from typing import Dict, Any, List, Tuple, Optional

from config import FAT_DIR, BLOCKS_DIR, MAX_BLOCK_SIZE, ROOT_DIR


def ensure_storage() -> None:
    os.makedirs(FAT_DIR, exist_ok=True)
    os.makedirs(BLOCKS_DIR, exist_ok=True)


def read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, data: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def safe_name(name: str) -> str:
    cleaned = "".join(c for c in name if c.isalnum() or c in ("_", "-", ".", " "))
    return cleaned.strip().replace(" ", "_")


def split_into_blocks(text: str, size: int = MAX_BLOCK_SIZE) -> List[str]:
    return [text[i : i + size] for i in range(0, len(text), size)] or [""]


def _abs(path: str) -> str:
    return path if os.path.isabs(path) else os.path.join(ROOT_DIR, path)


def _new_block_path_abs() -> str:
    return os.path.join(BLOCKS_DIR, f"{uuid.uuid4().hex}.json")


def _to_rel(path: str) -> str:
    return os.path.relpath(path, ROOT_DIR)


def create_blocks(text: str) -> Tuple[str, List[str]]:
    chunks = split_into_blocks(text)
    paths_abs: List[str] = []
    next_rel: Optional[str] = None
    for idx in range(len(chunks) - 1, -1, -1):
        block_abs = _new_block_path_abs()
        block_rel = _to_rel(block_abs)
        block = {
            "data": chunks[idx],
            "next_block_path": next_rel,
            "eof": next_rel is None,
        }
        write_json(block_abs, block)
        paths_abs.append(block_abs)
        next_rel = block_rel
    paths_abs.reverse()
    first_rel = next_rel if next_rel else _to_rel(_new_block_path_abs())
    return first_rel, paths_abs


def read_full_content(first_block_path: Optional[str]) -> str:
    if not first_block_path:
        return ""
    data_parts: List[str] = []
    current_rel = first_block_path
    visited: set[str] = set()
    while current_rel:
        if current_rel in visited:
            break
        visited.add(current_rel)
        current_abs = _abs(current_rel)
        try:
            block = read_json(current_abs)
        except FileNotFoundError:
            break
        data_parts.append(block.get("data", ""))
        current_rel = block.get("next_block_path")
        if block.get("eof", False):
            break
    return "".join(data_parts)


def delete_block_chain(first_block_path: Optional[str]) -> None:
    if not first_block_path:
        return
    current_rel = first_block_path
    visited: set[str] = set()
    while current_rel:
        if current_rel in visited:
            break
        visited.add(current_rel)
        current_abs = _abs(current_rel)
        try:
            block = read_json(current_abs)
        except FileNotFoundError:
            break
        next_rel = block.get("next_block_path")
        try:
            os.remove(current_abs)
        except FileNotFoundError:
            pass
        current_rel = next_rel
