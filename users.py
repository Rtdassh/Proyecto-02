from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class User:
    name: str
    password: str
    role: str  # admin | user


def load_users(path: str = "users.txt") -> Dict[str, User]:
    users: Dict[str, User] = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 3:
                    continue
                name, pwd, role = parts
                users[name] = User(name=name, password=pwd, role=role)
    except FileNotFoundError:
        pass
    return users


def login(users: Dict[str, User], name: str, password: str) -> Optional[User]:
    user = users.get(name)
    if user and user.password == password:
        return user
    return None