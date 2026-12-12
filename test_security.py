from security import hash_password, verify_password
from security import create_access_token
import jwt
from security import SECRET_KEY, ALGORITHM
from security import verify_access_token
from datetime import datetime, timedelta, timezone

def test_password_hashing():
    password = "Python@123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

def test_create_access_token():
    user_data = {"sub": "sukanya"}

    token = create_access_token(user_data)

    assert isinstance(token, str)

    decoded = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert decoded["sub"] == "sukanya"
    assert "exp" in decoded

def test_verify_valid_token():
    token = create_access_token({"sub": "sukanya"})

    payload = verify_access_token(token)

    assert payload["sub"] == "sukanya"
    assert "exp" in payload

def test_verify_invalid_token():
    invalid_token = "invalid.token.value"

    try:
        verify_access_token(invalid_token)
        assert False, "Expected invalid token error"

    except ValueError as error:
        assert str(error) == "Invalid or expired token"


def test_verify_expired_token():
    expired_token = jwt.encode(
        {
            "sub": "sukanya",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    try:
        verify_access_token(expired_token)
        assert False, "Expected expired token error"

    except ValueError as error:
        assert str(error) == "Invalid or expired token"