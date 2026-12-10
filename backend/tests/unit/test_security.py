from datetime import timedelta

import jwt
import pytest

from app.core.errors import AppError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_is_not_plaintext_and_verifies():
    hashed = hash_password("s3cret-pass")
    assert hashed != "s3cret-pass"
    assert verify_password("s3cret-pass", hashed)


def test_wrong_password_does_not_verify():
    assert not verify_password("wrong", hash_password("s3cret-pass"))


def test_same_password_gets_different_salts():
    assert hash_password("same-pass-1") != hash_password("same-pass-1")


def test_token_round_trip_carries_subject_and_role():
    token = create_access_token(user_id=7, role="admin")
    claims = decode_access_token(token)
    assert claims["sub"] == "7"
    assert claims["role"] == "admin"


def test_expired_token_is_rejected():
    token = create_access_token(user_id=1, role="user", expires_delta=timedelta(seconds=-1))
    with pytest.raises(AppError) as exc:
        decode_access_token(token)
    assert exc.value.status_code == 401


def test_tampered_token_is_rejected():
    token = create_access_token(user_id=1, role="user")
    with pytest.raises(AppError):
        decode_access_token(token + "x")
