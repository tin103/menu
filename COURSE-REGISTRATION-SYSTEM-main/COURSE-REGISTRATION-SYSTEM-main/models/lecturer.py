from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Lecturer:
    lecturer_id: int
    user_id: int
    faculty_id: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Lecturer":
        return Lecturer(
            lecturer_id=int(data["lecturer_id"]),
            user_id=int(data["user_id"]),
            faculty_id=int(data["faculty_id"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "lecturer_id": self.lecturer_id,
            "user_id": self.user_id,
            "faculty_id": self.faculty_id,
        }
