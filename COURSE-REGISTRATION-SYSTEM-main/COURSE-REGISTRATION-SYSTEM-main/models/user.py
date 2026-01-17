from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class User:
    user_id: int
    user_name: str
    passwordHash: str
    full_name: str
    email: str
    phone: str
    gender: str
    dateOfBirth: str

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "User":
        return User(
            user_id=int(data["user_id"]),
            user_name=data["user_name"],
            passwordHash=data["passwordHash"],
            full_name=data.get("full_name", ""),
            email=data.get("email", ""),
            phone=data.get("phone", ""),
            gender=data.get("gender", ""),
            dateOfBirth=data.get("dateOfBirth", ""),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "user_name": self.user_name,
            "passwordHash": self.passwordHash,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "gender": self.gender,
            "dateOfBirth": self.dateOfBirth,
        }