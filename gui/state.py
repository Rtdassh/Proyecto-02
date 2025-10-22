from dataclasses import dataclass
from typing import Optional

from users import User


@dataclass
class AppState:
    current_user: Optional[User] = None
    selected_name: Optional[str] = None
    show_trash: bool = False


