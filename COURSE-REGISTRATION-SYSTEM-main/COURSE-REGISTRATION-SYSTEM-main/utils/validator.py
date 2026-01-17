from typing import List, Optional

from models.student import Student
from models.course import Course
from models.class_section import ClassSection


class ValidationError(Exception):
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message)
        self.code = code or "VALIDATION_ERROR"


class Validator:
    MAX_CREDIT_DEFAULT = 20

    @staticmethod
    def validate_capacity(class_section: ClassSection) -> None:
        if class_section.registeredStudents >= class_section.maxStudents:
            raise ValidationError(
                f"Lớp {class_section.class_id} đã đủ sĩ số.",
                code="CLASS_FULL",
            )

    @classmethod
    def validate_credit_limit(
        cls,
        current_total_credits: int,
        new_course: Course,
        max_credit: int = None,
    ) -> None:
        limit = max_credit or cls.MAX_CREDIT_DEFAULT
        new_total = current_total_credits + new_course.credit
        if new_total > limit:
            raise ValidationError(
                f"Đăng ký lớp này sẽ vượt quá số tín chỉ cho phép ({new_total}/{limit}).",
                code="CREDIT_LIMIT_EXCEEDED",
            )

    @staticmethod
    def validate_prerequisites(
        completed_course_ids: List[int],
        course: Course,
    ) -> None:
        if not course.prerequisites:
            return
        completed = set(completed_course_ids)
        missing = [cid for cid in course.prerequisites if cid not in completed]
        if missing:
            raise ValidationError(
                "Chưa đạt các môn tiên quyết có coure_id: "
                + ", ".join(map(str, missing)),
                code="PREREQUISITE_NOT_MET",
            )
