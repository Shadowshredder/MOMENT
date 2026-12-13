
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def event_has_started(event):
    event_date = event.event_date
    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)
    return event_date <= datetime.now(timezone.utc)


@router.post("/", response_model=BookingResponse, status_code=201)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    event = db.query(Event).filter(Event.id == data.event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event_has_started(event):
        raise HTTPException(status_code=400, detail="Cannot book a past event")

    if data.quantity > event.available_seats:
        raise HTTPException(status_code=400, detail="Not enough seats available")

    booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        quantity=data.quantity,
        price_snapshot=event.ticket_price,
        total_amount=event.ticket_price * data.quantity,
        status="confirmed"
    )

    event.available_seats -= data.quantity
    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking


@router.get("/", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.booked_at.desc())
        .all()
    )


@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking already cancelled")

    event = db.query(Event).filter(Event.id == booking.event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event_has_started(event):
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel after the event has started"
        )

    event.available_seats += booking.quantity
    booking.status = "cancelled"
    booking.cancelled_at = datetime.now(timezone.utc)

    db.commit()

    return {"message": "Booking cancelled successfully"}
