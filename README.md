# 📋 TaskMaster — FastAPI CRUD Project

A **production-style** Task Management app built to showcase Python developer skills.

## 🏗️ Architecture (Business Pattern)

```
main.py              ← App entry point, ties everything together
│
├── routers/         ← HTTP endpoints (URLs). Thin layer — no logic here.
│   ├── auth_router.py    (POST /auth/register, /auth/login, /auth/logout)
│   └── task_router.py    (GET/POST/PUT/DELETE /tasks/)
│
├── services/        ← Business Logic. Makes decisions. Calls repositories.
│   ├── user_service.py
│   └── task_service.py
│
├── repositories/    ← Database queries. Only place that touches SQL.
│   ├── user_repository.py
│   └── task_repository.py
│
├── models/          ← SQLAlchemy models = database table definitions
│   └── models.py
│
├── schemas/         ← Pydantic schemas = request/response validation
│   └── schemas.py
│
└── core/            ← Shared utilities
    ├── database.py       (DB connection, session factory)
    ├── security.py       (password hashing, JWT tokens)
    └── dependencies.py   (FastAPI dependency injection)
```

**Request Flow:**
```
Browser → Router → Service → Repository → SQLite Database
                ↑ validates    ↑ business     ↑ SQL queries
                  (schemas)      logic
```

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn main:app --reload

# 3. Open in browser
http://localhost:8000

# 4. Explore the API docs (auto-generated!)
http://localhost:8000/docs
```

## ✅ Features

| Feature | Details |
|---|---|
| **Auth** | Register, Login, Logout with JWT (HTTP-only cookies) |
| **Passwords** | bcrypt hashed — never stored in plain text |
| **Tasks: Create** | POST /tasks/ |
| **Tasks: Read All** | GET /tasks/ with filters |
| **Tasks: Read One** | GET /tasks/{id} |
| **Tasks: Update** | PUT /tasks/{id} |
| **Tasks: Delete** | DELETE /tasks/{id} |
| **Stats** | GET /tasks/stats — dashboard counts |
| **Ownership** | Users can only access their own tasks |
| **Validation** | Pydantic validates all inputs automatically |
| **Database** | SQLite via SQLAlchemy ORM |

## 📚 Key Concepts Demonstrated

- **Repository Pattern** — separates DB queries from business logic
- **Service Layer** — all business rules live in one place
- **Dependency Injection** — FastAPI's `Depends()` for clean code
- **JWT Authentication** — stateless, secure sessions
- **Pydantic Validation** — type-safe request/response handling
- **SQLAlchemy ORM** — Python classes instead of raw SQL
- **Enum types** — controlled vocabulary for status/priority
- **HTTP status codes** — 201 Created, 401 Unauthorized, 403 Forbidden, 404 Not Found
