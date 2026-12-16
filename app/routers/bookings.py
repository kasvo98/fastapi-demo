from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.schemas.bookings import BookingIn, BookingOut
from app.models import Room, Booking, User
from app.dependencies import get_db, get_room_or_404
from app.booking_utils import to_db_utc, find_conflict
from datetime import timezone
from app.security import get_current_user


router = APIRouter()


def public_booking(booking: Booking) -> BookingOut:
    return BookingOut(
        id=booking.id, room_id=booking.room_id,
        starts_at=booking.starts_at.replace(tzinfo=timezone.utc),
        ends_at=booking.ends_at.replace(tzinfo=timezone.utc),
    )


@router.post("/{room_id}/bookings", status_code=status.HTTP_201_CREATED, response_model=BookingOut)
def create_booking(data: BookingIn, current_user: User = Depends(get_current_user), room: Room = Depends(get_room_or_404), db: Session = Depends(get_db)):
    if find_conflict(db, room.id, data.starts_at, data.ends_at):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking conflict")
    booking = Booking(
        room_id=room.id,
        user_id=current_user.id,
        starts_at=to_db_utc(data.starts_at),
        ends_at=to_db_utc(data.ends_at))
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return public_booking(booking)


@router.get("/{room_id}/bookings", response_model=list[BookingOut])
def list_bookings(room: Room = Depends(get_room_or_404), db: Session = Depends(get_db)):
    return db.scalars(select(Booking).where(Booking.room_id == room.id)).all()