from datetime import datetime, timedelta, timezone
from security import SECRET_KEY, ALGORITHM
from fastapi.testclient import TestClient
from main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import jwt
from database import Base,get_db
import models
import pytest
from security import create_refresh_token, verify_access_token,hash_password,create_access_token

TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def get_auth_headers():
    register_response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "Password123"
        }
    )

    print("REGISTER:", register_response.status_code)

    response = client.post(
        "/auth/login",
        json={
            "email": "testuser@example.com",
            "password": "Password123"
        }
    )

    print("LOGIN:", response.status_code)
    print("LOGIN RESPONSE:", response.json())

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}

def get_admin_headers():
    db = TestingSessionLocal()

    admin = models.User(
        username="admin",
        email="admin@example.com",
        hashed_password=hash_password("Password123"),
        role="admin"
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    token = create_access_token({"sub": str(admin.id)})

    db.close()

    return {"Authorization": f"Bearer {token}"}


def test_home():
    response = client.get("/")
    assert response.status_code == 200

def test_get_developers():
    headers = get_auth_headers()

    response = client.get(
        "/db/developers?page=1&limit=2",
        headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    print("GET response:", data)
    assert isinstance(data["developers"], list)

def test_add_developer():
    new_developer = {
        "name": "Ravi",
        "skill": "Python",
        "experience": 3
    }

    headers = get_auth_headers()
    response = client.post(
           "/db/developers",
           json=new_developer,
           headers=headers
       )

    assert response.status_code == 200

def test_duplicate_developer():
    developer = {
        "name": "Anish",
        "skill": "Python",
        "experience": 3
    }
    headers = get_auth_headers()
    first_response = client.post(
        "/db/developers",
        json=developer,
        headers=headers
    )

    second_response = client.post(
        "/db/developers",
        json=developer,
        headers=headers
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409

def test_invalid_developer():
    developer = {
        "name": " ",
        "skill": "Python",
        "experience": 3
    }
    headers = get_auth_headers()
    response = client.post(
        "/db/developers",
        json=developer,
        headers=headers
    )

    assert response.status_code == 422

def test_update_developer():
    developer = {
        "name": "Priya",
        "skill": "Angular",
        "experience": 3
    }

    headers = get_auth_headers()
    response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )

    assert response.status_code == 200

    developer_id = response.json()["developer"]["id"]

    updated_developer = {
        "name": "Priya",
        "skill": "Angular",
        "experience": 5
    }

    update_response = client.put(
        f"/db/developers/{developer_id}",
        json=updated_developer,
        headers=headers
    )

    assert update_response.status_code == 200

    assert update_response.json()["developer"]["experience"] == updated_developer['experience']

def test_delete_developer():
    developer = {
        "name": "Rahul",
        "skill": "Python",
        "experience": 4
    }
    headers = get_admin_headers()
    response = client.post(
        "/db/developers",
        json=developer,
        headers=headers
    )

    assert response.status_code == 200

    developer_id = response.json()["developer"]["id"] 

    delete_response = client.delete(
        f"/db/developers/{developer_id}",
        headers=headers
    )

    assert delete_response.status_code == 200

    get_response = client.get("/db/developers",headers=headers)
    assert get_response.status_code == 200

    developers = get_response.json()["developers"]

    developer_ids = [developer["id"] for developer in developers]

    assert developer_id not in developer_ids

def test_delete_nonexistent_developer():
    headers = get_admin_headers()
    response = client.delete(
        "/db/developers/99999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Developer not found"


def test_empty_database():
    headers = get_auth_headers()

    response = client.get(
        "/db/developers",
        headers=headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["developers"] == []
    assert data["total_records"] == 0
    assert data["total_pages"] == 0

def test_pagination():
    headers = get_auth_headers()

    response = client.get(
        "/db/developers?page=1&limit=2",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 1
    assert data["limit"] == 2
    assert len(data["developers"]) <= 2

@pytest.mark.parametrize("page, limit", [
    (0, 5),
    (-1, 5),
    (1, 0),
    (1, -1),
    (1, 101)
])
def test_invalid_pagination(page, limit):
    headers = get_auth_headers()

    response = client.get(
        f"/db/developers?page={page}&limit={limit}",
        headers=headers
    )

    assert response.status_code == 422


def test_pagination_records():
    names = ["Ravi", "Priya", "Rahul", "Divya", "Arjun"]
    headers = get_auth_headers()
    # Create all five developers
    for name in names:
        response = client.post(
            "/db/developers",
            json={
                "name": name,
                "skill": "Angular",
                "experience": 3
            },
            headers=headers
        )

        assert response.status_code == 200

    # Test page 1
    response = client.get("/db/developers?page=1&limit=2",headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] == 5
    assert data["total_pages"] == 3

    developer_names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert developer_names == ["Ravi", "Priya"]

    # Test page 2
    response = client.get("/db/developers?page=2&limit=2",headers=headers)

    assert response.status_code == 200

    data = response.json()

    developer_names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert developer_names == ["Rahul", "Divya"]
    assert data["page"] == 2

    print(response.status_code, response.json())

    response = client.get("/db/developers?page=3&limit=2",headers=headers)

    assert response.status_code == 200

    data = response.json()

    developer_names = [
       developer["name"]
       for developer in data["developers"]
    ]

    assert developer_names == ["Arjun"]
    assert data["page"] == 3
    assert data["total_records"] == 5
    assert data["total_pages"] == 3
    assert len(data["developers"]) == 1

    response = client.get("/db/developers?page=4&limit=2",headers=headers)

    assert response.status_code == 200

    data = response.json()

    assert data["developers"] == []
    assert data["total_records"] == 5
    assert data["total_pages"] == 3
    assert data["page"] == 4

    response = client.get(
    "/db/developers?search=Ra&page=1&limit=1",headers=headers
)

    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] == 2
    assert data["total_pages"] == 2
    assert data["page"] == 1
    assert len(data["developers"]) == 1
    assert data["developers"][0]["name"] == "Ravi"

    response = client.get(
    "/db/developers?search=Ra&page=2&limit=1",headers=headers
)

    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] == 2
    assert data["total_pages"] == 2
    assert data["page"] == 2
    assert len(data["developers"]) == 1
    assert data["developers"][0]["name"] == "Rahul"

    response = client.get(
    "/db/developers?search=React&page=1&limit=2",headers=headers
)

    assert response.status_code == 200

    data = response.json()

    assert data["developers"] == []
    assert data["total_records"] == 0
    assert data["total_pages"] == 0
    assert data["page"] == 1


def test_sort_experience_ascending():
    developers = [
        {"name": "Ravi", "skill": "Angular", "experience": 5},
        {"name": "Priya", "skill": "Python", "experience": 2},
        {"name": "Anish", "skill": "Java", "experience": 7}
    ]
    headers = get_auth_headers()
    for developer in developers:
        response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )

        assert response.status_code == 200

    response = client.get(
    "/db/developers?sort_by=experience&sort_order=asc",
    headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    experiences = [
        developer["experience"]
        for developer in data["developers"]
    ]

    assert data["total_records"] == 3
    assert experiences == sorted(experiences)

def test_sort_experience_descending():
    developers = [
        {"name": "Ravi", "skill": "Angular", "experience": 5},
        {"name": "Priya", "skill": "Python", "experience": 2},
        {"name": "Anish", "skill": "Java", "experience": 7}
    ]
    headers = get_auth_headers()
    for developer in developers:
        response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )
        assert response.status_code == 200

    response = client.get(
        "/db/developers?sort_by=experience&sort_order=desc",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    experiences = [
        developer["experience"]
        for developer in data["developers"]
    ]

    assert data["total_records"] == 3
    assert experiences == [7, 5, 2]


@pytest.mark.parametrize("sort_by, expected", [
    ("name", ["Anish", "Priya", "Ravi"]),
    ("skill", ["Angular", "Java", "Python"])
])
def test_sort_columns(sort_by, expected):
    developers = [
        {"name": "Ravi", "skill": "Angular", "experience": 5},
        {"name": "Priya", "skill": "Python", "experience": 2},
        {"name": "Anish", "skill": "Java", "experience": 7}
    ]
    headers = get_auth_headers()
    for developer in developers:
        response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )
        assert response.status_code == 200

    response = client.get(
        f"/db/developers?sort_by={sort_by}&sort_order=asc",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    actual = [
        developer[sort_by]
        for developer in data["developers"]
    ]

    assert data["total_records"] == 3
    assert actual == expected


@pytest.mark.parametrize("sort_by, sort_order, expected", [
    ("salary", "asc", "Invalid sorting column"),
    ("experience", "random", "Invalid sorting order")
])
def test_invalid_sorting(sort_by, sort_order, expected):
    headers = get_auth_headers()
    response = client.get(
        f"/db/developers?sort_by={sort_by}&sort_order={sort_order}", 
        headers=headers
    )

    assert response.status_code == 400

    data = response.json()

    assert data["detail"] == expected

def test_sorting_with_pagination():
    developers = [
        {"name": "Ravi", "skill": "Angular", "experience": 5},
        {"name": "Priya", "skill": "Python", "experience": 2},
        {"name": "Rahul", "skill": "Java", "experience": 7},
        {"name": "Divya", "skill": "React", "experience": 4},
        {"name": "Arjun", "skill": "Angular", "experience": 3}
    ]
    headers = get_auth_headers()
    # Create developers
    for developer in developers:
        response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )

        assert response.status_code == 200

    # Sort by name ascending and request page 1
    response = client.get(
        "/db/developers?page=1&limit=2&sort_by=name&sort_order=asc",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert names == ["Arjun", "Divya"]
    assert data["total_records"] == 5
    assert data["total_pages"] == 3
    assert data["page"] == 1

    # Request page 2
    response = client.get(
        "/db/developers?page=2&limit=2&sort_by=name&sort_order=asc",
         headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert names == ["Priya", "Rahul"]
    assert data["page"] == 2

    # Request page 3
    response = client.get(
        "/db/developers?page=3&limit=2&sort_by=name&sort_order=asc",
         headers=headers
    )

    assert response.status_code == 200
    print("POST STATUS:", response.status_code)
    print("POST RESPONSE:", response.json())

    data = response.json()

    names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert names == ["Ravi"]
    assert data["page"] == 3
    assert len(data["developers"]) == 1

def test_search_sorting_with_pagination():
    developers = [
        {"name": "Ravi", "skill": "Angular", "experience": 5},
        {"name": "Priya", "skill": "Python", "experience": 2},
        {"name": "Rahul", "skill": "Java", "experience": 7},
        {"name": "Divya", "skill": "React", "experience": 4},
        {"name": "Arjun", "skill": "Angular", "experience": 3},
        {"name": "Kiran", "skill": "Angular", "experience": 8}
    ]
    headers = get_auth_headers()
    # Create developers
    for developer in developers:
        response = client.post(
            "/db/developers",
            json=developer,
            headers=headers
        )

        assert response.status_code == 200

    # Search Angular, sort experience descending, page 1
    response = client.get(
        "/db/developers?search=Angular&page=1&limit=2&sort_by=experience&sort_order=desc",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        developer["name"]
        for developer in data["developers"]
    ]

    experiences = [
        developer["experience"]
        for developer in data["developers"]
    ]

    assert names == ["Kiran", "Ravi"]
    assert experiences == [8, 5]
    assert data["total_records"] == 3
    assert data["total_pages"] == 2
    assert data["page"] == 1

    # Page 2
    response = client.get(
        "/db/developers?search=Angular&page=2&limit=2&sort_by=experience&sort_order=desc",
        headers=headers
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        developer["name"]
        for developer in data["developers"]
    ]

    assert names == ["Arjun"]
    assert data["total_records"] == 3
    assert data["total_pages"] == 2
    assert data["page"] == 2
    assert len(data["developers"]) == 1

def test_register_user():
    response = client.post(
        "/auth/register",
        json={
            "username": "sukanya",
            "email": "sukanya@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "sukanya"
    assert response.json()["email"] == "sukanya@example.com"
    assert response.json()["role"] == "user"
    assert "hashed_password" not in response.json()

def test_register_duplicate_user():
    user_data = {
        "username": "sukanya",
        "email": "sukanya@example.com",
        "password": "Password123"
    }

    first_response = client.post(
        "/auth/register",
        json=user_data
    )

    second_response = client.post(
        "/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "Username or email already exists"
    )

def test_register_password_is_hashed():
    password = "Password123"

    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": password
        }
    )

    assert response.status_code == 201

    db = TestingSessionLocal()

    try:
        saved_user = db.query(models.User).filter(
            models.User.username == "testuser"
        ).first()

        assert saved_user is not None
        assert saved_user.hashed_password != password
    finally:
        db.close()

def test_login_success():

    # Register user
    register_response = client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "loginuser@example.com",
            "password": "Password123"
        }
    )

    assert register_response.status_code == 201

    # Login with correct credentials
    login_response = client.post(
        "/auth/login",
        json={
            "email": "loginuser@example.com",
            "password": "Password123"
        }
    )

    assert login_response.status_code == 200

    data = login_response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password():

    # Register user
    client.post(
        "/auth/register",
        json={
            "username": "wrongpassuser",
            "email": "wrongpass@example.com",
            "password": "Password123"
        }
    )

    # Login with correct email but wrong password
    response = client.post(
        "/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Incorrect email or password"

def test_login_nonexistent_email():

    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Incorrect email or password"
    )

def test_login_invalid_email():

    response = client.post(
        "/auth/login",
        json={
            "email": "sukanya123",
            "password": "Password123"
        }
    )

    assert response.status_code == 422

def test_login_missing_password():

    response = client.post(
        "/auth/login",
        json={
            "email": "sukanya@example.com"
        }
    )

    assert response.status_code == 422

def test_login_missing_email():

    response = client.post(
        "/auth/login",
        json={
            "password": "sukanya123"
        }
    )

    assert response.status_code == 422

def test_login_empty_email():

    response = client.post(
        "/auth/login",
        json={
            "email": "",
            "password": "sukanya123"
        }
    )

    assert response.status_code == 422

def test_login_missing_both_fields():

    response = client.post(
        "/auth/login",
        json={
           
        }
    )

    assert response.status_code == 422

def test_login_same_error_for_wrong_password_and_unknown_email():

    client.post(
        "/auth/register",
        json={
            "username": "securityuser",
            "email": "security@example.com",
            "password": "Password123"
        }
    )

    wrong_password_response = client.post(
        "/auth/login",
        json={
            "email": "security@example.com",
            "password": "WrongPassword123"
        }
    )

    unknown_email_response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "Password123"
        }
    )

    assert wrong_password_response.status_code == 401
    assert unknown_email_response.status_code == 401

    assert (
        wrong_password_response.json()["detail"]
        == unknown_email_response.json()["detail"]
    )


def test_login_returns_valid_token():

    register_response = client.post(
        "/auth/register",
        json={
            "username": "jwtuser",
            "email": "jwtuser@example.com",
            "password": "Password123"
        }
    )

    assert register_response.status_code == 201

    user_id = register_response.json()["id"]

    response = client.post(
        "/auth/login",
        json={
            "email": "jwtuser@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    payload = verify_access_token(token)

    assert payload is not None
    assert payload["sub"] == str(user_id)
    assert response.json()["token_type"] == "bearer"


def test_get_current_user_with_valid_token():
    headers = get_auth_headers()
    # 1. Register a user
    register_response = client.post(
        "/auth/register",
        json={
            "username": "sukanya",
            "email": "sukanya@example.com",
            "password": "Password123"
        },
        headers=headers
    )

    assert register_response.status_code == 201

    # 2. Get the registered user's ID
    user_id = register_response.json()["id"]

    # 3. Generate a JWT token
    from security import create_access_token, get_current_user

    token = create_access_token(
        {"sub": str(user_id)}
    )

    # 4. Call get_current_user using the test database
    db = TestingSessionLocal()

    try:
       
        from fastapi.security import HTTPAuthorizationCredentials

        credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token
        )

        user = get_current_user(
         credentials=credentials,
         db=db
         )

        assert user.id == user_id
        assert user.email == "sukanya@example.com"

    finally:
        db.close()

def test_get_current_user_with_invalid_token():

    from security import get_current_user
    from fastapi import HTTPException
    from fastapi.security import HTTPAuthorizationCredentials

    db = TestingSessionLocal()

    try:
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="invalid.jwt.token"
        )

        with pytest.raises(HTTPException) as exc:
            get_current_user(
                credentials=credentials,
                db=db
            )

        assert exc.value.status_code == 401
        assert exc.value.detail == "Invalid or expired token"

    finally:
        db.close()


def test_get_current_user_when_user_not_found():

    from security import get_current_user, create_access_token
    from fastapi import HTTPException
    from fastapi.security import HTTPAuthorizationCredentials

    db = TestingSessionLocal()

    try:
        token = create_access_token({"sub": "999"})

        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=token
        )

        with pytest.raises(HTTPException) as exc:
            get_current_user(
                credentials=credentials,
                db=db
            )

        assert exc.value.status_code == 401
        assert exc.value.detail == "User not found"

    finally:
        db.close()


def test_create_developer_without_token():

    response = client.post(
        "/db/developers",
        json={
            "name": "Test User",
            "skill": "Python",
            "experience": 3
        }
    )

    assert response.status_code == 401

def test_update_developer_without_token():

    response = client.put(
        "/db/developers/1",
        json={
            "name": "Test Developer",
            "skill": "Python",
            "experience": 3
        }
    )

    assert response.status_code == 401

def test_normal_user_cannot_delete_developer():
    headers = get_auth_headers()

    response = client.post(
        "/db/developers",
        json={
            "name": "Test Developer",
            "skill": "Python",
            "experience": 3
        },
        headers=headers
    )

    print("POST STATUS:", response.status_code)
    print("POST RESPONSE:", response.json())

    assert response.status_code == 200, response.json()
    developer_id = response.json()["developer"]["id"]

    response = client.delete(
        f"/db/developers/{developer_id}",
        headers=headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

def test_refresh_access_token():

    # Register user
    client.post(
        "/auth/register",
        json={
            "username": "refreshuser",
            "email": "refresh@example.com",
            "password": "Password123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "email": "refresh@example.com",
            "password": "Password123"
        }
    )

    refresh_token = login_response.json()["refresh_token"]

    # Request a new access token
    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200
    assert response.json()["refresh_token"] != refresh_token
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

    db = TestingSessionLocal()

    db_token = db.query(models.RefreshToken).filter(
     models.RefreshToken.token == refresh_token
    ).first()

    assert db_token is not None
    assert db_token.is_revoked == True

    # Try using the original refresh token again
    reuse_response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert reuse_response.status_code == 401
    db.close()
    
   

def test_refresh_with_invalid_token():

   response = client.post(
       '/auth/refresh',
       json = {
           "refresh_token" : "fake-token"
       }
   )

   assert response.status_code == 401

def test_refresh_with_access_token():

    client.post(
        "/auth/register",
        json={
            "username": "refreshuser",
            "email": "refresh@example.com",
            "password": "Password123"
        }
    )

    # Login
    login_response = client.post(
        "/auth/login",
        json={
            "email": "refresh@example.com",
            "password": "Password123"
        }
    )

    access_token = login_response.json()["access_token"]

    response = client.post(
           '/auth/refresh',
           json = {
               "refresh_token" : access_token
           }
       )
    
    assert response.status_code == 401

def test_refresh_with_expired_token():
     
    expire = datetime.now(timezone.utc) - timedelta(days=1)
    
    token_data = ({
            "sub":"1",
            "exp": expire,
            "token_type": "refresh"
        })
     
    encoded_jwt = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
     )

    response = client.post(
            '/auth/refresh',
            json = {
                "refresh_token" : encoded_jwt
            }
    )
     
    assert response.status_code == 401


def test_empty_file_upload():

    response = client.post(
        "/uploads/",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf"
            )
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Empty file"


def test_invalid_pdf_signature():
    response = client.post(
        "/uploads/",
        files={
            "file": (
                "fake.pdf",
                b"This is just plain text",
                "application/pdf"
            )
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"

def test_invalid_png_signature():

    response = client.post(
        "/uploads/",
        files={
            "file": (
                "fake.png",
                b"This is just plain text",
                "image/png"
            )
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PNG file"

def test_invalid_jpeg_signature():
    response = client.post(
        "/uploads/",
        files={
            "file" : (
                "holiday.jpg",
                b"\x89PNG\r\n\x1a\n",
                "image/jpeg"
            )
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid JPEG file"

def test_invalid_content():
    response = client.post(
        "/uploads/",
        files={
            "file" : (
                "holiday.pdf",
                b"\xFF\xD8\xFF",
                "application/pdf"
            )
        },
        headers=get_auth_headers()
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"

def test_unsupported_file_extension():
    response = client.post(
            "/uploads/",
            files={
                "file" : (
                    "script.exe",
                    b"hello",
                    "application/octet-stream"
                )
            },
        headers=get_auth_headers()
        )
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file extension"

def test_file_too_large():
    response = client.post(
            "/uploads/",
            files={
                "file" : (
                    "large.pdf",
                    b"A" * (6 * 1024 * 1024),
                    "application/pdf"
                )
            },
        headers=get_auth_headers()
        )
    
    assert response.status_code == 413
    assert response.json()["detail"] == "File too large. Maximum size is 5 MB"

def test_duplicate_filenames():
    headers = get_auth_headers()
    # First upload
    response1 = client.post(
        "/uploads/",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4",
                "application/pdf"
            )
        },
        headers=headers
    )

    # Second upload – same filename
    response2 = client.post(
        "/uploads/",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4",
                "application/pdf"
            )
        },
        headers=headers
    )

    response1.json()["saved_filename"]
    response2.json()["saved_filename"]







