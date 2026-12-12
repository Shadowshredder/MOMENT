
from fastapi import FastAPI

app = FastAPI(
    title="MOMENT",
    description="Event Booking and Experience Management Platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to MOMENT - Event Booking Platform"
    }
