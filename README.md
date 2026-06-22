# 📚 Library Management API

A production-style Library Management System built with **FastAPI**, **PostgreSQL**, **SQLAlchemy**, and **Docker**.

## Features

- 🔐 JWT Authentication
- 👤 Role-Based Access Control (Admin/User)
- 📖 Book Management (CRUD)
- 📚 Borrow & Return Books
- ⏰ Due Date Tracking
- 📧 Automatic Email Reminders for Overdue Books
- 📝 Book Reservation System
- 🗄️ PostgreSQL Database
- 🔄 Alembic Database Migrations
- 🐳 Docker & Docker Compose Support

---

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pydantic
- JWT Authentication
- APScheduler
- FastAPI-Mail
- Docker

---

## Project Structure

```
app/
├── core/
├── dependencies/
├── models/
├── routes/
├── schemas/
├── services/
├── tasks/
└── utils/

alembic/
tests/
```

---

## Run with Docker

```bash
docker compose up --build
```

Swagger UI:

```
http://localhost:8000/docs
```

---

## Environment Variables

Create a `.env` file using `.env.example`.

---

## Future Improvements

- Unit Tests
- Integration Tests
- Redis Caching
- Rate Limiting
- CI/CD
- Deployment