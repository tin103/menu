from typing import List, Dict, Any

from models.student import Student
from models.course import Course
from models.class_section import ClassSection
from models.enrollment import Enrollment
from models.schedule import ScheduleSlot
from utils.json_storage import JSONStorage
from utils.validator import Validator, ValidationError
from utils.schedule_utils import ScheduleUtils


class StudentService:
    def __init__(
        self,
        students_path: str,
        courses_path: str,
        classes_path: str,
        enrollments_path: str,
        schedules_path: str,
        registration_period_path: str,
        completed_courses_path: str,
    ):
        self.students_path = students_path
        self.courses_path = courses_path
        self.classes_path = classes_path
        self.enrollments_path = enrollments_path
        self.registration_period_path = registration_period_path
        self.completed_courses_path = completed_courses_path
        self.schedule_utils = ScheduleUtils(schedules_path=schedules_path)

    # ---------------- load/save helpers ----------------

    def _load_students(self) -> List[Student]:
        data = JSONStorage.load_list(self.students_path)
        return [Student.from_dict(d) for d in data]

    def _load_courses(self) -> List[Course]:
        data = JSONStorage.load_list(self.courses_path)
        return [Course.from_dict(d) for d in data]

    def _load_classes(self) -> List[ClassSection]:
        data = JSONStorage.load_list(self.classes_path)
        return [ClassSection.from_dict(d) for d in data]

    def _save_classes(self, classes: List[ClassSection]) -> None:
        JSONStorage.save_list(self.classes_path, [c.to_dict() for c in classes])

    def _load_enrollments(self) -> List[Enrollment]:
        data = JSONStorage.load_list(self.enrollments_path)
        return [Enrollment.from_dict(d) for d in data]

    def _save_enrollments(self, enrollments: List[Enrollment]) -> None:
        JSONStorage.save_list(self.enrollments_path, [e.to_dict() for e in enrollments])

    def _load_schedules(self) -> List[ScheduleSlot]:
        # re-use schedule_utils loader
        return self.schedule_utils._load_schedules()

    # ---------------- Registration Period ----------------

    def isRegistrationOpen(self) -> bool:
        data = JSONStorage.load_dict(self.registration_period_path)
        return bool(data.get("is_open", False))

    # ---------------- Completed Courses ----------------

    def getCompletedCourseIds(self, student_id: int) -> List[int]:
        rows = JSONStorage.load_list(self.completed_courses_path)
        for r in rows:
            if int(r.get("student_id", -1)) == int(student_id):
                ids = r.get("completed_course_ids", [])
                return [int(x) for x in ids]
        return []

    # ---------------- helpers ----------------

    def _find_student(self, student_id: int) -> Student:
        students = self._load_students()
        st = next((s for s in students if s.student_id == student_id), None)
        if not st:
            raise ValidationError("Không tìm thấy sinh viên.")
        return st

    @staticmethod
    def _schedule_text(slots: List[ScheduleSlot]) -> str:
        if not slots:
            return "No schedule"
        # Day x: Pstart-Pend; ...
        return "; ".join(
            [f"Day {s.dayOfWeek}: P{s.startPeriod}-{s.endPeriod}" for s in slots]
        )

    # =========================================================
    # ============== PUBLIC APIs (đúng tên UML) ================
    # =========================================================

    # UC 4.8 - View Training Program
    def viewTrainingProgram(self, student_id: int) -> List[Dict[str, Any]]:
        student = self._find_student(student_id)
        courses = self._load_courses()

        faculty_courses = [c for c in courses if c.faculty_id == student.faculty_id]
        completed_ids = set(self.getCompletedCourseIds(student_id))

        result: List[Dict[str, Any]] = []
        for c in faculty_courses:
            status = "Completed" if c.course_id in completed_ids else "Not completed"
            result.append(
                {
                    "course_id": c.course_id,
                    "course_name": c.course_name,
                    "credit": c.credit,
                    "prerequisites": c.prerequisites,
                    "status": status,
                }
            )
        return result

    # UC 4.9 - View list of available classes for a selected course
    def viewClassesOfCourse(
        self, student_id: int, course_id: int
    ) -> List[Dict[str, Any]]:
        if not self.isRegistrationOpen():
            raise ValidationError(
                "Registration period is closed. Class information is not available."
            )

        # requirement: không hiển thị course đã completed
        completed_ids = set(self.getCompletedCourseIds(student_id))
        if course_id in completed_ids:
            return []

        classes = self._load_classes()
        schedules = self._load_schedules()

        course_classes = [c for c in classes if c.course_id == course_id]

        result: List[Dict[str, Any]] = []
        for cl in course_classes:
            slots = [s for s in schedules if s.class_id == cl.class_id]
            result.append(
                {
                    "class_id": cl.class_id,
                    "course_id": cl.course_id,
                    "maxStudents": cl.maxStudents,
                    "registeredStudents": cl.registeredStudents,
                    "schedule": self._schedule_text(slots),
                }
            )
        return result

    # UC 4.11 - View Registered Classes (detail)
    def viewRegisteredClasses(self, student_id: int) -> List[Dict[str, Any]]:
        enrollments = self._load_enrollments()
        classes = self._load_classes()
        courses = self._load_courses()
        schedules = self._load_schedules()

        class_id_set = {e.class_id for e in enrollments if e.student_id == student_id}
        registered_classes = [c for c in classes if c.class_id in class_id_set]

        result: List[Dict[str, Any]] = []
        for cl in registered_classes:
            course = next((co for co in courses if co.course_id == cl.course_id), None)
            credit = course.credit if course else 0
            slots = [s for s in schedules if s.class_id == cl.class_id]
            result.append(
                {
                    "class_id": cl.class_id,
                    "course_id": cl.course_id,
                    "credit": credit,
                    "schedule": self._schedule_text(slots),
                }
            )
        return result

    # UC 4.10 - Register Class
    def registerClass(self, student_id: int, class_id: int) -> bool:
        if not self.isRegistrationOpen():
            raise ValidationError(
                "Registration period is closed.", code="PERIOD_CLOSED"
            )

        courses = self._load_courses()
        classes = self._load_classes()
        enrollments = self._load_enrollments()

        # class exists?
        class_section = next((c for c in classes if c.class_id == class_id), None)
        if not class_section:
            raise ValidationError("Không tìm thấy lớp học phần.")

        # course exists?
        course = next(
            (co for co in courses if co.course_id == class_section.course_id), None
        )
        if not course:
            raise ValidationError("Không tìm thấy môn học.")

        # chặn đăng ký môn đã completed
        completed_ids = set(self.getCompletedCourseIds(student_id))
        if course.course_id in completed_ids:
            raise ValidationError("Môn học này đã hoàn thành.", code="COURSE_COMPLETED")

        # đã đăng ký class này?
        if any(
            e.student_id == student_id and e.class_id == class_id for e in enrollments
        ):
            raise ValidationError(
                "Bạn đã đăng ký lớp này rồi.", code="ALREADY_REGISTERED"
            )

        # danh sách lớp đã đăng ký
        registered_class_ids = [
            e.class_id for e in enrollments if e.student_id == student_id
        ]
        registered_classes = [c for c in classes if c.class_id in registered_class_ids]

        # không cho đăng ký 2 lớp của cùng 1 course
        if any(rc.course_id == course.course_id for rc in registered_classes):
            raise ValidationError(
                "Bạn đã đăng ký một lớp của môn này rồi.", code="DUPLICATE_COURSE"
            )

        # current credits
        current_credits = 0
        for rc in registered_classes:
            rc_course = next(
                (co for co in courses if co.course_id == rc.course_id), None
            )
            if rc_course:
                current_credits += rc_course.credit

        # prerequisites dựa trên completed thật
        completed_course_ids = list(completed_ids)

        # validate theo yêu cầu
        Validator.validate_capacity(class_section)
        Validator.validate_credit_limit(current_credits, course)
        Validator.validate_prerequisites(completed_course_ids, course)
        self.schedule_utils.check_conflict(class_section, registered_classes)

        # create enrollment
        new_id = max((e.enrollment_id for e in enrollments), default=0) + 1
        enrollments.append(
            Enrollment(enrollment_id=new_id, student_id=student_id, class_id=class_id)
        )

        # update registeredStudents
        class_section.registeredStudents += 1

        self._save_enrollments(enrollments)
        self._save_classes(classes)
        return True

    # UC 4.12 - Cancel/Drop Class
    def cancelClass(self, student_id: int, class_id: int) -> bool:
        if not self.isRegistrationOpen():
            raise ValidationError(
                "Registration period is closed.", code="PERIOD_CLOSED"
            )

        enrollments = self._load_enrollments()
        classes = self._load_classes()

        target = next(
            (
                e
                for e in enrollments
                if e.student_id == student_id and e.class_id == class_id
            ),
            None,
        )
        if not target:
            raise ValidationError("Bạn chưa đăng ký lớp này.", code="NOT_REGISTERED")

        # remove enrollment
        enrollments = [
            e for e in enrollments if e.enrollment_id != target.enrollment_id
        ]

        # decrement registeredStudents
        for c in classes:
            if c.class_id == class_id:
                if c.registeredStudents > 0:
                    c.registeredStudents -= 1
                break

        self._save_enrollments(enrollments)
        self._save_classes(classes)
        return True

    def viewOpenClasses(self, student_id: int) -> List[Dict[str, Any]]:
        if not self.isRegistrationOpen():
            raise ValidationError(
                "Registration period is closed. Class information is not available."
            )

        student = self._find_student(student_id)
        courses = self._load_courses()
        classes = self._load_classes()
        schedules = self._load_schedules()

        completed_ids = set(self.getCompletedCourseIds(student_id))

        # Lọc course đúng faculty và chưa completed
        available_courses = {
            c.course_id: c
            for c in courses
            if c.faculty_id == student.faculty_id and c.course_id not in completed_ids
        }

        # Lấy tất cả class thuộc các course đang available
        open_classes = [cl for cl in classes if cl.course_id in available_courses]

        result: List[Dict[str, Any]] = []
        for cl in open_classes:
            c = available_courses.get(cl.course_id)  # chắc chắn có
            slots = [s for s in schedules if s.class_id == cl.class_id]

            result.append(
                {
                    "class_id": cl.class_id,
                    "course_id": cl.course_id,
                    "course_name": c.course_name,
                    "credit": c.credit,
                    "maxStudents": cl.maxStudents,
                    "registeredStudents": cl.registeredStudents,
                    "schedule": self._schedule_text(slots),
                }
            )
        return result
