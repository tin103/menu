import hashlib
import hmac


class Security:
    """
    Hash/verify password giống format đang dùng trong data/users.json:
    passwordHash = SHA256(plain)
    """

    @staticmethod
    def hash(plain_text: str) -> str:
        if plain_text is None:
            raise ValueError("plain_text must not be None")
        return hashlib.sha256(plain_text.encode("utf-8")).hexdigest()

    @classmethod
    def verify(cls, plain_text: str, hashed_value: str) -> bool:
        if plain_text is None or hashed_value is None:
            return False
        calculated = cls.hash(plain_text)
        return hmac.compare_digest(calculated, hashed_value)
