# Quickstart Guide: Todo Full-Stack Web Application

**Feature**: 001-todo-fullstack-web
**Purpose**: Developer setup and onboarding instructions
**Target Audience**: Developers implementing tasks from tasks.md

## Prerequisites

### Required Tools

| Tool | Version | Purpose | Installation |
|------|---------|---------|--------------|
| **Node.js** | 20+ | Frontend (Next.js) runtime | https://nodejs.org/ |
| **Python** | 3.11+ | Backend (FastAPI) runtime | https://www.python.org/ |
| **npm or pnpm** | Latest | Frontend package manager | Included with Node.js |
| **pip** | Latest | Python package manager | Included with Python |
| **PostgreSQL Client** | Any | Database CLI (optional) | https://www.postgresql.org/ |
| **Git** | 2.x+ | Version control | https://git-scm.com/ |

### Required Accounts

- **Neon Account**: Create at https://neon.tech/ for serverless PostgreSQL database
- **GitHub Account**: For code repository and version control

---

## Project Structure

```
project-root/
├── backend/                     # Python FastAPI backend
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── models/             # SQLModel database models
│   │   │   ├── user.py         # User model
│   │   │   └── todo.py         # Todo model
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   │   ├── auth.py         # Auth schemas
│   │   │   └── todo.py         # Todo schemas
│   │   ├── routers/            # API route handlers
│   │   │   ├── auth.py         # /api/auth/* endpoints
│   │   │   └── todos.py        # /api/todos/* endpoints
│   │   ├── auth/               # Authentication logic
│   │   │   ├── jwt.py          # JWT validation middleware
│   │   │   └── password.py     # Password hashing utilities
│   │   ├── database.py         # Database connection and session
│   │   └── config.py           # Configuration from environment
│   ├── tests/                  # Backend tests
│   │   ├── test_auth.py
│   │   ├── test_todos.py
│   │   └── conftest.py         # pytest fixtures
│   ├── migrations/             # Database migrations (Alembic)
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Backend environment variables (NOT committed)
│   └── pyproject.toml          # Python project config
│
├── frontend/                   # Next.js 16+ App Router frontend
│   ├── app/                    # App Router directory
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Landing/home page
│   │   ├── auth/
│   │   │   ├── signup/
│   │   │   │   └── page.tsx    # Signup page
│   │   │   └── signin/
│   │   │       └── page.tsx    # Signin page
│   │   └── dashboard/
│   │       └── page.tsx        # Protected dashboard (todo list)
│   ├── components/             # Reusable React components
│   │   ├── TodoList.tsx
│   │   ├── TodoItem.tsx
│   │   ├── TodoForm.tsx
│   │   └── Navbar.tsx
│   ├── lib/                    # Utility functions
│   │   ├── auth.ts             # Better Auth client
│   │   └── api.ts              # API client with JWT injection
│   ├── public/                 # Static assets
│   ├── .env.local              # Frontend environment variables (NOT committed)
│   ├── package.json            # Node dependencies
│   ├── tsconfig.json           # TypeScript config
│   └── next.config.js          # Next.js config
│
└── specs/                      # Spec-Driven Development artifacts
    └── 001-todo-fullstack-web/
        ├── spec.md             # Feature specification
        ├── plan.md             # Implementation plan
        ├── research.md         # Technical research
        ├── data-model.md       # Database schema
        ├── contracts/          # API contracts
        └── tasks.md            # Task list (created by /sp.tasks)
```

---

## Setup Instructions

### 1. Clone Repository

```bash
git clone <repository-url>
cd <project-directory>
git checkout 001-todo-fullstack-web
```

### 2. Configure Neon Database

1. **Create Neon Project**:
   - Go to https://console.neon.tech/
   - Click "New Project"
   - Name: "todo-app-dev"
   - Region: Select nearest to your location

2. **Get Connection String**:
   - Navigate to project dashboard
   - Copy "Connection String" (format: `postgresql://user:pass@host/dbname`)
   - This will be used in `backend/.env`

3. **Create Database** (optional, Neon creates default database):
   ```bash
   # If needed, create additional database via Neon console SQL editor
   CREATE DATABASE todos;
   ```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env  # If example exists, otherwise create manually
```

**Edit `backend/.env`**:
```bash
# Database
DATABASE_URL=postgresql://user:pass@host.neon.tech/todos?sslmode=require

# JWT Authentication
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

# CORS
CORS_ORIGINS=http://localhost:3000

# Application
ENV=development
DEBUG=true
```

**Generate Secure JWT Secret**:
```bash
# On Linux/macOS:
openssl rand -hex 32

# On Windows (PowerShell):
[Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Maximum 256 }))
```

**Run Database Migrations**:
```bash
# Initialize Alembic (first time only)
alembic init migrations

# Create initial migration
alembic revision --autogenerate -m "Create users and todos tables"

# Apply migrations
alembic upgrade head
```

**Verify Setup**:
```bash
# Run backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Server should start at http://localhost:8000
# API docs available at http://localhost:8000/docs
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
# or
pnpm install

# Create .env.local file
cp .env.local.example .env.local  # If example exists, otherwise create manually
```

**Edit `frontend/.env.local`**:
```bash
# API Backend
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth
BETTER_AUTH_SECRET=your-super-secret-jwt-key-change-this-in-production
BETTER_AUTH_URL=http://localhost:3000

# IMPORTANT: BETTER_AUTH_SECRET must match JWT_SECRET in backend/.env
```

**Verify Setup**:
```bash
# Run frontend dev server
npm run dev
# or
pnpm dev

# Server should start at http://localhost:3000
```

### 5. Verify End-to-End Setup

1. **Open Browser**: Navigate to http://localhost:3000

2. **Test Signup**:
   - Click "Sign Up"
   - Enter email: `test@example.com`
   - Enter password: `TestPass123`
   - Submit form
   - Should redirect to signin page

3. **Test Signin**:
   - Enter same credentials
   - Should receive JWT token and redirect to dashboard

4. **Test Todo Creation**:
   - On dashboard, add todo: "Test todo"
   - Should appear in list immediately

5. **Check API Docs**:
   - Visit http://localhost:8000/docs
   - Explore interactive API documentation

---

## Development Workflow

### Running Services

**Terminal 1 - Backend**:
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend**:
```bash
cd frontend
npm run dev  # or pnpm dev
```

**Terminal 3 - Database Migrations** (when schema changes):
```bash
cd backend
alembic revision --autogenerate -m "Description of change"
alembic upgrade head
```

### Testing

**Backend Tests**:
```bash
cd backend
pytest                      # Run all tests
pytest tests/test_auth.py   # Run specific test file
pytest -v                   # Verbose output
pytest --cov=app            # Coverage report
```

**Frontend Tests** (when implemented):
```bash
cd frontend
npm run test               # Run Jest tests
npm run test:watch         # Watch mode
npm run test:e2e           # Playwright E2E tests
```

### Code Quality

**Backend**:
```bash
# Linting
flake8 app/

# Type checking
mypy app/

# Formatting
black app/
isort app/
```

**Frontend**:
```bash
# Linting
npm run lint

# Type checking
npm run type-check

# Formatting
npm run format
```

---

## Environment Variables Reference

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | - | Neon PostgreSQL connection string |
| `JWT_SECRET` | Yes | - | Secret key for JWT signing (must match frontend) |
| `JWT_ALGORITHM` | No | HS256 | JWT signing algorithm |
| `JWT_EXPIRE_MINUTES` | No | 60 | Token expiration in minutes |
| `CORS_ORIGINS` | Yes | - | Comma-separated allowed origins |
| `ENV` | No | development | Environment name |
| `DEBUG` | No | false | Enable debug mode |

### Frontend (`frontend/.env.local`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | - | Backend API base URL |
| `BETTER_AUTH_SECRET` | Yes | - | JWT secret (must match backend) |
| `BETTER_AUTH_URL` | Yes | - | Frontend URL (for redirects) |

---

## Common Issues & Solutions

### Issue: "Connection to database failed"

**Cause**: Database URL incorrect or Neon database not accessible

**Solution**:
1. Verify `DATABASE_URL` in `backend/.env` matches Neon connection string
2. Ensure `?sslmode=require` is appended to connection string
3. Check Neon project is active (not paused due to inactivity)
4. Test connection: `psql $DATABASE_URL`

---

### Issue: "401 Unauthorized" on all API requests

**Cause**: JWT secret mismatch between frontend and backend

**Solution**:
1. Ensure `JWT_SECRET` in `backend/.env` matches `BETTER_AUTH_SECRET` in `frontend/.env.local`
2. Restart both servers after changing environment variables
3. Clear browser localStorage/cookies and sign in again

---

### Issue: "CORS error" in browser console

**Cause**: CORS not configured correctly

**Solution**:
1. Verify `CORS_ORIGINS` in `backend/.env` includes frontend URL: `http://localhost:3000`
2. Ensure no trailing slash on origin URL
3. Restart backend server

---

### Issue: "Module not found" errors

**Cause**: Dependencies not installed

**Solution**:
- **Backend**: `cd backend && pip install -r requirements.txt`
- **Frontend**: `cd frontend && npm install` (or `pnpm install`)

---

### Issue: "Port already in use"

**Cause**: Another process using port 8000 or 3000

**Solution**:
- **Backend**: Change port in uvicorn command: `--port 8001`
- **Frontend**: Next.js will auto-increment port (3001, 3002, etc.)
- Or kill existing process: `lsof -ti:8000 | xargs kill` (macOS/Linux)

---

## Next Steps

After completing setup:

1. **Read Specification**: Review `specs/001-todo-fullstack-web/spec.md` for feature requirements

2. **Review Architecture**: Study `specs/001-todo-fullstack-web/plan.md` and `data-model.md`

3. **Explore API Contracts**: Open `specs/001-todo-fullstack-web/contracts/endpoints.md`

4. **Generate Tasks**: Run `/sp.tasks` to create implementation task list

5. **Start Implementation**: Work through tasks in `specs/001-todo-fullstack-web/tasks.md`

---

## Useful Commands

### Backend
```bash
# Run dev server
uvicorn app.main:app --reload

# Create migration
alembic revision --autogenerate -m "Message"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# Run tests with coverage
pytest --cov=app --cov-report=html

# Generate API schema
python -c "from app.main import app; import json; print(json.dumps(app.openapi()))" > openapi.json
```

### Frontend
```bash
# Run dev server
npm run dev

# Build for production
npm run build

# Run production build
npm start

# Lint and fix
npm run lint -- --fix

# Type check
npm run type-check
```

### Database
```bash
# Connect to Neon database
psql $DATABASE_URL

# List tables
\dt

# Describe table
\d users
\d todos

# Query users
SELECT * FROM users;

# Query todos for specific user
SELECT * FROM todos WHERE user_id = 1;
```

---

## Resources

- **Next.js Documentation**: https://nextjs.org/docs
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com/
- **Neon Documentation**: https://neon.tech/docs/
- **Better Auth Documentation**: https://www.better-auth.com/docs/
- **Alembic Documentation**: https://alembic.sqlalchemy.org/

---

## Constitution Compliance

This quickstart guide supports the constitution's principles:

✅ **Spec-Driven Development**: References spec.md, plan.md, and tasks.md for implementation guidance

✅ **No Manual Coding**: All code generated via Claude Code following tasks from tasks.md

✅ **Security-First**: Environment variables for secrets, no hardcoded credentials, JWT validation

✅ **Deterministic Behavior**: Consistent setup across developers via documented environment configuration

✅ **Clear Separation of Concerns**: Separate frontend/backend directories with independent setup instructions

Ready to begin implementation! Proceed with `/sp.tasks` to generate the task breakdown.
