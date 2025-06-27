import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_signup_success():
    response = client.post("/api/v1/user/signup", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "StrongPass1!"
    })
    assert response.status_code == 200
    assert "user_id" in response.json()

def test_signup_weak_password():
    response = client.post("/api/v1/user/signup", json={
        "username": "weakuser",
        "email": "weak@example.com",
        "password": "weak"
    })
    assert response.status_code == 422 or response.status_code == 400
    assert "Password must be at least 8 characters long" in response.text or "Password must" in response.text

def test_signup_invalid_email():
    response = client.post("/api/v1/user/signup", json={
        "username": "bademail",
        "email": "notanemail",
        "password": "StrongPass1!"
    })
    assert response.status_code == 422
    assert "value is not a valid email address" in response.text

def test_signup_duplicate_user():
    # First signup
    client.post("/api/v1/user/signup", json={
        "username": "dupeuser",
        "email": "dupe@example.com",
        "password": "StrongPass1!"
    })
    # Duplicate signup
    response = client.post("/api/v1/user/signup", json={
        "username": "dupeuser",
        "email": "dupe@example.com",
        "password": "StrongPass1!"
    })
    assert response.status_code == 400
    assert "Username or email already exists" in response.text

def test_login_success():
    # Ensure user exists
    client.post("/api/v1/auth/signup", json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "StrongPass1!"
    })
    response = client.post("/api/v1/auth/login", json={
        "email": "login@example.com",
        "password": "StrongPass1!"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password():
    client.post("/api/v1/auth/signup", json={
        "username": "wrongpassuser",
        "email": "wrongpass@example.com",
        "password": "StrongPass1!"
    })
    response = client.post("/api/v1/auth/login", json={
        "email": "wrongpass@example.com",
        "password": "WrongPassword1!"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.text

def test_login_nonexistent_user():
    response = client.post("/api/v1/auth/login", json={
        "email": "noone@example.com",
        "password": "StrongPass1!"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.text 