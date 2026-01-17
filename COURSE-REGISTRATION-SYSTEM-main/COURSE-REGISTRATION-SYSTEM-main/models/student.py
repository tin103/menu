from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Student:
    student_id: int
    user_id: int
    faculty_id: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Student":
        return Student(
            student_id=int(data["student_id"]),
            user_id=int(data["user_id"]),
            faculty_id=int(data["faculty_id"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "student_id": self.student_id,
            "user_id": self.user_id,
            "faculty_id": self.faculty_id,
        }
