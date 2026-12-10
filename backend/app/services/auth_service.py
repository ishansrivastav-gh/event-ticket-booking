"""Registration and login business rules."""
from app.core.errors import AppError
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.user_repository import UserRepository

# Used to burn comparable time when the email is unknown (blunts timing attacks).
_DUMMY_HASH = hash_password("dummy-password-for-timing")


def _normalize(email: str) -> str:
    return email.strip().lower()


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, name: str, email: str, password: str) -> User:
        email = _normalize(email)
        if self.users.get_by_email(email):
            raise AppError(409, "EMAIL_EXISTS", "An account with this email already exists")
        # Role is never taken from client input: new accounts are always "user".
        user = User(name=name.strip(), email=email, password_hash=hash_password(password), role="user")
        return self.users.add(user)

    def login(self, email: str, password: str) -> tuple[str, User]:
        user = self.users.get_by_email(_normalize(email))
        stored_hash = user.password_hash if user else _DUMMY_HASH
        password_ok = verify_password(password, stored_hash)
        if not user or not password_ok:
            raise AppError(401, "UNAUTHORIZED", "Invalid email or password")
        return create_access_token(user.id, user.role), user
