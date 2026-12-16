from app.passwords import pwd_context
from app.models import User
from app.database import get_db


def test_login_success_and_rejections(client):
    body = {"email": "owner@example.com", "password": "student-pass-123"}
    registered = client.post("/api/users", json=body)
    assert registered.status_code == 201
    response = client.post("/api/auth/login", json=body)
    assert response.status_code == 200
    assert set(response.json()) == {"access_token", "token_type"}
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"].count(".") == 2
    for email, password in [(body["email"], "other-pass-123"), ("missing@example.com", body["password"])]:
        rejected = client.post("/api/auth/login", json={"email": email, "password": password})
        assert rejected.status_code == 401
        assert rejected.json() == {"detail": "Invalid email or password"}