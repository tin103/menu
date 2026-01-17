from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class ClassSection:
    class_id: int
    course_id: int
    lecturer_id: int
    maxStudents: int
    registeredStudents: int

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ClassSection":
        return ClassSection(
            class_id=int(data["class_id"]),
            course_id=int(data["course_id"]),
            lecturer_id=int(data["lecturer_id"]),
            maxStudents=int(data["maxStudents"]),
            registeredStudents=int(data["registeredStudents"]),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "class_id": self.class_id,
            "course_id": self.course_id,
            "lecturer_id": self.lecturer_id,
            "maxStudents": self.maxStudents,
            "registeredStudents": self.registeredStudents,
        }
