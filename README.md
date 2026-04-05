# Finance Dashboard API

A backend API for a finance dashboard system with role-based access control (RBAC), built with FastAPI, SQLAlchemy, and SQLite.

---

## Tech Stack

- **Framework:** FastAPI
- **Database:** SQLite
- **ORM:** SQLAlchemy
- **Validation:** Pydantic
- **Testing:** Pytest
- **Rate Limiting:** SlowAPI

---

## Project Structure

```
finance-backend/
  app/
    main.py                  # App entry point, middleware, seeding
    core/
      config.py              # App settings and configuration
      security.py            # Security utilities (active user check, ownership)
      rbac.py                # Role-based access control logic
      limiter.py             # Rate limiter (defined once, reused across routes)
      logger.py              # Request and error logging
      constants.py           # Error constants (ERROR_NOT_FOUND, ERROR_FORBIDDEN)
      result.py              # ServiceResult class for clean error handling
    models/
      models.py              # Database models (User, Record, RecordType enum)
    schemas/
      schemas.py             # Pydantic schemas for request/response validation
    routes/
      users.py               # User management endpoints (HTTP handling only)
      records.py             # Financial record endpoints (HTTP handling only)
      summary.py             # Dashboard summary endpoint (HTTP handling only)
    services/
      user_service.py        # User business logic
      record_service.py      # Record business logic + ownership enforcement
    repositories/
      user_repository.py     # User database queries only
      record_repository.py   # Record database queries only (accepts filters dict)
    db/
      database.py            # Database connection and session management
    tests/
      test_rbac.py           # RBAC access control tests
      test_records.py        # Record CRUD + ownership tests
      test_users.py          # User management tests
      test_summary.py        # Summary endpoint tests
```

---

## Architecture

This project follows a strict 3-layer architecture:

```
Route Layer      -> HTTP handling only (request, response, status codes)
Service Layer    -> Business logic only (ownership, rules, decisions)
Repository Layer -> Database queries only (no business logic, accepts filters dict)
```

Key design decisions:
- Repository knows nothing about roles or admin logic
- Service computes filters and passes them to repository
- Routes only handle HTTP concerns
- ServiceResult class used for clean error propagation from service to route

---

## Roles and Permissions

| Permission    | Viewer | Analyst | Admin |
|---------------|--------|---------|-------|
| read          | YES    | YES     | YES   |
| summary       | NO     | YES     | YES   |
| write         | NO     | NO      | YES   |
| delete        | NO     | NO      | YES   |
| manage_users  | NO     | NO      | YES   |

Adding a new role only requires updating the permission map in rbac.py. No endpoint changes needed.

---

## Setup Instructions

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd finance-backend
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
uvicorn app.main:app --reload
```

### 5. Open API docs
```
http://localhost:8000/docs
```

---

## Default Users (Seeded Automatically)

When the app starts for the first time, 3 default users are created automatically:

| ID | Name         | Role    | Status |
|----|--------------|---------|--------|
| 1  | Admin User   | admin   | active |
| 2  | Analyst User | analyst | active |
| 3  | Viewer User  | viewer  | active |

---

## Authentication

This system uses mock authentication. Pass the user ID in every request header:

```
x-user-id: 1   -> admin (full access)
x-user-id: 2   -> analyst (read + summary)
x-user-id: 3   -> viewer (read only)
```

---

## API Endpoints

### Users
| Method | Endpoint        | Access | Description    |
|--------|-----------------|--------|----------------|
| GET    | /users/         | Admin  | Get all users  |
| GET    | /users/{id}     | Admin  | Get user by ID |
| POST   | /users/         | Admin  | Create user    |
| PUT    | /users/{id}     | Admin  | Update user    |
| DELETE | /users/{id}     | Admin  | Delete user    |

### Records
| Method | Endpoint          | Access               | Description      |
|--------|-------------------|----------------------|------------------|
| POST   | /records/         | Admin                | Create record    |
| GET    | /records/         | Viewer/Analyst/Admin | Get all records  |
| GET    | /records/{id}     | Viewer/Analyst/Admin | Get record by ID |
| PUT    | /records/{id}     | Admin                | Update record    |
| DELETE | /records/{id}     | Admin                | Delete record    |

### Summary
| Method | Endpoint    | Access        | Description           |
|--------|-------------|---------------|-----------------------|
| GET    | /summary/   | Analyst/Admin | Get dashboard summary |

---

## Filtering, Sorting and Pagination

GET /records/ supports the following query parameters:

| Parameter  | Description                    | Example        |
|------------|--------------------------------|----------------|
| type       | Filter by income or expense    | ?type=income   |
| category   | Filter by category             | ?category=food |
| start_date | Filter records from this date  | ?start_date=.. |
| end_date   | Filter records until this date | ?end_date=..   |
| sort_by    | Sort by date or amount         | ?sort_by=date  |
| order      | Sort order asc or desc         | ?order=asc     |
| limit      | Number of records (default 10) | ?limit=5       |
| offset     | Pagination offset (default 0)  | ?offset=10     |

---

## Summary Response Example

```json
{
  "total_income": 10000,
  "total_expense": 5000,
  "net_balance": 5000,
  "by_category": {
    "salary": 10000,
    "food": 2000,
    "rent": 3000
  },
  "recent_activity": [
    {
      "id": 1,
      "amount": 5000,
      "type": "income",
      "category": "salary",
      "date": "2026-04-05T00:00:00"
    }
  ]
}
```

---

## Data Access Rules

- Admin can access and manage all records regardless of ownership
- Non-admin users can only access their own records
- Inactive users are blocked from all operations
- Ownership is enforced in the service layer not the route layer
- Repository receives a filters dict and knows nothing about roles

---

## Running Tests

```bash
pytest app/tests/ -v
```

All 31 tests should pass covering:
- RBAC access control
- Record CRUD operations
- Ownership enforcement including negative test cases
- User management
- Summary endpoint and calculations

---

## Assumptions

- Authentication is mocked via x-user-id header
- Roles and permissions are predefined and centrally managed in rbac.py
- Admin has full access to all records regardless of ownership
- Non-admin users can only read and access their own records
- Inactive users are blocked from all operations
- SQLite is used for simplicity. Switching to PostgreSQL only requires changing DATABASE_URL in config.py
- Rate limiting is applied only on POST /records/ at 10 requests per minute
- Data resets on server restart since SQLite is used. This is expected behavior for a demo deployment

---

## Optional Enhancements Implemented

- Rate limiting on POST /records/ using SlowAPI (10 requests per minute)
- Request logging with timestamps, method, URL, status code, and response time
- 31 tests across RBAC, records, users, summary, and ownership
- Pagination, filtering, and sorting on GET /records/
- RecordType enum unified across model and schema for type safety
- Constants for error strings to avoid magic strings
- ServiceResult class for clean and scalable error propagation
- 3 layer architecture with clean separation (route, service, repository)
- Repository accepts filters dict so it contains zero business logic
- Indexes on user_id and date columns for better query performance
- DB config moved to settings via pydantic-settings
- Swagger UI available at /docs