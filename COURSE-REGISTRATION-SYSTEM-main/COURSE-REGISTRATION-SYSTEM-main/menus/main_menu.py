from services.auth import AuthService, AuthError
from services.student_service import StudentService
from services.admin_manage import AdminManageService

from models.user import User
from models.student import Student
from models.lecturer import Lecturer
from models.admin import Admin

from menus.student_menu import StudentMenu
from menus.admin_menu import AdminMenu
from menus.lecturer_menu import LecturerMenu


class MainMenu:
    def __init__(
        self,
        users_path: str,
        admins_path: str,
        students_path: str,
        lecturers_path: str,
        courses_path: str,
        classes_path: str,
        enrollments_path: str,
        schedules_path: str,
        registration_period_path: str,
        completed_courses_path: str,
    ):
        self.users_path = users_path
        self.admins_path = admins_path
        self.students_path = students_path
        self.lecturers_path = lecturers_path
        self.courses_path = courses_path
        self.classes_path = classes_path
        self.enrollments_path = enrollments_path
        self.schedules_path = schedules_path
        self.registration_period_path = registration_period_path
        self.completed_courses_path = completed_courses_path

        # ----- services -----
        self.auth_service = AuthService(
            users_path=self.users_path,
            admins_path=self.admins_path,
            students_path=self.students_path,
            lecturers_path=self.lecturers_path,
        )

        self.registration_service = StudentService(
            students_path=self.students_path,
            courses_path=self.courses_path,
            classes_path=self.classes_path,
            enrollments_path=self.enrollments_path,
            schedules_path=self.schedules_path,
            registration_period_path=self.registration_period_path,
            completed_courses_path=self.completed_courses_path,
        )

        # ✅ truyền schedules_path vào admin service
        self.admin_service = AdminManageService(
            users_path=self.users_path,
            admins_path=self.admins_path,
            students_path=self.students_path,
            lecturers_path=self.lecturers_path,
            faculties_path="data/faculties.json",
            courses_path=self.courses_path,
            classes_path=self.classes_path,
            schedules_path=self.schedules_path,
        )

    # ==============================================================
    #                    MAIN MENU LOOP
    # ==============================================================

    def run(self):
        """Vòng lặp menu chính."""
        while True:
            print("\n=== Main Menu ===")
            print("1. Login")
            print("0. Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.login_flow()
            elif choice == "0":
                print("Exiting application...")
                break
            else:
                print("Invalid choice.")

    # ==============================================================
    #                       LOGIN FLOW
    # ==============================================================

    def login_flow(self):
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        try:
            user, role, profile = self.auth_service.login(username, password)
            print(f"Đăng nhập thành công. Vai trò: {role}")
            self.route_by_role(user, role, profile)
        except AuthError as e:
            print(f"Đăng nhập thất bại: {e}")
        except Exception as e:
            print(f"Lỗi: {e}")

    # ==============================================================
    #                    ROUTE BY ROLE
    # ==============================================================

    def route_by_role(self, user: User, role: str, profile: Admin | Student | Lecturer):
        if role == "student":
            menu = StudentMenu(
                self.registration_service, self.auth_service, user, profile
            )
            menu.run()
        elif role == "admin":
            menu = AdminMenu(self.admin_service, user)
            menu.run()
        elif role == "lecturer":
            menu = LecturerMenu(
                current_user=user,
                classes_path=self.classes_path,
                enrollments_path=self.enrollments_path,
                students_path=self.students_path,
                auth_service=self.auth_service,
            )
            menu.run()
        else:
            print("Unknown role.")
