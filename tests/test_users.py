from app.passwords import pwd_context


def test_hashes_use_salt_and_verify():
    first  = pwd_context.hash("student-pass-123")
    second = pwd_context.hash("student-pass-123")
    assert first != second
    assert pwd_context.verify("student-pass-123", first)
    assert not pwd_context.verify("other-pass-123", first)


def test_registration_contract(client):
    body = {"email": "owner@example.com", "password": "student-pass-123"}
    response = client.post("/api/users", json=body)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "email"}
    assert response.json()["email"] == body["email"]

    duplicate = client.post("/api/users", json=body)
    assert duplicate.status_code == 409
    assert duplicate.json() == {"detail": "Email already registered"}

    invalid = client.post("/api/users", json={"email": "not-an-email", "password": "short"})
    assert invalid.status_code == 422