# Parking Booking App — Backend

A parking slot booking system backend, similar to movie-ticket booking, built with **FastAPI**. Users can discover parking lots, check real-time slot availability, book and pay for a slot, and receive a QR code for entry.

## Features

- Slot booking with real-time availability and slot locking to prevent double booking
- JWT authentication with bcrypt password hashing
- OTP-based login and password reset flows
- Razorpay payment integration with signature verification
- QR code generation for confirmed bookings
- Admin management of parking lots and slots
- Database migrations with Alembic
- Clean, layered architecture: routes → services → models

## Tech Stack

- **Python 3.11, FastAPI, Uvicorn**
- **SQLAlchemy + Alembic** (PostgreSQL in production, SQLite for local development)
- **Pydantic** for request/response validation
- **JWT** authentication, **bcrypt** password hashing
- **Razorpay SDK** for payments
- **Redis** for slot locking

## Project Structure

```
backend/
├── app/
│   ├── api/routes/      # auth, booking, parking, payment, user endpoints
│   ├── core/            # configuration and security (JWT, hashing)
│   ├── db/              # database session and base models
│   ├── models/          # SQLAlchemy models (users, lots, slots, bookings, OTPs)
│   ├── services/        # booking and payment business logic
│   └── main.py          # FastAPI application entry point
├── alembic/             # database migrations
├── create_sample_data.py
└── requirements.txt
```

## Getting Started

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your own values
alembic upgrade head
uvicorn app.main:app --reload
```

API docs are then available at `http://127.0.0.1:8000/docs`.

## Environment Variables

See `backend/.env.example`: database and Redis URLs, JWT secret key, Razorpay credentials and Google Maps API key. No real credentials are committed to this repository.

## Author

**Shubham Chaudhary** — Senior Software Developer | Generative AI & Full Stack
[LinkedIn](https://www.linkedin.com/in/shubham-chaudhary-shubhamch08/) · [GitHub](https://github.com/shubhamch09)
