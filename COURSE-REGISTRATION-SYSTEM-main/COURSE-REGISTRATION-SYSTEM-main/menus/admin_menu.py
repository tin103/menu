from services.admin_manage import AdminManageService


def _input_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("❌ Vui lòng nhập số.")


def _input_non_empty(prompt: str) -> str:
    while True:
        s = input(prompt).strip()
        if s:
            return s
        print("❌ Không được để trống.")


def _input_slots() -> list[tuple[int, int, int]]:
    n = _input_int("Number of schedule slots (>=1): ")
    if n <= 0:
        raise ValueError("Must have at least 1 schedule slot.")

    slots: list[tuple[int, int, int]] = []
    for i in range(1, n + 1):
        print(f"  Slot {i}:")
        day = _input_int("    dayOfWeek (2..8): ")
        start = _input_int("    startPeriod (1..15): ")
        end = _input_int("    endPeriod (1..15): ")
        slots.append((day, start, end))
    return slots


class AdminMenu:
    def __init__(self, admin_service: AdminManageService, current_user):
        self.admin_service = admin_service
        self.current_user = current_user

    def run(self):
        while True:
            print("\n=== Admin Menu ===")
            print("1. Account Management (Create Student/Lecturer account)")
            print("2. Faculty Management")
            print("3. Student Management")
            print("4. Lecturer Management")
            print("5. Course Management")
            print("6. Class Section Management")
            print("0. Logout")
            choice = input("Choose an option: ").strip()

            try:
                if choice == "1":
                    self.menu_account()
                elif choice == "2":
                    self.menu_faculty()
                elif choice == "3":
                    self.menu_student()
                elif choice == "4":
                    self.menu_lecturer()
                elif choice == "5":
                    self.menu_course()
                elif choice == "6":
                    self.menu_class_section()
                elif choice == "0":
                    print("Logging out...")
                    break
                else:
                    print("Invalid choice.")
            except Exception as e:
                print(f"❌ Operation failed: {e}")

    # =====================
    # Account (CCCD)
    # =====================
    def menu_account(self):
        while True:
            print("\n--- Account Management ---")
            print("1. Create Student account (by CCCD)")
            print("2. Create Lecturer account (by CCCD)")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return

            cccd = _input_non_empty("CCCD (9 or 12 digits): ")
            full_name = _input_non_empty("Full name: ")
            dob = _input_non_empty("Date of birth (YYYY-MM-DD): ")
            email = _input_non_empty("Email: ")
            phone = _input_non_empty("Phone: ")
            gender = _input_non_empty("Gender: ")
            faculty_id = _input_int("Faculty ID: ")

            if ch == "1":
                username, pw = self.admin_service.create_student_account_by_cccd(
                    cccd=cccd,
                    full_name=full_name,
                    dob=dob,
                    email=email,
                    phone=phone,
                    gender=gender,
                    faculty_id=faculty_id,
                )
                print("✅ Student account created!")
                print(f"   Username: {username}")
                print(f"   Initial password: {pw}  (hãy đổi sau khi đăng nhập)")
            elif ch == "2":
                username, pw = self.admin_service.create_lecturer_account_by_cccd(
                    cccd=cccd,
                    full_name=full_name,
                    dob=dob,
                    email=email,
                    phone=phone,
                    gender=gender,
                    faculty_id=faculty_id,
                )
                print("✅ Lecturer account created!")
                print(f"   Username: {username}")
                print(f"   Initial password: {pw}  (hãy đổi sau khi đăng nhập)")
            else:
                print("Invalid choice.")

    # =====================
    # Faculty
    # =====================
    def menu_faculty(self):
        while True:
            print("\n--- Faculty Management ---")
            print("1. List faculties")
            print("2. Add faculty")
            print("3. Update faculty")
            print("4. Delete faculty")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return
            if ch == "1":
                faculties = self.admin_service.list_faculties()
                if not faculties:
                    print("(empty)")
                else:
                    for f in faculties:
                        print(f"- {f.faculty_id}: {f.faculty_name}")
            elif ch == "2":
                fid = _input_int("Faculty ID: ")
                name = _input_non_empty("Faculty name: ")
                self.admin_service.add_faculty(fid, name)
                print("✅ Faculty added.")
            elif ch == "3":
                fid = _input_int("Faculty ID to update: ")
                name = _input_non_empty("New faculty name: ")
                self.admin_service.update_faculty(fid, name)
                print("✅ Faculty updated.")
            elif ch == "4":
                fid = _input_int("Faculty ID to delete: ")
                self.admin_service.delete_faculty(fid)
                print("✅ Faculty deleted.")
            else:
                print("Invalid choice.")

    # =====================
    # Student
    # =====================
    def menu_student(self):
        while True:
            print("\n--- Student Management ---")
            print("1. List students")
            print("2. Update student faculty")
            print("3. Delete student (delete related user)")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return
            if ch == "1":
                students = self.admin_service.list_students()
                if not students:
                    print("(empty)")
                else:
                    for s in students:
                        print(f"- student_id={s.student_id} | user_id={s.user_id} | faculty_id={s.faculty_id}")
            elif ch == "2":
                sid = _input_int("Student ID: ")
                fid = _input_int("New faculty ID: ")
                self.admin_service.update_student_faculty(sid, fid)
                print("✅ Student updated.")
            elif ch == "3":
                sid = _input_int("Student ID to delete: ")
                self.admin_service.delete_student(sid)
                print("✅ Student deleted (and related user removed).")
            else:
                print("Invalid choice.")

    # =====================
    # Lecturer
    # =====================
    def menu_lecturer(self):
        while True:
            print("\n--- Lecturer Management ---")
            print("1. List lecturers")
            print("2. Update lecturer faculty")
            print("3. Delete lecturer (must not be assigned to any class)")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return
            if ch == "1":
                lecturers = self.admin_service.list_lecturers()
                if not lecturers:
                    print("(empty)")
                else:
                    for t in lecturers:
                        print(f"- lecturer_id={t.lecturer_id} | user_id={t.user_id} | faculty_id={t.faculty_id}")
            elif ch == "2":
                lid = _input_int("Lecturer ID: ")
                fid = _input_int("New faculty ID: ")
                self.admin_service.update_lecturer_faculty(lid, fid)
                print("✅ Lecturer updated.")
            elif ch == "3":
                lid = _input_int("Lecturer ID to delete: ")
                self.admin_service.delete_lecturer(lid)
                print("✅ Lecturer deleted (and related user removed).")
            else:
                print("Invalid choice.")

    # =====================
    # Course
    # =====================
    def _input_prerequisites(self) -> list[int]:
        raw = input("Prerequisite course IDs (comma separated, empty if none): ").strip()
        if not raw:
            return []
        try:
            return [int(x) for x in raw.split(",") if x.strip() != ""]
        except ValueError:
            raise ValueError("Prerequisites must be numbers separated by commas.")

    def menu_course(self):
        while True:
            print("\n--- Course Management ---")
            print("1. List courses")
            print("2. Add course")
            print("3. Update course")
            print("4. Delete course")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return
            if ch == "1":
                courses = self.admin_service.list_courses()
                if not courses:
                    print("(empty)")
                else:
                    for c in courses:
                        print(f"- {c.course_id} | {c.course_name} | credit={c.credit} | faculty_id={c.faculty_id} | prereq={c.prerequisites}")
            elif ch == "2":
                cid = _input_int("Course ID: ")
                fid = _input_int("Faculty ID: ")
                name = _input_non_empty("Course name: ")
                credit = _input_int("Credit (>0): ")
                prereqs = self._input_prerequisites()
                self.admin_service.add_course(cid, fid, name, credit, prereqs)
                print("✅ Course added.")
            elif ch == "3":
                cid = _input_int("Course ID to update: ")
                fid = _input_int("New Faculty ID: ")
                name = _input_non_empty("New course name: ")
                credit = _input_int("New credit (>0): ")
                prereqs = self._input_prerequisites()
                self.admin_service.update_course(cid, fid, name, credit, prereqs)
                print("✅ Course updated.")
            elif ch == "4":
                cid = _input_int("Course ID to delete: ")
                self.admin_service.delete_course(cid)
                print("✅ Course deleted.")
            else:
                print("Invalid choice.")

    # =====================
    # Class Section (ADD/UPDATE bắt nhập lịch)
    # =====================
    def menu_class_section(self):
        while True:
            print("\n--- Class Section Management ---")
            print("1. List class sections")
            print("2. Add class section (enter schedule now)")
            print("3. Update class section")
            print("4. Delete class section")
            print("0. Back")
            ch = input("Choose: ").strip()

            if ch == "0":
                return
            if ch == "1":
                classes = self.admin_service.list_classes()
                if not classes:
                    print("(empty)")
                else:
                    for c in classes:
                        print(f"- class_id={c.class_id} | course_id={c.course_id} | lecturer_id={c.lecturer_id} | max={c.maxStudents} | reg={c.registeredStudents}")
            elif ch == "2":
                class_id = _input_int("Class ID: ")
                course_id = _input_int("Course ID: ")
                lecturer_id = _input_int("Lecturer ID: ")
                max_students = _input_int("Max students (>0): ")

                slots = _input_slots()
                self.admin_service.add_class_section(
                    class_id, course_id, lecturer_id, max_students, slots
                )
                print("✅ Class section + schedule added.")
            elif ch == "3":
                class_id = _input_int("Class ID to update: ")
                course_id = _input_int("New Course ID: ")
                lecturer_id = _input_int("New Lecturer ID: ")
                max_students = _input_int("New max students (>0): ")

                change = input("Update schedule too? (y/n): ").strip().lower()
                slots = _input_slots() if change == "y" else None

                self.admin_service.update_class_section(
                    class_id, course_id, lecturer_id, max_students, slots
                )
                print("✅ Class section updated.")
            elif ch == "4":
                class_id = _input_int("Class ID to delete: ")
                self.admin_service.delete_class_section(class_id)
                print("✅ Class section deleted.")
            else:
                print("Invalid choice.")
