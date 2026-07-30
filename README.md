# Books API

A RESTful API for managing books and reviews, built while following the [FastAPI Beyond CRUD](https://www.youtube.com/watch?v=TO4aQ3ghFOc&t=43921s) YouTube course by Ssali Jonathan, with additional features and tests.

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL (async via SQLModel + asyncpg)
- **Migrations:** Alembic
- **Cache / Task Queue:** Redis
- **Background Tasks:** Celery
- **Task Monitoring:** Flower
- **Email:** fastapi-mail (Gmail SMTP)
- **Auth:** JWT (access + refresh tokens), email verification
- **Tests:** pytest

## Features

- User registration with email verification
- JWT authentication (access + refresh tokens)
- Token revocation via Redis blocklist
- Role-based access control (admin / user)
- Full CRUD for books and reviews
- Background email sending via Celery
- Password reset via email link
- Request logging middleware
- CORS and TrustedHost middleware
- Custom exception handling
- API tests with pytest + mocks

## Project Structure

```
course_youtube/
├── books/                  # Main application package
│   ├── __init__.py         # FastAPI app, router registration
│   ├── config.py           # Settings (reads from .env)
│   ├── errors.py           # Custom exceptions + handlers
│   ├── middleware.py       # Logging, CORS, TrustedHost
│   ├── mail.py             # Email config + helpers
│   ├── celery_tasks.py     # Celery task definitions
│   ├── auth/               # Auth routes, service, dependencies, JWT utils
│   ├── main_folder/        # Books routes and service
│   ├── reviews/            # Reviews routes and service
│   ├── db/                 # DB engine, session, models, Redis
│   └── tests/              # pytest tests
├── migrations/             # Alembic migration versions
├── alembic.ini             # Alembic config
├── pyproject.toml          # pytest config
└── requirements.txt        # Python dependencies
```

## Prerequisites

- Python 3.11+
- PostgreSQL running locally
- Redis running locally (or via Docker)

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/books-api.git
cd books-api
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp books/.env.example books/.env
```

Open `books/.env` and fill in your values:

```env
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/books_db
JWT_SECRET=any_long_random_string
JWT_ALGORITHM=HS256
REDIS_URL=redis://localhost:6379/0

MAIL_USERNAME=your_gmail_username
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM=your_email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_FROM_NAME=Books API
```

> **Gmail App Password:** Go to myaccount.google.com/apppasswords, enable 2-Step Verification, generate an app password. Your regular Gmail password will NOT work.

### 5. Start Redis

```bash
docker run -d -p 6379:6379 redis
```

Or if Redis is installed locally: `redis-server`

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start the API server

```bash
fastapi dev books
```

API: http://localhost:8000
Swagger docs: http://localhost:8000/docs

### 8. Start the Celery worker (separate terminal, venv activated)

```bash
celery -A books.celery_tasks.c_app worker --loglevel=info --pool=solo
```

> `--pool=solo` is required on Windows. On Linux/Mac you can omit it.

### 9. (Optional) Flower - Celery task monitor

```bash
celery -A books.celery_tasks.c_app flower
```

Flower UI: http://localhost:5555

## Running Tests

```bash
pytest
```

## API Endpoints

### Auth /auth

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/signup | Register (sends verification email) |
| POST | /auth/login | Login, returns access + refresh tokens |
| GET | /auth/refresh_token | Get a new access token |
| GET | /auth/logout | Revoke current token |
| GET | /auth/verify_email/{token} | Verify email address |
| GET | /auth/me | Get current user profile |
| POST | /auth/password-reset-request | Request password reset email |
| POST | /auth/password-reset-confirm/{token} | Set new password |
| DELETE | /auth/delete_account | Delete current user account |

### Books /books

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /books/ | List all books |
| POST | /books/ | Create a book |
| GET | /books/{book_uid} | Get a book with its reviews |
| PATCH | /books/{book_uid} | Update a book |
| DELETE | /books/{book_uid} | Delete a book |
| GET | /books/user/{user_uid} | Get books by user |

### Reviews /reviews

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /reviews/ | List all reviews |
| POST | /reviews/book/{book_uid} | Add a review to a book |
| GET | /reviews/{review_uid} | Get a single review |
| DELETE | /reviews/{review_uid} | Delete a review |

## Environment Variables Reference

| Variable | Description |
|----------|-------------|
| DATABASE_URL | PostgreSQL connection string (asyncpg driver) |
| JWT_SECRET | Secret key for signing JWT tokens |
| JWT_ALGORITHM | JWT algorithm (HS256) |
| REDIS_URL | Redis connection URL |
| MAIL_USERNAME | Gmail username |
| MAIL_PASSWORD | Gmail App Password |
| MAIL_FROM | Sender email address |
| MAIL_PORT | SMTP port (587 for Gmail STARTTLS) |
| MAIL_SERVER | SMTP server hostname |
| MAIL_FROM_NAME | Display name shown in emails |

