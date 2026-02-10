# Quickstart: Task API with JWT Authentication

**Feature**: Task API with JWT Authentication
**Date**: 2026-02-08

## Prerequisites

- **Python**: 3.11 or higher
- **PostgreSQL Database**: Neon Serverless PostgreSQL account (https://neon.tech)
- **pip**: Python package manager

## Setup

### 1. Install Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create `.env` file in `backend/` directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://username:password@ep-xxx.region.aws.neon.tech/dbname?sslmode=require

# Authentication Configuration
BETTER_AUTH_SECRET=your-jwt-secret-key

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# Application Settings
APP_ENV=development
LOG_LEVEL=INFO
```

### 3. Initialize Database

```bash
python -c "from app.database import init_db; init_db()"
```

### 4. Run Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Access

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Testing with curl

### Generate Test Token

```python
import jwt
from datetime import datetime, timezone, timedelta

secret = "your-jwt-secret-key"
user_id = "test-user-123"
payload = {
    "sub": user_id,
    "exp": datetime.now(timezone.utc) + timedelta(hours=1)
}
token = jwt.encode(payload, secret, algorithm="HS256")
print(token)
```

### Create Task

```bash
curl -X POST "http://localhost:8000/api/users/test-user-123/tasks" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "My first task", "status": "pending"}'
```

### List Tasks

```bash
curl -X GET "http://localhost:8000/api/users/test-user-123/tasks" \
  -H "Authorization: Bearer <token>"
```

### Update Task

```bash
curl -X PUT "http://localhost:8000/api/users/test-user-123/tasks/1" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

### Delete Task

```bash
curl -X DELETE "http://localhost:8000/api/users/test-user-123/tasks/1" \
  -H "Authorization: Bearer <token>"
```

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | Neon PostgreSQL connection string |
| `BETTER_AUTH_SECRET` | Yes | JWT signing secret |
| `CORS_ORIGINS` | Yes | Comma-separated allowed origins |
| `APP_ENV` | No | development or production |
| `LOG_LEVEL` | No | INFO, DEBUG, WARNING, ERROR |
