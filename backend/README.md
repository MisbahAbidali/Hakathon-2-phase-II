# Core Todo Backend with User Isolation

RESTful API backend for todo task management with JWT authentication and strict per-user data isolation.

## Tech Stack

- **Framework**: Python FastAPI
- **ORM**: SQLModel  
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: JWT tokens (issued by Better Auth)
- **Testing**: pytest with httpx

## Quick Start

For detailed setup instructions, see: [../specs/002-todo-backend-isolation/quickstart.md](../specs/002-todo-backend-isolation/quickstart.md)

### Prerequisites

- Python 3.11+
- Neon PostgreSQL database (sign up at https://neon.tech)
- Virtual environment (recommended)

### Setup

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your actual values
   ```

4. **Initialize database**:
   ```bash
   python -c "from app.database import init_db; init_db()"
   ```

5. **Run development server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc  
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Testing

```bash
pytest
```

## Environment Variables

Required variables (see `.env.example`):

- `DATABASE_URL`: Neon PostgreSQL connection string
- `BETTER_AUTH_SECRET`: Shared JWT secret with Better Auth
- `CORS_ORIGINS`: Allowed frontend origins
- `APP_ENV`: development | production
- `LOG_LEVEL`: INFO | DEBUG | WARNING | ERROR

**IMPORTANT**: Never commit the `.env` file to version control!

## API Endpoints

All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

- `POST /api/users/{user_id}/tasks` - Create task
- `GET /api/users/{user_id}/tasks` - List all user's tasks
- `GET /api/users/{user_id}/tasks/{task_id}` - Get single task
- `PUT /api/users/{user_id}/tasks/{task_id}` - Update task
- `PATCH /api/users/{user_id}/tasks/{task_id}/complete` - Toggle completion
- `DELETE /api/users/{user_id}/tasks/{task_id}` - Delete task

## Security

- JWT tokens validated on every request
- User data isolation enforced at database query level
- Users can only access their own tasks
- 403 Forbidden for cross-user access attempts
- 404 Not Found (no data leakage) for unauthorized resource access

## Project Structure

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
├── tests/                # Test suite
├── migrations/           # Database migrations (if using Alembic)
└── requirements.txt      # Python dependencies
```

## License

[Your License Here]
