from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class Enrollment:
    enrollment_id: int
    student_id: int
    class_id: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Enrollment":
        return Enrollment(
            enrollment_id=int(data["enrollment_id"]),
            student_id=int(data["student_id"]),
            class_id=int(data["class_id"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enrollment_id": self.enrollment_id,
            "student_id": self.student_id,
            "class_id": self.class_id,
        }
