from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.core.database import Base, engine
from app.models import User, Event, Booking
from fastapi import Depends
from app.api.dependencies import get_current_user
from app.models.user import User
from fastapi.middleware.cors import CORSMiddleware
from app.api.events import router as events_router
from app.api.bookings import router as bookings_router
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MOMENT",
    description="Event Booking and Experience Management Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
@app.get("/")
def root():
    return {
        "message": "Welcome to MOMENT - Event Booking Platform"
    }
@app.get("/users/me")
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }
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