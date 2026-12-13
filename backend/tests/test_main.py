
from uuid import uuid4

from fastapi.testclient import TestClient
from app.core.security import create_access_token
from app.main import app
from app.core.database import engine
from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking

client = TestClient(app)


def test_root_endpoint_returns_welcome_message():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to MOMENT - Event Booking Platform"
    }


def test_database_engine_is_configured():
    assert engine is not None
    assert engine.dialect.name == "sqlite"


def test_user_model_has_required_fields():
    user = User(
        name="Test User",
        email="test@example.com",
        hashed_password="hashed_password_value",
        role="user"
    )

    assert user.name == "Test User"
    assert user.email == "test@example.com"
    assert user.role == "user"


def test_event_model_has_required_fields():
    event = Event(
        event_code="MOMENT001",
        name="Music Festival",
        description="Live music event",
        venue="Chennai",
        category="Music",
        event_date=None,
        ticket_price=499.0,
        total_seats=100,
        available_seats=100,
        created_by=1
    )

    assert event.event_code == "MOMENT001"
    assert event.name == "Music Festival"
    assert event.ticket_price == 499.0
    assert event.total_seats == 100
    assert event.available_seats == 100


def test_booking_model_has_required_fields():
    booking = Booking(
        user_id=1,
        event_id=1,
        quantity=2,
        price_snapshot=499.0,
        total_amount=998.0,
        status="confirmed"
    )

    assert booking.user_id == 1
    assert booking.event_id == 1
    assert booking.quantity == 2
    assert booking.price_snapshot == 499.0
    assert booking.total_amount == 998.0
    assert booking.status == "confirmed"


def test_user_registration():
    email = f"gayathri_{uuid4().hex}@example.com"

    response = client.post(
        "/auth/register",
        json={
            "name": "Gayathri",
            "email": email,
            "password": "Test@12345"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Gayathri"
    assert data["email"] == email
    assert "hashed_password" not in data


def test_user_registration_rejects_duplicate_email():
    email = f"duplicate_{uuid4().hex}@example.com"

    first_response = client.post(
        "/auth/register",
        json={
            "name": "First User",
            "email": email,
            "password": "Test@12345"
        }
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/auth/register",
        json={
            "name": "Second User",
            "email": email,
            "password": "Test@12345"
        }
    )

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Email already registered"
def test_user_login_returns_access_token():
    email = f"login_{uuid4().hex}@example.com"
    password = "Test@12345"

    client.post(
        "/auth/register",
        json={
            "name": "Login User",
            "email": email,
            "password": password
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "name": "Login User",
            "email": email,
            "password": password
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == email
def test_user_login_rejects_wrong_password():
    email = f"wrong_{uuid4().hex}@example.com"

    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "Correct@123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "name": "Test User",
            "email": email,
            "password": "Wrong@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
def test_protected_route_returns_current_user():
    email = f"protected_{uuid4().hex}@example.com"
    password = "Test@12345"

    client.post(
        "/auth/register",
        json={
            "name": "Protected User",
            "email": email,
            "password": password
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "name": "Protected User",
            "email": email,
            "password": password
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == email
    assert response.json()["name"] == "Protected User"

def test_admin_can_create_event():
    from datetime import datetime, timedelta, timezone

    admin_email = f"admin_{uuid4().hex}@example.com"

    admin = User(
        name="Admin User",
        email=admin_email,
        hashed_password="temporary_hash",
        role="admin"
    )

    from app.core.database import SessionLocal
    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    response = client.post(
        "/events/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "event_code": f"MOMENT_{uuid4().hex[:8]}",
            "name": "Music Festival",
            "description": "Live music event",
            "venue": "Chennai",
            "category": "Music",
            "event_date": (
                datetime.now(timezone.utc) + timedelta(days=30)
            ).isoformat(),
            "ticket_price": 499.0,
            "total_seats": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Music Festival"
    assert response.json()["available_seats"] == 100

def test_duplicate_event_code_is_rejected():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    event_data = {
        "event_code": f"EVENT_{uuid4().hex[:8]}",
        "name": "Tech Conference",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "total_seats": 100
    }

    headers = {"Authorization": f"Bearer {token}"}

    first = client.post("/events/", json=event_data, headers=headers)
    second = client.post("/events/", json=event_data, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 400
    assert second.json()["detail"] == "Event code already exists"

def test_logged_in_user_can_list_upcoming_events():
    from datetime import datetime, timedelta, timezone

    user = User(
        name="Test User",
        email=f"user_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="user"
    )

    from app.core.database import SessionLocal
    db = SessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    user_id = user.id
    db.close()

    token = create_access_token(
        data={"sub": str(user_id), "role": "user"}
    )

    response = client.get(
        "/events/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_admin_can_update_event():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    event_data = {
        "event_code": f"UPDATE_{uuid4().hex[:8]}",
        "name": "Original Event",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "total_seats": 100
    }

    headers = {"Authorization": f"Bearer {token}"}

    created = client.post("/events/", json=event_data, headers=headers)
    event_id = created.json()["id"]

    response = client.put(
        f"/events/{event_id}",
        headers=headers,
        json={"name": "Updated Event"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Event"

def test_admin_can_delete_event():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    event_data = {
        "event_code": f"DELETE_{uuid4().hex[:8]}",
        "name": "Event to Delete",
        "venue": "Chennai",
        "category": "Music",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 300,
        "total_seats": 50
    }

    headers = {"Authorization": f"Bearer {token}"}

    created = client.post("/events/", json=event_data, headers=headers)
    event_id = created.json()["id"]

    response = client.delete(
        f"/events/{event_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Event deleted successfully"

    deleted = client.get(f"/events/{event_id}", headers=headers)
    assert deleted.status_code == 404

def test_normal_user_cannot_create_event():
    from app.core.database import SessionLocal

    user = User(
        name="Regular User",
        email=f"user_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="user"
    )

    db = SessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    user_id = user.id
    db.close()

    token = create_access_token(
        data={"sub": str(user_id), "role": "user"}
    )

    response = client.post(
        "/events/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "event_code": f"USER_{uuid4().hex[:8]}",
            "name": "Unauthorized Event",
            "venue": "Chennai",
            "category": "Music",
            "event_date": "2027-01-15T10:00:00",
            "ticket_price": 300,
            "total_seats": 50
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

def test_user_can_search_events_by_name():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    headers = {"Authorization": f"Bearer {token}"}

    event_data = {
        "event_code": f"SEARCH_{uuid4().hex[:8]}",
        "name": "Python Developer Meetup",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 400,
        "total_seats": 50
    }

    client.post("/events/", json=event_data, headers=headers)

    response = client.get(
        "/events/?name=Python",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        event["name"] == "Python Developer Meetup"
        for event in response.json()
    )

def test_user_can_filter_events_by_venue_and_category():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    headers = {"Authorization": f"Bearer {token}"}

    event_data = {
        "event_code": f"FILTER_{uuid4().hex[:8]}",
        "name": "Technology Meetup",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 400,
        "total_seats": 50
    }

    client.post("/events/", json=event_data, headers=headers)

    response = client.get(
        "/events/?venue=Chennai&category=Technology",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        event["name"] == "Technology Meetup"
        for event in response.json()
    )

def test_user_can_filter_events_by_price():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    headers = {"Authorization": f"Bearer {token}"}

    event_data = {
        "event_code": f"PRICE_{uuid4().hex[:8]}",
        "name": "Affordable Tech Event",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 400,
        "total_seats": 50
    }

    client.post("/events/", json=event_data, headers=headers)

    response = client.get(
        "/events/?min_price=300&max_price=500",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        event["name"] == "Affordable Tech Event"
        for event in response.json()
    )

def test_user_can_filter_events_by_date():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    headers = {"Authorization": f"Bearer {token}"}

    event_date = datetime.now(timezone.utc) + timedelta(days=30)

    event_data = {
        "event_code": f"DATE_{uuid4().hex[:8]}",
        "name": "Date Filter Event",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": event_date.isoformat(),
        "ticket_price": 400,
        "total_seats": 50
    }

    client.post("/events/", json=event_data, headers=headers)

    date_string = event_date.strftime("%Y-%m-%d")

    response = client.get(
        f"/events/?date={date_string}",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        event["name"] == "Date Filter Event"
        for event in response.json()
    )

def test_user_can_book_event_tickets():
    from datetime import datetime, timedelta, timezone
    from app.core.database import SessionLocal

    admin = User(
        name="Admin",
        email=f"admin_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="admin"
    )

    db = SessionLocal()
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_id = admin.id
    db.close()

    admin_token = create_access_token(
        data={"sub": str(admin_id), "role": "admin"}
    )

    event_data = {
        "event_code": f"BOOK_{uuid4().hex[:8]}",
        "name": "Booking Test Event",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "total_seats": 20
    }

    event_response = client.post(
        "/events/",
        json=event_data,
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    event_id = event_response.json()["id"]

    user = User(
        name="Booking User",
        email=f"user_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role="user"
    )

    db = SessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    user_id = user.id
    db.close()

    user_token = create_access_token(
        data={"sub": str(user_id), "role": "user"}
    )

    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"event_id": event_id, "quantity": 2}
    )

    assert response.status_code == 201
    assert response.json()["quantity"] == 2
    assert response.json()["price_snapshot"] == 500
    assert response.json()["total_amount"] == 1000
    assert response.json()["status"] == "confirmed"

# -----------------------------------------
# Additional Business Rule Tests
# -----------------------------------------

from datetime import datetime, timedelta, timezone
from app.core.database import SessionLocal


def create_test_user(role="user"):
    db = SessionLocal()
    user = User(
        name="Test User",
        email=f"test_{uuid4().hex}@example.com",
        hashed_password="temporary_hash",
        role=role
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    user_id = user.id
    db.close()

    token = create_access_token(
        data={"sub": str(user_id), "role": role}
    )
    return user_id, token


def create_test_event(admin_token, seats=5):
    event_data = {
        "event_code": f"TEST_{uuid4().hex[:8]}",
        "name": "Business Rule Test Event",
        "description": "Testing booking rules",
        "venue": "Chennai",
        "category": "Technology",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "ticket_price": 500,
        "total_seats": seats
    }

    response = client.post(
        "/events/",
        json=event_data,
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_booking_rejects_quantity_greater_than_available_seats():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token, seats=2)

    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"event_id": event_id, "quantity": 3}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough seats available"


def test_booking_rejects_past_event():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token)

    db = SessionLocal()
    event = db.query(Event).filter(Event.id == event_id).first()
    event.event_date = datetime.now(timezone.utc) - timedelta(days=1)
    db.commit()
    db.close()

    response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"event_id": event_id, "quantity": 1}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot book a past event"


def test_user_cannot_cancel_another_users_booking():
    _, admin_token = create_test_user("admin")
    _, first_user_token = create_test_user()
    _, second_user_token = create_test_user()

    event_id = create_test_event(admin_token)

    booking_response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {first_user_token}"},
        json={"event_id": event_id, "quantity": 1}
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {second_user_token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_user_cannot_cancel_booking_twice():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token)

    booking_response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"event_id": event_id, "quantity": 1}
    )

    booking_id = booking_response.json()["id"]
    headers = {"Authorization": f"Bearer {user_token}"}

    first_cancel = client.delete(
        f"/bookings/{booking_id}",
        headers=headers
    )

    second_cancel = client.delete(
        f"/bookings/{booking_id}",
        headers=headers
    )

    assert first_cancel.status_code == 200
    assert second_cancel.status_code == 400
    assert second_cancel.json()["detail"] == "Booking already cancelled"


def test_user_cannot_cancel_booking_after_event_starts():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token)

    booking_response = client.post(
        "/bookings/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"event_id": event_id, "quantity": 1}
    )

    booking_id = booking_response.json()["id"]

    db = SessionLocal()
    event = db.query(Event).filter(Event.id == event_id).first()
    event.event_date = datetime.now(timezone.utc) - timedelta(minutes=5)
    db.commit()
    db.close()

    response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Cannot cancel after the event has started"
    )


def test_normal_user_cannot_add_event_seats():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token)

    response = client.post(
        f"/events/{event_id}/seats?quantity=10",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"


def test_normal_user_cannot_delete_event():
    _, admin_token = create_test_user("admin")
    _, user_token = create_test_user()

    event_id = create_test_event(admin_token)

    response = client.delete(
        f"/events/{event_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
