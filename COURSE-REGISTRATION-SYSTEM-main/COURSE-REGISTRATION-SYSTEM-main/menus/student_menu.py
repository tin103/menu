from services.student_service import StudentService
from services.auth import AuthService
from utils.validator import ValidationError


class StudentMenu:
    def __init__(
        self,
        registration_service: StudentService,
        auth_service: AuthService,
        current_user,
        current_student,
    ):
        self.registration_service = registration_service
        self.auth_service = auth_service
        self.current_user = current_user
        self.current_student = current_student

    def run(self):
        while True:
            print("\n=== Student Menu ===")
            print("1. View Training Program")
            print("2. View Classes Of Course")
            print("3. Register Class")
            print("4. View Registered Classes")
            print("5. Cancel (Drop) Class")
            print("6. Change Password")
            print("0. Logout")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                self.viewTrainingProgram()
            elif choice == "2":
                self.viewOpenClasses()
            elif choice == "3":
                self.registerClass()
            elif choice == "4":
                self.viewRegisteredClasses()
            elif choice == "5":
                self.cancelClass()
            elif choice == "6":
                self.changePassword()
            elif choice == "0":
                print("Logging out...")
                break
            else:
                print("Invalid choice.")

    # UC 4.8
    def viewTrainingProgram(self):
        try:
            rows = self.registration_service.viewTrainingProgram(
                self.current_student.student_id
            )
            print("\n--- Training Program ---")
            if not rows:
                print("No courses available.")
                return

            for c in rows:
                pres = (
                    ", ".join(map(str, c["prerequisites"]))
                    if c["prerequisites"]
                    else "None"
                )
                print(
                    f"Course ID: {c['course_id']} | Name: {c['course_name']} | "
                    f"Credit: {c['credit']} | Prerequisites: {pres} | Status: {c['status']}"
                )
        except Exception as e:
            print(f"Lỗi: {e}")

    # UC 4.9
    def viewClassesOfCourse(self):
        try:
            course_id = int(input("Enter course ID to view classes: ").strip())
            classes = self.registration_service.viewClassesOfCourse(
                self.current_student.student_id, course_id
            )

            print("\n--- Classes Of Course ---")
            if not classes:
                print("No class available (or course already completed).")
                return

            for cl in classes:
                print(
                    f"Class ID: {cl['class_id']} | Course ID: {cl['course_id']} | "
                    f"Max: {cl['maxStudents']} | Registered: {cl['registeredStudents']} | "
                    f"Schedule: {cl['schedule']}"
                )
        except ValidationError as e:
            print(f"Không xem được: {e}")
        except Exception as e:
            print(f"Lỗi: {e}")

    # UC 4.10
    def registerClass(self):
        try:
            class_id = int(input("Enter class ID to register: ").strip())
            self.registration_service.registerClass(
                self.current_student.student_id, class_id
            )
            print("Đăng ký lớp thành công.")
        except ValidationError as e:
            print(f"Đăng ký thất bại: {e}")
        except Exception as e:
            print(f"Lỗi: {e}")

    # UC 4.11
    def viewRegisteredClasses(self):
        try:
            items = self.registration_service.viewRegisteredClasses(
                self.current_student.student_id
            )
            print("\n--- Registered Classes ---")
            if not items:
                print("Bạn chưa đăng ký lớp nào.")
                return

            for it in items:
                print(
                    f"Class ID: {it['class_id']} | Course ID: {it['course_id']} | "
                    f"Credit: {it['credit']} | Schedule: {it['schedule']}"
                )
        except Exception as e:
            print(f"Lỗi: {e}")

    # UC 4.12
    def cancelClass(self):
        try:
            class_id = int(input("Enter class ID to cancel/drop: ").strip())
            self.registration_service.cancelClass(
                self.current_student.student_id, class_id
            )
            print("Hủy đăng ký lớp thành công.")
        except ValidationError as e:
            print(f"Hủy thất bại: {e}")
        except Exception as e:
            print(f"Lỗi: {e}")

    def changePassword(self):
        old_pw = input("Old password: ")
        new_pw = input("New password: ")
        cf_pw = input("Confirm new password: ")
        try:
            self.auth_service.change_password(
                self.current_user.user_id, old_pw, new_pw, cf_pw
            )
            print("Đổi mật khẩu thành công.")
        except Exception as e:
            print(f"Đổi mật khẩu thất bại: {e}")

    def viewOpenClasses(self):
        try:
            rows = self.registration_service.viewOpenClasses(
                self.current_student.student_id
            )
            print("\n--- Open Classes (All Available) ---")
            if not rows:
                print("No open classes available.")
                return

            for r in rows:
                print(
                    f"Class ID: {r['class_id']} | Course: {r['course_id']} - {r['course_name']} | "
                    f"Credit: {r['credit']} | Max: {r['maxStudents']} | "
                    f"Registered: {r['registeredStudents']} | Schedule: {r['schedule']}"
                )
        except ValidationError as e:
            print(f"Không xem được: {e}")
        except Exception as e:
            print(f"Lỗi: {e}")
