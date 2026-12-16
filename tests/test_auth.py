from datetime import datetime, timedelta, timezone
import jwt
import pytest
from .auth_test_helpers import login_headers

@pytest.mark.parametrize("case", ["missing", "invalid", "expired", "no_exp", "bad_sub", "missing_user"])
def test_rejected_tokens(client, case): 
    key = "test-only-key-not-for-public-deploy" 
    payload = {"sub": "999999", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)} 
    headers = {}
    if case == "invalid": 
        headers = {"Authorization": "Bearer invalid.token.here"}
    elif case != "missing": 
        if case == "expired": 
            payload["exp"] = datetime.now(timezone.utc) - timedelta(minutes=1) 
        elif case == "no_exp":
             payload.pop("exp")
        elif case == "bad_sub": 
            payload["sub"] = 17 
        headers = {"Authorization": "Bearer " + jwt.encode(payload, key, algorithm="HS256")} 
    response = client.post("/api/rooms/999999/bookings", headers=headers, json={"starts_at": "2025-10-01T10:00:00Z", "ends_at": "2025-10-01T11:00:00Z"}) 
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"

def test_valid_token_creates_booking(client):
    headers = login_headers(client)
    created = client.post("/api/rooms", json={"name": "Alpha", "capacity": 6,
        "address": {"city": "Moscow", "street": "Test, 1"}})
    assert created.status_code == 201
    room_id = created.json()["id"]
    response = client.post(f"/api/rooms/{room_id}/bookings", headers=headers,
        json={"starts_at": "2025-10-01T10:00:00Z", "ends_at": "2025-10-01T11:00:00Z"})
    assert response.status_code == 201
    assert response.json()["room_id"] == room_id