from typing import Optional, Literal, Tuple, List

from models.user import User
from models.admin import Admin
from models.student import Student
from models.lecturer import Lecturer
from utils.json_storage import JSONStorage
from utils.security import Security
from utils.validator import ValidationError


Role = Literal["admin", "student", "lecturer"]


class AuthError(Exception):
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message)
        self.code = code or "AUTH_ERROR"


class AuthService:
    def __init__(
        self,
        users_path: str,
        admins_path: str,
        students_path: str,
        lecturers_path: str,
    ):
        self.users_path = users_path
        self.admins_path = admins_path
        self.students_path = students_path
        self.lecturers_path = lecturers_path

    # --- load helpers ---
    def _load_users(self) -> List[User]:
        data = JSONStorage.load_list(self.users_path)
        return [User.from_dict(d) for d in data]

    def _save_users(self, users: List[User]) -> None:
        JSONStorage.save_list(self.users_path, [u.to_dict() for u in users])

    def _load_admins(self) -> List[Admin]:
        data = JSONStorage.load_list(self.admins_path)
        return [Admin.from_dict(d) for d in data]

    def _load_students(self) -> List[Student]:
        data = JSONStorage.load_list(self.students_path)
        return [Student.from_dict(d) for d in data]

    def _load_lecturers(self) -> List[Lecturer]:
        data = JSONStorage.load_list(self.lecturers_path)
        return [Lecturer.from_dict(d) for d in data]

    def _find_user_by_username(self, username: str) -> Optional[User]:
        for u in self._load_users():
            if u.user_name == username:
                return u
        return None

    def _get_role_and_profile(
        self, user: User
    ) -> Tuple[Role, Optional[Admin | Student | Lecturer]]:
        uid = user.user_id
        admins = self._load_admins()
        for a in admins:
            if a.user_id == uid:
                return "admin", a
        students = self._load_students()
        for s in students:
            if s.user_id == uid:
                return "student", s
        lecturers = self._load_lecturers()
        for t in lecturers:
            if t.user_id == uid:
                return "lecturer", t
        raise AuthError(
            "Không xác định được vai trò người dùng.", code="ROLE_NOT_FOUND"
        )

    # --- public API ---

    def login(self, username: str, password: str):
        if not username or not password:
            raise AuthError(
                "Tên đăng nhập và mật khẩu không được để trống.", code="INVALID_INPUT"
            )

        user = self._find_user_by_username(username)
        if user is None:
            raise AuthError(
                "Sai tên đăng nhập hoặc mật khẩu.", code="INVALID_CREDENTIALS"
            )

        if not Security.verify(password, user.passwordHash):
            raise AuthError(
                "Sai tên đăng nhập hoặc mật khẩu.", code="INVALID_CREDENTIALS"
            )

        role, profile = self._get_role_and_profile(user)
        return user, role, profile

    def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str,
        confirm_password: str,
    ) -> None:
        if new_password != confirm_password:
            raise ValidationError(
                "Mật khẩu mới và xác nhận không khớp.",
                code="PASSWORD_CONFIRM_NOT_MATCH",
            )
        if len(new_password) < 6:
            raise ValidationError(
                "Mật khẩu mới phải có ít nhất 6 ký tự.", code="PASSWORD_TOO_WEAK"
            )

        users = self._load_users()
        target: Optional[User] = None
        for u in users:
            if u.user_id == user_id:
                target = u
                break
        if target is None:
            raise AuthError("Không tìm thấy tài khoản.", code="USER_NOT_FOUND")

        if not Security.verify(old_password, target.passwordHash):
            raise AuthError("Mật khẩu cũ không đúng.", code="INVALID_OLD_PASSWORD")

        target.passwordHash = Security.hash(new_password)
        self._save_users(users)
