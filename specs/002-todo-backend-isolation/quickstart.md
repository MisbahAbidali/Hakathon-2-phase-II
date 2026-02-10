# Quickstart: Core Todo Backend with User Isolation

**Feature**: Core Todo Backend with User Isolation
**Date**: 2026-02-08

## Prerequisites

Before starting, ensure you have the following installed:

- **Python**: 3.11 or higher
- **PostgreSQL Database**: Neon Serverless PostgreSQL account (https://neon.tech)
- **Git**: For cloning the repository
- **pip**: Python package manager (comes with Python)
- **virtualenv** (optional but recommended): For isolated Python environments

## Environment Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd phase-II
git checkout 002-todo-backend-isolation
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Requirements.txt Contents**:
```
fastapi>=0.109.0
sqlmodel>=0.0.14
pyjwt>=2.8.0
python-dotenv>=1.0.0
uvicorn[standard]>=0.27.0
asyncpg>=0.29.0
pydantic>=2.5.0
pytest>=7.4.0
pytest-asyncio>=0.21.0
httpx>=0.26.0
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# backend/.env

# Database Configuration
DATABASE_URL=postgresql://username:password@ep-example-123.us-east-2.aws.neon.tech/todo_db?sslmode=require

# JWT Configuration (shared secret with Better Auth)
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# CORS Configuration (frontend URL)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001

# Application Settings
APP_ENV=development
LOG_LEVEL=INFO
```

**Getting Neon Database URL**:
1. Sign up at https://neon.tech
2. Create a new project named "todo-backend"
3. Create a database named "todo_db"
4. Copy the connection string from the dashboard
5. Paste into `DATABASE_URL` in `.env`

**Generating JWT Secret**:
```bash
# Generate a secure random secret
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Important**: Never commit `.env` to version control. Add it to `.gitignore`.

### 5. Initialize Database

Run the database initialization script to create tables:

```bash
cd backend
python -c "from app.database import init_db; init_db()"
```

This will create the `tasks` table with all necessary indexes.

## Running the Application

### Development Server

Start the FastAPI development server with auto-reload:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Server will be available at**:
- API: http://localhost:8000
- Interactive API Docs (Swagger UI): http://localhost:8000/docs
- Alternative API Docs (ReDoc): http://localhost:8000/redoc
- OpenAPI Schema: http://localhost:8000/openapi.json

### Production Server

For production deployment, use Gunicorn with Uvicorn workers:

```bash
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Testing the API

### Using Interactive Docs (Swagger UI)

1. Open http://localhost:8000/docs in your browser
2. Click "Authorize" button
3. Enter JWT token in format: `Bearer <your-token>`
4. Try out the endpoints directly from the browser

### Using curl

**Create a Task**:
```bash
curl -X POST "http://localhost:8000/api/users/user-123/tasks" \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "status": "pending",
    "due_date": "2026-02-10T12:00:00Z"
  }'
```

**List All Tasks**:
```bash
curl -X GET "http://localhost:8000/api/users/user-123/tasks" \
  -H "Authorization: Bearer <your-jwt-token>"
```

**Get Single Task**:
```bash
curl -X GET "http://localhost:8000/api/users/user-123/tasks/1" \
  -H "Authorization: Bearer <your-jwt-token>"
```

**Update Task**:
```bash
curl -X PUT "http://localhost:8000/api/users/user-123/tasks/1" \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "is_completed": true
  }'
```

**Toggle Completion**:
```bash
curl -X PATCH "http://localhost:8000/api/users/user-123/tasks/1/complete" \
  -H "Authorization: Bearer <your-jwt-token>"
```

**Delete Task**:
```bash
curl -X DELETE "http://localhost:8000/api/users/user-123/tasks/1" \
  -H "Authorization: Bearer <your-jwt-token>"
```

### Using Python (httpx)

```python
import httpx
import asyncio

async def test_api():
    headers = {
        "Authorization": "Bearer <your-jwt-token>",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # Create task
        response = await client.post(
            "/api/users/user-123/tasks",
            json={
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "status": "pending"
            },
            headers=headers
        )
        print(f"Create: {response.status_code} - {response.json()}")

        # List tasks
        response = await client.get("/api/users/user-123/tasks", headers=headers)
        print(f"List: {response.status_code} - {response.json()}")

asyncio.run(test_api())
```

## Running Tests

### Run All Tests

```bash
cd backend
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Contract tests only
pytest tests/contract/

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html
```

### Test JWT Token Generation

For testing purposes, generate a valid JWT token:

```python
# test_utils/jwt_generator.py
import jwt
import time
from datetime import datetime, timedelta

def generate_test_token(user_id: str, secret: str, expires_in_hours: int = 1):
    """Generate a valid JWT token for testing"""
    payload = {
        "sub": user_id,  # Subject (user ID)
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(hours=expires_in_hours),  # Expiration
        "iat": datetime.utcnow(),  # Issued at
    }
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token

# Usage
if __name__ == "__main__":
    secret = "your-super-secret-jwt-key-change-this-in-production"
    token = generate_test_token("user-123", secret)
    print(f"Test JWT Token:\n{token}")
```

Run this script to generate a test token:
```bash
python test_utils/jwt_generator.py
```

## Common Issues & Troubleshooting

### Issue: Database Connection Failed

**Error**: `OperationalError: could not connect to server`

**Solution**:
1. Verify `DATABASE_URL` in `.env` is correct
2. Check Neon dashboard to ensure database is running
3. Verify network connectivity to Neon (ping the host)
4. Ensure SSL mode is enabled: `?sslmode=require`

### Issue: Unauthorized Error (401)

**Error**: `{"error": "Unauthorized", "message": "Invalid token"}`

**Solutions**:
1. Verify JWT token is included in `Authorization` header
2. Ensure token format is `Bearer <token>` (with space)
3. Check that `JWT_SECRET` in `.env` matches the secret used to sign the token
4. Verify token hasn't expired (check `exp` claim)
5. Use the test token generator above to create a valid token

### Issue: Forbidden Error (403)

**Error**: `{"error": "Forbidden", "message": "Forbidden: cannot access other user's data"}`

**Solution**:
- The `user_id` in the URL must match the `user_id` (or `sub`) claim in the JWT token
- Example: If JWT contains `"sub": "user-123"`, URL must be `/api/users/user-123/tasks`

### Issue: Import Errors

**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**:
1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Verify Python version: `python --version` (should be 3.11+)

### Issue: Port Already in Use

**Error**: `OSError: [Errno 48] Address already in use`

**Solution**:
1. Find process using port 8000: `lsof -i :8000` (Mac/Linux) or `netstat -ano | findstr :8000` (Windows)
2. Kill the process or use a different port: `uvicorn app.main:app --port 8001`

## Next Steps

1. **Review API Documentation**: Open http://localhost:8000/docs to explore all endpoints
2. **Run Test Suite**: Verify everything works with `pytest`
3. **Integrate with Frontend**: Update frontend to call these API endpoints
4. **Deploy to Production**: Follow deployment guide for hosting on cloud platform
5. **Monitor Performance**: Set up logging and monitoring for production

## Development Workflow

### Making Changes

1. **Specification First**: Update `spec.md` with new requirements
2. **Update Plan**: Modify `plan.md` and `data-model.md` if needed
3. **Generate Tasks**: Run `/sp.tasks` to create implementation tasks
4. **Implement**: Use Claude Code agents to generate code
5. **Test**: Run `pytest` to verify changes
6. **Document**: Create PHR for the session

### Code Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI app entry point
│   ├── config.py         # Environment configuration
│   ├── database.py       # Database session management
│   ├── models/           # SQLModel database models
│   ├── schemas/          # Pydantic request/response schemas
│   ├── routers/          # API endpoint handlers
│   ├── auth/             # JWT validation middleware
│   └── utils/            # Helper functions
└── tests/
    ├── unit/             # Unit tests
    ├── integration/      # Integration tests
    └── contract/         # Contract tests
```

### Adding a New Endpoint

1. Define request/response schemas in `app/schemas/`
2. Create endpoint handler in `app/routers/`
3. Register router in `app/main.py`
4. Update `contracts/openapi.yaml` with new endpoint
5. Write tests in `tests/integration/`
6. Test manually via Swagger UI at http://localhost:8000/docs

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com/
- **Neon Documentation**: https://neon.tech/docs/
- **PyJWT Documentation**: https://pyjwt.readthedocs.io/
- **OpenAPI Specification**: https://swagger.io/specification/

## Support

For issues or questions:
1. Check this quickstart guide
2. Review API documentation at http://localhost:8000/docs
3. Check `spec.md` and `plan.md` for design decisions
4. Open an issue in the project repository

---

**Ready to start developing!** Follow the steps above to set up your local environment and begin testing the API.
