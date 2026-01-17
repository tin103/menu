from menus.main_menu import MainMenu


def main():
    USERS_PATH = "data/users.json"
    ADMINS_PATH = "data/admins.json"
    STUDENTS_PATH = "data/students.json"
    LECTURERS_PATH = "data/lecturers.json"
    COURSES_PATH = "data/courses.json"
    CLASSES_PATH = "data/classes.json"
    ENROLLMENTS_PATH = "data/enrollments.json"
    SCHEDULES_PATH = "data/schedules.json"
    registration_period_path = "data/registration_period.json"
    completed_courses_path = "data/completed_courses.json"

    main_menu = MainMenu(
        users_path=USERS_PATH,
        admins_path=ADMINS_PATH,
        students_path=STUDENTS_PATH,
        lecturers_path=LECTURERS_PATH,
        courses_path=COURSES_PATH,
        classes_path=CLASSES_PATH,
        enrollments_path=ENROLLMENTS_PATH,
        schedules_path=SCHEDULES_PATH,
        registration_period_path=registration_period_path,
        completed_courses_path=completed_courses_path,
    )
    main_menu.run()


if __name__ == "__main__":
    main()
