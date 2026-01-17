from utils.json_storage import JSONStorage
from models.class_section import ClassSection
from models.enrollment import Enrollment
from models.student import Student
from services.auth import AuthService


class LecturerMenu:
    def __init__(
        self,
        current_user,
        classes_path: str,
        enrollments_path: str,
        students_path: str,
        auth_service: AuthService,
    ):
        self.current_user = current_user
        self.classes_path = classes_path
        self.enrollments_path = enrollments_path
        self.students_path = students_path
        self.auth_service = auth_service

    def run(self):
        while True:
            print("\n=== Lecturer Menu ===")
            print("1. View my classes")
            print("2. View students in a class")
            print("3. Change password")
            print("0. Logout")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.view_my_classes()
            elif choice == "2":
                self.view_students_in_class()
            elif choice == "3":
                self.change_password()
            elif choice == "0":
                print("Logging out...")
                break
            else:
                print("Invalid choice.")

    def _load_classes(self):
        data = JSONStorage.load_list(self.classes_path)
        return [ClassSection.from_dict(d) for d in data]

    def _load_enrollments(self):
        data = JSONStorage.load_list(self.enrollments_path)
        return [Enrollment.from_dict(d) for d in data]

    def _load_students(self):
        data = JSONStorage.load_list(self.students_path)
        return [Student.from_dict(d) for d in data]

    def view_my_classes(self):
        classes = self._load_classes()
        my_classes = [c for c in classes if c.lecturer_id == self.current_user.user_id]
        print("\n--- My Classes ---")
        if not my_classes:
            print("No classes assigned.")
            return
        for c in my_classes:
            print(
                f"Class ID: {c.class_id} | Course ID: {c.course_id} | Max: {c.maxStudents} | Registered: {c.registeredStudents}"
            )

    def view_students_in_class(self):
        class_id = int(input("Enter class ID: ").strip())
        enrollments = self._load_enrollments()
        students = self._load_students()
        student_ids = [e.student_id for e in enrollments if e.class_id == class_id]
        print("\n--- Students in class ---")
        for s in students:
            if s.student_id in student_ids:
                print(f"Student ID: {s.student_id}")

    def change_password(self):
        old_pw = input("Old password: ")
        new_pw = input("New password: ")
        cf_pw = input("Confirm new password: ")
        self.auth_service.change_password(
            self.current_user.user_id, old_pw, new_pw, cf_pw
        )
        print("Password changed.")
