# Quickstart: Todo Frontend with Better Auth

**Feature**: 004-todo-frontend-auth
**Branch**: `004-todo-frontend-auth`
**Date**: 2026-02-09

## Prerequisites

Before starting, ensure you have:

1. **Node.js 18+** and **npm 9+** installed
   ```bash
   node --version  # Should be 18.x or higher
   npm --version   # Should be 9.x or higher
   ```

2. **Backend API running** (from specs/003-task-api-jwt)
   - Backend should be accessible at `http://localhost:8000`
   - Verify with: `curl http://localhost:8000/health`
   - Expected response: `{"status":"healthy"}`

3. **Git repository** initialized with branch `004-todo-frontend-auth`

---

## Setup

### 1. Create Frontend Directory

```bash
# From repository root
mkdir -p frontend
cd frontend
```

### 2. Initialize Next.js Project

```bash
# Create Next.js 16+ project with TypeScript and App Router
npx create-next-app@latest . \
  --typescript \
  --tailwind \
  --app \
  --no-src-dir \
  --import-alias "@/*"

# Answer prompts:
# - TypeScript: Yes
# - ESLint: Yes
# - Tailwind CSS: Yes
# - `app/` directory: Yes
# - Customize import alias: Yes (@/*)
```

### 3. Install Dependencies

```bash
# Authentication
npm install better-auth

# Form handling and validation
npm install react-hook-form zod @hookform/resolvers

# UI components and notifications
npm install react-hot-toast

# Development dependencies
npm install --save-dev @types/node @types/react @types/react-dom
```

### 4. Configure Environment Variables

Create `.env.local` file in `frontend/` directory:

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_SECRET=test-secret-key-for-development-only-change-in-production
BETTER_AUTH_URL=http://localhost:3000
```

**Important Notes**:
- `.env.local` is git-ignored by default
- `BETTER_AUTH_SECRET` must match backend's `JWT_SECRET` for token validation
- In production, use a strong random secret (min 32 characters)

Create `.env.example` for other developers:

```bash
# .env.example
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_SECRET=your-secret-here
BETTER_AUTH_URL=http://localhost:3000
```

### 5. Update `.gitignore`

Ensure these lines exist in `frontend/.gitignore`:

```gitignore
# Environment variables
.env.local
.env*.local

# Next.js build output
.next/
out/

# Node modules
node_modules/
```

---

## Development Workflow

### Start Development Server

```bash
# From frontend/ directory
npm run dev
```

The application will be available at: **http://localhost:3000**

### Verify Backend Connection

1. Open http://localhost:3000
2. Check browser console for any API connection errors
3. Verify backend health check: `curl http://localhost:8000/health`

---

## Project Structure

After setup, your `frontend/` directory should look like:

```
frontend/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   ├── globals.css        # Global styles
│   ├── login/             # Login page
│   ├── signup/            # Signup page
│   └── dashboard/         # Protected dashboard
│       ├── layout.tsx     # Dashboard layout
│       ├── page.tsx       # Dashboard home
│       └── tasks/         # Task management
│           └── page.tsx
│
├── components/            # React components
│   ├── auth/             # Auth-related components
│   ├── tasks/            # Task components
│   ├── ui/               # Reusable UI components
│   └── layout/           # Layout components
│
├── lib/                  # Utility libraries
│   ├── api/              # API client
│   │   ├── client.ts     # HTTP client with JWT
│   │   └── tasks.ts      # Task API functions
│   ├── auth/             # Auth configuration
│   │   ├── better-auth.ts
│   │   └── hooks.ts
│   └── utils/            # Helper functions
│       ├── validation.ts
│       └── errors.ts
│
├── types/                # TypeScript types
│   ├── task.ts
│   ├── user.ts
│   └── api.ts
│
├── .env.local           # Environment variables (git-ignored)
├── .env.example         # Environment template
├── next.config.js       # Next.js configuration
├── tsconfig.json        # TypeScript configuration
├── tailwind.config.ts   # Tailwind CSS configuration
├── package.json         # Dependencies
└── README.md            # Frontend documentation
```

---

## Testing the Setup

### 1. Test Health Endpoint

```bash
# From another terminal
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

### 2. Test Frontend Server

```bash
# Open in browser
open http://localhost:3000
# Should see Next.js welcome page initially
```

### 3. Test Environment Variables

Create a test page to verify env vars are loaded:

```typescript
// app/test/page.tsx
export default function TestPage() {
  return (
    <div>
      <h1>Environment Test</h1>
      <p>API URL: {process.env.NEXT_PUBLIC_API_URL}</p>
      <p>Auth URL: {process.env.BETTER_AUTH_URL}</p>
    </div>
  )
}
```

Visit http://localhost:3000/test and verify values are displayed correctly.

---

## Common Issues and Solutions

### Issue: "Module not found: Can't resolve 'better-auth'"

**Solution**: Ensure you're in the `frontend/` directory when running `npm install`

```bash
cd frontend
npm install better-auth
```

### Issue: "EADDRINUSE: address already in use :::3000"

**Solution**: Port 3000 is already in use. Kill the process or use a different port:

```bash
# Use different port
npm run dev -- -p 3001

# Or kill existing process (Linux/Mac)
lsof -ti:3000 | xargs kill
```

### Issue: Backend API not reachable (CORS errors)

**Solution**: Verify backend CORS configuration allows `http://localhost:3000`

```python
# backend/app/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Issue: "Invalid token" errors immediately

**Solution**: Ensure `BETTER_AUTH_SECRET` matches backend's `JWT_SECRET`

```bash
# Check backend .env
cat backend/.env | grep JWT_SECRET

# Check frontend .env.local
cat frontend/.env.local | grep BETTER_AUTH_SECRET

# They should match!
```

---

## Development Commands

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linter
npm run lint

# Run tests (after adding test files)
npm test

# Type check
npx tsc --noEmit
```

---

## Next Steps

After setup is complete:

1. **Implement Authentication Pages**
   - Create `/login` and `/signup` pages
   - Integrate Better Auth for JWT-based authentication
   - Add form validation with React Hook Form + Zod

2. **Build Protected Dashboard**
   - Create `/dashboard` layout with auth guard
   - Implement navigation and logout functionality

3. **Implement Task Management**
   - Create `/dashboard/tasks` page
   - Build task list, create, edit, delete components
   - Connect to backend API with JWT authentication

4. **Add Error Handling**
   - Implement toast notifications
   - Handle 401/403 errors with automatic logout
   - Display user-friendly error messages

5. **Test End-to-End Flow**
   - Signup → Login → Create Task → Logout → Login → View Tasks
   - Verify JWT tokens are attached to API requests
   - Confirm session persistence across page refreshes

---

## Verification Checklist

Before proceeding to implementation, verify:

- [ ] Node.js 18+ and npm 9+ installed
- [ ] Backend API running at http://localhost:8000
- [ ] Backend health check responds successfully
- [ ] Frontend server starts on http://localhost:3000
- [ ] `.env.local` file created with correct values
- [ ] `BETTER_AUTH_SECRET` matches backend `JWT_SECRET`
- [ ] All dependencies installed (`node_modules/` exists)
- [ ] TypeScript compiles without errors (`npx tsc --noEmit`)
- [ ] No CORS errors in browser console
- [ ] Project structure matches expected layout

---

## Troubleshooting

### Enable Verbose Logging

Add to `.env.local` for debugging:

```bash
NODE_ENV=development
NEXT_PUBLIC_DEBUG=true
```

### Check Backend Logs

Monitor backend for incoming requests:

```bash
# From backend/ directory
tail -f logs/app.log  # If logging to file
# Or check terminal where uvicorn is running
```

### Inspect Network Requests

1. Open browser DevTools (F12)
2. Go to Network tab
3. Attempt login/API call
4. Check request headers (should include `Authorization: Bearer ...`)
5. Check response status and body

---

## Support

If you encounter issues not covered here:

1. Check backend API documentation: `specs/003-task-api-jwt/README.md`
2. Review feature specification: `specs/004-todo-frontend-auth/spec.md`
3. Consult implementation plan: `specs/004-todo-frontend-auth/plan.md`
4. Check API contracts: `specs/004-todo-frontend-auth/contracts/api-endpoints.md`

---

## Ready for Implementation

Once all checklist items are verified, proceed to:

```bash
/sp.tasks
```

This will generate the task breakdown for implementing the frontend application.
