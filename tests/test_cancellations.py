from .auth_test_helpers import login_headers

def test_only_owner_can_cancel(client):
    owner = login_headers(client, "owner@example.com")
    stranger = login_headers(client, "stranger@example.com")
    room = client.post("/api/rooms", json={"name": "Alpha", "capacity": 6,
        "address": {"city": "Moscow", "street": "Test, 1"}})
    assert room.status_code == 201
    room_id = room.json()["id"]
    booked = client.post(f"/api/rooms/{room_id}/bookings", headers=owner,
        json={"starts_at": "2025-10-01T10:00:00Z", "ends_at": "2025-10-01T11:00:00Z"})
    assert booked.status_code == 201
    booking = booked.json()
    url = f"/api/bookings/{booking['id']}"
    assert client.delete(url).status_code == 401
    denied = client.delete(url, headers=stranger)
    assert denied.status_code == 403
    assert denied.json() == {"detail": "Forbidden"}
    assert client.get(f"/api/rooms/{room_id}/bookings").json() == [booking]
    cancelled = client.delete(url, headers=owner)
    assert cancelled.status_code == 204
    assert cancelled.content == b""
    assert client.get(f"/api/rooms/{room_id}/bookings").json() == []
    missing = client.delete(url, headers=owner)
    assert missing.status_code == 404
    assert missing.json() == {"detail": "Booking not found"}