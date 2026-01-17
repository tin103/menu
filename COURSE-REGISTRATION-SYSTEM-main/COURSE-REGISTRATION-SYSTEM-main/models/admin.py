from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Admin:
    admin_id: int
    user_id: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Admin":
        return Admin(
            admin_id=int(data["admin_id"]),
            user_id=int(data["user_id"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "admin_id": self.admin_id,
            "user_id": self.user_id,
        }
