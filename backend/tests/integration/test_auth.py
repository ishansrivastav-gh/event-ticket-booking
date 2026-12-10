from sqlalchemy import select

from app.models import User

VALID = {"name": "Asha Rao", "email": "asha@example.com", "password": "password123"}


def register(client, **overrides):
    return client.post("/api/auth/register", json={**VALID, **overrides})


def login(client, email=VALID["email"], password=VALID["password"]):
    return client.post("/api/auth/login", json={"email": email, "password": password})


class TestRegister:
    def test_creates_user_and_hides_password(self, client):
        response = register(client)
        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "asha@example.com"
        assert body["role"] == "user"
        assert "password" not in body and "password_hash" not in body

    def test_password_is_stored_hashed(self, client, db):
        register(client)
        user = db.scalar(select(User).where(User.email == "asha@example.com"))
        assert user.password_hash != VALID["password"]

    def test_cannot_self_assign_admin_role(self, client):
        response = register(client, role="admin")
        assert response.status_code == 201
        assert response.json()["role"] == "user"

    def test_duplicate_email_is_rejected_case_insensitively(self, client):
        register(client)
        response = register(client, email="ASHA@Example.com")
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "EMAIL_EXISTS"

    def test_short_password_is_rejected(self, client):
        response = register(client, password="short")
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"

    def test_invalid_email_is_rejected(self, client):
        assert register(client, email="not-an-email").status_code == 422


class TestLogin:
    def test_returns_bearer_token_and_user(self, client):
        register(client)
        response = login(client)
        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert body["access_token"]
        assert body["user"]["email"] == "asha@example.com"

    def test_wrong_password_is_unauthorized(self, client):
        register(client)
        response = login(client, password="wrong-password")
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "UNAUTHORIZED"

    def test_unknown_email_gives_same_error_as_wrong_password(self, client):
        register(client)
        unknown = login(client, email="ghost@example.com")
        wrong = login(client, password="wrong-password")
        assert unknown.status_code == wrong.status_code == 401
        assert unknown.json() == wrong.json()  # no user enumeration


class TestCurrentUser:
    def test_requires_token(self, client):
        response = client.get("/api/auth/me")
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "UNAUTHORIZED"

    def test_returns_profile_for_valid_token(self, client):
        register(client)
        token = login(client).json()["access_token"]
        response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["email"] == "asha@example.com"

    def test_garbage_token_is_unauthorized(self, client):
        response = client.get("/api/auth/me", headers={"Authorization": "Bearer not.a.jwt"})
        assert response.status_code == 401
