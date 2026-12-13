from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class BookingCreate(BaseModel):
    event_id: int
    quantity: int = Field(ge=1)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    quantity: int
    price_snapshot: float
    total_amount: float
    status: str
    booked_at: datetime | None = None
    cancelled_at: datetime | None = None