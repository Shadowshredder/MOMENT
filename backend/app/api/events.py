
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.api.dependencies import get_current_user, get_current_admin
from app.api.dependencies import get_current_user, get_current_admin
from app.models.user import User
router = APIRouter(prefix="/events", tags=["Events"])


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    existing_event = db.query(Event).filter(
        Event.event_code == data.event_code
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )

    new_event = Event(
        event_code=data.event_code,
        name=data.name,
        description=data.description,
        venue=data.venue,
        category=data.category,
        event_date=data.event_date,
        ticket_price=data.ticket_price,
        total_seats=data.total_seats,
        available_seats=data.total_seats,
        created_by=admin.id
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


@router.get("/", response_model=list[EventResponse])

@router.get("/", response_model=list[EventResponse])
def list_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Event).filter(
        Event.event_date > datetime.now(timezone.utc)
    )

    if name:
        query = query.filter(Event.name.ilike(f"%{name}%"))

    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    if date:
        query = query.filter(
            Event.event_date >= date.replace(hour=0, minute=0, second=0)
        )
        query = query.filter(
            Event.event_date < date.replace(
                hour=0, minute=0, second=0
            ) + timedelta(days=1)
        )

    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.event_date).all()



@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    updates = data.model_dump(exclude_unset=True)

    if "total_seats" in updates:
        booked_seats = event.total_seats - event.available_seats

        if updates["total_seats"] < booked_seats:
            raise HTTPException(
                status_code=400,
                detail="Total seats cannot be less than booked seats"
            )

        event.available_seats = updates["total_seats"] - booked_seats

    for key, value in updates.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    db.delete(event)
    db.commit()

    return {"message": "Event deleted successfully"}
@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event
@router.post("/{event_id}/seats")
def add_event_seats(
    event_id: int,
    quantity: int = Query(ge=1),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    event.total_seats += quantity
    event.available_seats += quantity

    db.commit()
    db.refresh(event)

    return {
        "message": "Seats added successfully",
        "total_seats": event.total_seats,
        "available_seats": event.available_seats
    }
