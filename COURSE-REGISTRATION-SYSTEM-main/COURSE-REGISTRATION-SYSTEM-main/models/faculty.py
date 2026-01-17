from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Faculty:
    faculty_id: int
    faculty_name: str

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Faculty":
        return Faculty(
            faculty_id=int(data["faculty_id"]),
            faculty_name=data["faculty_name"],
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "faculty_id": self.faculty_id,
            "faculty_name": self.faculty_name,
        }
