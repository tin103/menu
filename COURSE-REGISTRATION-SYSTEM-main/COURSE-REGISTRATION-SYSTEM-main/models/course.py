from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass
class Course:
    course_id: int
    faculty_id: int
    course_name: str
    credit: int
    prerequisites: List[int]

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Course":
        return Course(
            course_id=int(data["course_id"]),
            faculty_id=int(data["faculty_id"]),
            course_name=data["course_name"],
            credit=int(data["credit"]),
            prerequisites=list(data.get("prerequisites", [])),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "course_id": self.course_id,
            "faculty_id": self.faculty_id,
            "course_name": self.course_name,
            "credit": self.credit,
            "prerequisites": self.prerequisites,
        }
