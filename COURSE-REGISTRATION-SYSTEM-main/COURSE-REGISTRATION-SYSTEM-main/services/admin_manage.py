from __future__ import annotations

from typing import List, Optional, Tuple

from models.user import User
from models.student import Student
from models.lecturer import Lecturer
from models.admin import Admin
from models.faculty import Faculty
from models.course import Course
from models.class_section import ClassSection

from utils.json_storage import JSONStorage
from utils.security import Security


class AdminManageService:
    def __init__(
        self,
        users_path: str,
        admins_path: str,
        students_path: str,
        lecturers_path: str,
        faculties_path: str,
        courses_path: str,
        classes_path: str,
        schedules_path: str,  # ✅ thêm schedules.json
    ):
        self.users_path = users_path
        self.admins_path = admins_path
        self.students_path = students_path
        self.lecturers_path = lecturers_path
        self.faculties_path = faculties_path
        self.courses_path = courses_path
        self.classes_path = classes_path
        self.schedules_path = schedules_path

    # =========================
    # Helpers: load/save
    # =========================
    def _load_users(self) -> List[User]:
        return [User.from_dict(d) for d in JSONStorage.load_list(self.users_path)]

    def _save_users(self, users: List[User]) -> None:
        JSONStorage.save_list(self.users_path, [u.to_dict() for u in users])

    def _load_admins(self) -> List[Admin]:
        return [Admin.from_dict(d) for d in JSONStorage.load_list(self.admins_path)]

    def _load_students(self) -> List[Student]:
        return [Student.from_dict(d) for d in JSONStorage.load_list(self.students_path)]

    def _save_students(self, students: List[Student]) -> None:
        JSONStorage.save_list(self.students_path, [s.to_dict() for s in students])

    def _load_lecturers(self) -> List[Lecturer]:
        return [Lecturer.from_dict(d) for d in JSONStorage.load_list(self.lecturers_path)]

    def _save_lecturers(self, lecturers: List[Lecturer]) -> None:
        JSONStorage.save_list(self.lecturers_path, [t.to_dict() for t in lecturers])

    def _load_faculties(self) -> List[Faculty]:
        return [Faculty.from_dict(d) for d in JSONStorage.load_list(self.faculties_path)]

    def _save_faculties(self, faculties: List[Faculty]) -> None:
        JSONStorage.save_list(self.faculties_path, [f.to_dict() for f in faculties])

    def _load_courses(self) -> List[Course]:
        return [Course.from_dict(d) for d in JSONStorage.load_list(self.courses_path)]

    def _save_courses(self, courses: List[Course]) -> None:
        JSONStorage.save_list(self.courses_path, [c.to_dict() for c in courses])

    def _load_classes(self) -> List[ClassSection]:
        return [ClassSection.from_dict(d) for d in JSONStorage.load_list(self.classes_path)]

    def _save_classes(self, classes: List[ClassSection]) -> None:
        JSONStorage.save_list(self.classes_path, [c.to_dict() for c in classes])

    def _load_schedules(self) -> list[dict]:
        return JSONStorage.load_list(self.schedules_path)

    def _save_schedules(self, schedules: list[dict]) -> None:
        JSONStorage.save_list(self.schedules_path, schedules)

    def _next_id(self, existing_ids: List[int]) -> int:
        return (max(existing_ids) + 1) if existing_ids else 1

    def _next_schedule_id(self, schedules: list[dict]) -> int:
        ids = [int(s["schedule_id"]) for s in schedules] if schedules else []
        return (max(ids) + 1) if ids else 1

    def _validate_slot(self, day: int, start_p: int, end_p: int) -> None:
        if day < 2 or day > 8:
            raise ValueError("dayOfWeek must be between 2 and 8.")
        if start_p < 1 or start_p > 15 or end_p < 1 or end_p > 15:
            raise ValueError("Period must be between 1 and 15.")
        if start_p >= end_p:
            raise ValueError("startPeriod must be < endPeriod.")

    # =========================
    # LIST (để menu in ra)
    # =========================
    def list_faculties(self) -> List[Faculty]:
        return self._load_faculties()

    def list_students(self) -> List[Student]:
        return self._load_students()

    def list_lecturers(self) -> List[Lecturer]:
        return self._load_lecturers()

    def list_courses(self) -> List[Course]:
        return self._load_courses()

    def list_classes(self) -> List[ClassSection]:
        return self._load_classes()

    def list_users(self) -> List[User]:
        return self._load_users()

    # =========================
    # ACCOUNT: create by CCCD
    # =========================
    def create_student_account_by_cccd(
        self,
        cccd: str,
        full_name: str,
        dob: str,
        email: str,
        phone: str,
        gender: str,
        faculty_id: int,
        initial_password: Optional[str] = None,
    ) -> Tuple[str, str]:
        self._validate_cccd(cccd)
        self._ensure_faculty_exists(faculty_id)

        users = self._load_users()
        students = self._load_students()

        username = cccd.strip()
        if any(u.user_name == username for u in users):
            raise ValueError("CCCD này đã được dùng làm username rồi.")

        student_id = int(username)
        if any(s.student_id == student_id for s in students):
            raise ValueError("Student ID (từ CCCD) đã tồn tại.")

        user_id = self._next_id([u.user_id for u in users])

        plain = (initial_password.strip() if initial_password else username[-6:])
        if len(plain) < 6:
            raise ValueError("Mật khẩu khởi tạo phải >= 6 ký tự.")

        new_user = User(
            user_id=user_id,
            user_name=username,
            passwordHash=Security.hash(plain),
            full_name=full_name,
            email=email,
            phone=phone,
            gender=gender,
            dateOfBirth=dob,
        )
        users.append(new_user)
        self._save_users(users)

        new_student = Student(student_id=student_id, user_id=user_id, faculty_id=faculty_id)
        students.append(new_student)
        self._save_students(students)

        return username, plain

    def create_lecturer_account_by_cccd(
        self,
        cccd: str,
        full_name: str,
        dob: str,
        email: str,
        phone: str,
        gender: str,
        faculty_id: int,
        initial_password: Optional[str] = None,
    ) -> Tuple[str, str]:
        self._validate_cccd(cccd)
        self._ensure_faculty_exists(faculty_id)

        users = self._load_users()
        lecturers = self._load_lecturers()

        username = cccd.strip()
        if any(u.user_name == username for u in users):
            raise ValueError("CCCD này đã được dùng làm username rồi.")

        lecturer_id = int(username)
        if any(t.lecturer_id == lecturer_id for t in lecturers):
            raise ValueError("Lecturer ID (từ CCCD) đã tồn tại.")

        user_id = self._next_id([u.user_id for u in users])

        plain = (initial_password.strip() if initial_password else username[-6:])
        if len(plain) < 6:
            raise ValueError("Mật khẩu khởi tạo phải >= 6 ký tự.")

        new_user = User(
            user_id=user_id,
            user_name=username,
            passwordHash=Security.hash(plain),
            full_name=full_name,
            email=email,
            phone=phone,
            gender=gender,
            dateOfBirth=dob,
        )
        users.append(new_user)
        self._save_users(users)

        new_lecturer = Lecturer(lecturer_id=lecturer_id, user_id=user_id, faculty_id=faculty_id)
        lecturers.append(new_lecturer)
        self._save_lecturers(lecturers)

        return username, plain

    def _validate_cccd(self, cccd: str) -> None:
        s = (cccd or "").strip()
        if not s.isdigit():
            raise ValueError("CCCD phải là số.")
        if len(s) not in (9, 12):
            raise ValueError("CCCD phải dài 9 hoặc 12 chữ số.")

    # =========================
    # FACULTY CRUD
    # =========================
    def add_faculty(self, faculty_id: int, faculty_name: str) -> None:
        faculties = self._load_faculties()
        if any(f.faculty_id == faculty_id for f in faculties):
            raise ValueError("Faculty ID đã tồn tại.")
        if not faculty_name.strip():
            raise ValueError("Faculty name không được rỗng.")
        faculties.append(Faculty(faculty_id=faculty_id, faculty_name=faculty_name.strip()))
        self._save_faculties(faculties)

    def update_faculty(self, faculty_id: int, new_name: str) -> None:
        faculties = self._load_faculties()
        target = next((f for f in faculties if f.faculty_id == faculty_id), None)
        if target is None:
            raise ValueError("Faculty ID không tồn tại.")
        if not new_name.strip():
            raise ValueError("Faculty name không được rỗng.")
        target.faculty_name = new_name.strip()
        self._save_faculties(faculties)

    def delete_faculty(self, faculty_id: int) -> None:
        courses = self._load_courses()
        students = self._load_students()
        lecturers = self._load_lecturers()

        if any(c.faculty_id == faculty_id for c in courses):
            raise ValueError("Không thể xoá faculty: đang được dùng trong courses.")
        if any(s.faculty_id == faculty_id for s in students):
            raise ValueError("Không thể xoá faculty: đang được dùng trong students.")
        if any(t.faculty_id == faculty_id for t in lecturers):
            raise ValueError("Không thể xoá faculty: đang được dùng trong lecturers.")

        faculties = self._load_faculties()
        if not any(f.faculty_id == faculty_id for f in faculties):
            raise ValueError("Faculty ID không tồn tại.")
        faculties = [f for f in faculties if f.faculty_id != faculty_id]
        self._save_faculties(faculties)

    def _ensure_faculty_exists(self, faculty_id: int) -> None:
        faculties = self._load_faculties()
        if not any(f.faculty_id == faculty_id for f in faculties):
            raise ValueError(f"Faculty ID {faculty_id} không tồn tại.")

    # =========================
    # STUDENT CRUD
    # =========================
    def update_student_faculty(self, student_id: int, faculty_id: int) -> None:
        self._ensure_faculty_exists(faculty_id)
        students = self._load_students()
        target = next((s for s in students if s.student_id == student_id), None)
        if target is None:
            raise ValueError("Student ID không tồn tại.")
        target.faculty_id = faculty_id
        self._save_students(students)

    def delete_student(self, student_id: int) -> None:
        students = self._load_students()
        target = next((s for s in students if s.student_id == student_id), None)
        if target is None:
            raise ValueError("Student ID không tồn tại.")

        user_id = target.user_id

        students = [s for s in students if s.student_id != student_id]
        self._save_students(students)

        users = self._load_users()
        users = [u for u in users if u.user_id != user_id]
        self._save_users(users)

    # =========================
    # LECTURER CRUD
    # =========================
    def update_lecturer_faculty(self, lecturer_id: int, faculty_id: int) -> None:
        self._ensure_faculty_exists(faculty_id)
        lecturers = self._load_lecturers()
        target = next((t for t in lecturers if t.lecturer_id == lecturer_id), None)
        if target is None:
            raise ValueError("Lecturer ID không tồn tại.")
        target.faculty_id = faculty_id
        self._save_lecturers(lecturers)

    def delete_lecturer(self, lecturer_id: int) -> None:
        classes = self._load_classes()
        if any(c.lecturer_id == lecturer_id for c in classes):
            raise ValueError("Không thể xoá lecturer: đang được assign vào class section.")

        lecturers = self._load_lecturers()
        target = next((t for t in lecturers if t.lecturer_id == lecturer_id), None)
        if target is None:
            raise ValueError("Lecturer ID không tồn tại.")

        user_id = target.user_id

        lecturers = [t for t in lecturers if t.lecturer_id != lecturer_id]
        self._save_lecturers(lecturers)

        users = self._load_users()
        users = [u for u in users if u.user_id != user_id]
        self._save_users(users)

    # =========================
    # COURSE CRUD
    # =========================
    def add_course(
        self,
        course_id: int,
        faculty_id: int,
        course_name: str,
        credit: int,
        prerequisites: List[int],
    ) -> None:
        self._ensure_faculty_exists(faculty_id)

        courses = self._load_courses()
        if any(c.course_id == course_id for c in courses):
            raise ValueError(f"Course ID {course_id} already exists.")
        if credit <= 0:
            raise ValueError("Credit must be greater than 0.")
        if not course_name.strip():
            raise ValueError("Course name must not be empty.")

        valid_ids = {c.course_id for c in courses}
        invalid_pres = [p for p in prerequisites if p not in valid_ids or p == course_id]
        if invalid_pres:
            raise ValueError(f"Invalid prerequisite course IDs: {', '.join(map(str, invalid_pres))}.")

        courses.append(
            Course(
                course_id=course_id,
                faculty_id=faculty_id,
                course_name=course_name.strip(),
                credit=credit,
                prerequisites=prerequisites,
            )
        )
        self._save_courses(courses)

    def update_course(
        self,
        course_id: int,
        faculty_id: int,
        course_name: str,
        credit: int,
        prerequisites: List[int],
    ) -> None:
        self._ensure_faculty_exists(faculty_id)

        courses = self._load_courses()
        target = next((c for c in courses if c.course_id == course_id), None)
        if target is None:
            raise ValueError(f"Course ID {course_id} not found.")
        if credit <= 0:
            raise ValueError("Credit must be greater than 0.")
        if not course_name.strip():
            raise ValueError("Course name must not be empty.")

        valid_ids = {c.course_id for c in courses}
        invalid_pres = [p for p in prerequisites if p not in valid_ids or p == course_id]
        if invalid_pres:
            raise ValueError(f"Invalid prerequisite course IDs: {', '.join(map(str, invalid_pres))}.")

        target.faculty_id = faculty_id
        target.course_name = course_name.strip()
        target.credit = credit
        target.prerequisites = prerequisites
        self._save_courses(courses)

    def delete_course(self, course_id: int) -> None:
        classes = self._load_classes()
        if any(c.course_id == course_id for c in classes):
            raise ValueError("Không thể xoá course: đang có class section thuộc course này.")

        courses = self._load_courses()
        if not any(c.course_id == course_id for c in courses):
            raise ValueError(f"Course ID {course_id} does not exist.")

        if any(course_id in c.prerequisites for c in courses):
            raise ValueError("Không thể xoá course: course này đang là prerequisite của course khác.")

        courses = [c for c in courses if c.course_id != course_id]
        self._save_courses(courses)

    # =========================
    # CLASS SECTION CRUD + SCHEDULE INPUT
    # =========================
    def add_class_section(
        self,
        class_id: int,
        course_id: int,
        lecturer_id: int,
        max_students: int,
        slots: list[tuple[int, int, int]],  # ✅ bắt buộc lịch khi add class
    ) -> None:
        classes = self._load_classes()
        courses = self._load_courses()
        lecturers = self._load_lecturers()

        if any(c.class_id == class_id for c in classes):
            raise ValueError(f"Class ID {class_id} already exists.")
        if not any(co.course_id == course_id for co in courses):
            raise ValueError(f"Course ID {course_id} does not exist.")
        if not any(l.lecturer_id == lecturer_id for l in lecturers):
            raise ValueError(f"Lecturer ID {lecturer_id} does not exist.")
        if max_students <= 0:
            raise ValueError("Max students must be greater than 0.")
        if not slots:
            raise ValueError("Class must have at least one schedule slot.")

        # validate slot + overlap
        for i, (d1, s1, e1) in enumerate(slots):
            self._validate_slot(d1, s1, e1)
            for d2, s2, e2 in slots[i + 1 :]:
                if d1 == d2 and not (e1 <= s2 or e2 <= s1):
                    raise ValueError("Schedule slots overlap in the same class.")

        classes.append(
            ClassSection(
                class_id=class_id,
                course_id=course_id,
                lecturer_id=lecturer_id,
                maxStudents=max_students,
                registeredStudents=0,
            )
        )
        self._save_classes(classes)

        schedules = self._load_schedules()
        next_id = self._next_schedule_id(schedules)

        for d, s, e in slots:
            schedules.append(
                {
                    "schedule_id": next_id,
                    "class_id": class_id,
                    "dayOfWeek": d,
                    "startPeriod": s,
                    "endPeriod": e,
                }
            )
            next_id += 1

        self._save_schedules(schedules)

    def update_class_section(
        self,
        class_id: int,
        course_id: int,
        lecturer_id: int,
        max_students: int,
        slots: list[tuple[int, int, int]] | None,  # None => không đổi lịch
    ) -> None:
        classes = self._load_classes()
        courses = self._load_courses()
        lecturers = self._load_lecturers()

        target = next((c for c in classes if c.class_id == class_id), None)
        if target is None:
            raise ValueError(f"Class ID {class_id} not found.")

        if not any(co.course_id == course_id for co in courses):
            raise ValueError(f"Course ID {course_id} does not exist.")
        if not any(l.lecturer_id == lecturer_id for l in lecturers):
            raise ValueError(f"Lecturer ID {lecturer_id} does not exist.")
        if max_students <= 0:
            raise ValueError("Max students must be greater than 0.")
        if target.registeredStudents > max_students:
            raise ValueError("Max students mới không được nhỏ hơn số SV đã đăng ký.")

        target.course_id = course_id
        target.lecturer_id = lecturer_id
        target.maxStudents = max_students
        self._save_classes(classes)

        # Replace schedule if slots is provided
        if slots is not None:
            if not slots:
                raise ValueError("Class must have at least one schedule slot.")

            # validate overlap
            for i, (d1, s1, e1) in enumerate(slots):
                self._validate_slot(d1, s1, e1)
                for d2, s2, e2 in slots[i + 1 :]:
                    if d1 == d2 and not (e1 <= s2 or e2 <= s1):
                        raise ValueError("Schedule slots overlap in the same class.")

            schedules = self._load_schedules()
            schedules = [s for s in schedules if int(s["class_id"]) != class_id]

            next_id = self._next_schedule_id(schedules)
            for d, s, e in slots:
                schedules.append(
                    {
                        "schedule_id": next_id,
                        "class_id": class_id,
                        "dayOfWeek": d,
                        "startPeriod": s,
                        "endPeriod": e,
                    }
                )
                next_id += 1

            self._save_schedules(schedules)

    def delete_class_section(self, class_id: int) -> None:
        classes = self._load_classes()
        target = next((c for c in classes if c.class_id == class_id), None)
        if target is None:
            raise ValueError(f"Class ID {class_id} does not exist.")
        if target.registeredStudents > 0:
            raise ValueError("Không thể xoá class section: đã có sinh viên đăng ký.")

        classes = [c for c in classes if c.class_id != class_id]
        self._save_classes(classes)

        schedules = self._load_schedules()
        schedules = [s for s in schedules if int(s["class_id"]) != class_id]
        self._save_schedules(schedules)
