# MOMENT - Event Booking and Experience Management Platform

MOMENT is a web-based event booking platform that allows users to discover events, book tickets, and manage their reservations. Administrators can create, update, delete events, and manage ticket availability.

## Features

### User Features
- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- Search and filter events.
- Book event tickets.
- View personal bookings.
- Cancel bookings before the event starts.

### Admin Features
- Create events.
- Update event information.
- Delete events.
- Add seats to existing events.
- Manage event availability.

### Booking Business Rules
- Each event has a unique event code.
- Booking quantity must be at least one.
- Bookings cannot exceed available seats.
- Past events cannot be booked.
- Booking prices are stored as snapshots.
- Users can cancel only their own bookings.
- Cancellation is not allowed after an event starts.
- Cancelled bookings restore available seats.
- A booking cannot be cancelled twice.

## Technology Stack

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- Pydantic

**Frontend**
- React
- Vite
- JavaScript
- CSS
- Lucide React

**Testing**
- Pytest
- FastAPI TestClient

## Project Structure

```text
MOMENT/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── main.py
│   ├── tests/
│   │   └── test_main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── docs/
│   └── test-report.md
├── prompts/
├── screenshots/
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites
- Python 3.12 or compatible version
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd MOMENT
```

### 2. Backend setup

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
```

### 3. Start the backend

From the project root:

```cmd
uvicorn app.main:app --reload --app-dir backend
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 4. Frontend setup

Open another terminal:

```cmd
cd frontend
npm install
npm run dev
```

Frontend URL: http://localhost:5173

## Running Tests

From the project root with the virtual environment activated:

```cmd
pytest backend\tests -v
```

## Test Results

The backend test suite contains 28 passing tests.

The tests cover:
- Application and database configuration.
- User registration and authentication.
- Event creation and management.
- Event search and filtering.
- Booking creation and price snapshots.
- Seat availability validation.
- Booking cancellation rules.
- Admin authorization.

See `docs/test-report.md` for the test report.

## Screenshots

Application screenshots are available in the `screenshots/` directory:

1. Login page
2. Registration page
3. Events dashboard
4. My bookings
5. Admin event management

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/register | Register user |
| POST | /auth/login | Login |
| GET | /users/me | Current user |
| GET | /events/ | List and search events |
| POST | /events/ | Create event (Admin) |
| GET | /events/{id} | Event details |
| PUT | /events/{id} | Update event (Admin) |
| DELETE | /events/{id} | Delete event (Admin) |
| POST | /events/{id}/seats | Add seats (Admin) |
| POST | /bookings/ | Book tickets |
| GET | /bookings/ | View personal bookings |
| DELETE | /bookings/{id} | Cancel booking |

## My AI Usage

### AI Tools Used
- ChatGPT (OpenAI)

### How AI Was Used
ChatGPT was used during the development of MOMENT for:
- Understanding the assessment requirements and planning the application structure.
- Discussing REST API design and backend implementation using FastAPI.
- Writing and reviewing Python code and Pytest test cases.
- Debugging backend and frontend issues.
- Improving the React user interface and CSS styling.
- Reviewing project documentation and setup instructions.

### Reflection
AI assistance helped me understand unfamiliar concepts, identify errors faster, and improve my development workflow. I used it as a development assistant while running the application, reviewing the generated code, and verifying functionality through tests. This helped me complete the project more efficiently while learning about the implementation.

## Future Improvements

- Smart waitlist management.
- QR-based ticket verification.
- Event change notifications.
- Booking analytics.
