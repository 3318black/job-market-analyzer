import pytest
from app import create_app, db
from models.user import User

@pytest.fixture
def app():
    """Create a Flask app configured for testing."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


def test_register_success(client):
    """Test successful user registration."""
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.get_json()
    assert "data" in data
    assert data["data"]["email"] == "test@example.com"
    assert data["data"]["role"] == "user"
    assert "password_hash" not in data["data"]  # Should not expose password hash


def test_register_missing_fields(client):
    """Registration should fail if email or password is missing."""
    response = client.post("/api/auth/register", json={
        "email": "test@example.com"
    })
    assert response.status_code == 400
    assert "error" in response.get_json()

    response = client.post("/api/auth/register", json={
        "password": "password123"
    })
    assert response.status_code == 400


def test_register_invalid_email(client):
    """Registration should fail for malformed emails."""
    response = client.post("/api/auth/register", json={
        "email": "invalid-email",
        "password": "password123"
    })
    assert response.status_code == 400


def test_register_short_password(client):
    """Registration should fail for short passwords."""
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "123"
    })
    assert response.status_code == 400


def test_register_duplicate_email(client):
    """Registration should fail if email is already taken."""
    # Register first user
    client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })
    # Try duplicate
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password456"
    })
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "BAD_REQUEST"


def test_login_success(client):
    """Test successful login and token return."""
    # Register first
    client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })

    # Login
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "data" in data
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    assert data["data"]["user"]["email"] == "test@example.com"
    assert data["data"]["user"]["role"] == "user"
    assert "password_hash" not in data["data"]["user"]


def test_login_invalid_credentials(client):
    """Login should fail with wrong password or email."""
    # Register
    client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })

    # Wrong password
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401

    # Wrong email
    response = client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "password123"
    })
    assert response.status_code == 401


def test_protected_routes(client, app):
    """Test JWT access protection and role restriction."""
    # Register and login to get token
    client.post("/api/auth/register", json={
        "email": "user@example.com",
        "password": "password123"
    })
    login_resp = client.post("/api/auth/login", json={
        "email": "user@example.com",
        "password": "password123"
    })
    user_token = login_resp.get_json()["data"]["access_token"]

    # 1. Access protected route without token (Should fail 401)
    response = client.get("/api/test/protected")
    assert response.status_code == 401

    # 2. Access protected route with token (Should succeed 200)
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/test/protected", headers=headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["message"] == "Access granted"

    # 3. Access admin route as basic user (Should fail 403)
    response = client.get("/api/test/admin", headers=headers)
    assert response.status_code == 403
    assert response.get_json()["error"]["code"] == "FORBIDDEN"

    # 4. Access admin route as admin user
    with app.app_context():
        # Promote user to admin in DB
        admin_user = User.query.filter_by(email="user@example.com").first()
        admin_user.role = "admin"
        db.session.commit()

    # Re-login to get token with updated claims
    login_resp = client.post("/api/auth/login", json={
        "email": "user@example.com",
        "password": "password123"
    })
    admin_token = login_resp.get_json()["data"]["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Access admin route with admin token (Should succeed 200)
    response = client.get("/api/test/admin", headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["message"] == "Welcome Admin"
