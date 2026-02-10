# Todo Frontend with Authentication

A modern Next.js 15+ frontend application with JWT authentication for task management.

## Features

- User authentication (signup/login/logout) with JWT tokens
- Protected routes and dashboard
- Full CRUD operations for tasks
- Task status management (pending, in progress, completed)
- Responsive design with Tailwind CSS
- Form validation with Zod and React Hook Form
- Toast notifications for user feedback
- TypeScript for type safety

## Technology Stack

- **Framework**: Next.js 15+ with App Router
- **Language**: TypeScript 5.x
- **Styling**: Tailwind CSS
- **Forms**: React Hook Form + Zod
- **Notifications**: React Hot Toast
- **Authentication**: JWT tokens (sessionStorage)

## Prerequisites

- Node.js 18+ installed
- Backend API running at `http://localhost:8000` (see `../backend/README.md`)

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env.local`:

```bash
cp .env.example .env.local
```

Update the values in `.env.local`:

```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration (not used in current implementation)
BETTER_AUTH_SECRET=your-secret-key-change-this-in-production
BETTER_AUTH_URL=http://localhost:3000
```

### 3. Start Development Server

```bash
npm run dev
```

The application will be available at `http://localhost:3000`.

## Project Structure

```
frontend/
├── app/                        # Next.js App Router pages
│   ├── layout.tsx             # Root layout with Toaster
│   ├── page.tsx               # Landing page
│   ├── login/page.tsx         # Login page
│   ├── signup/page.tsx        # Signup page
│   └── dashboard/
│       ├── layout.tsx         # Dashboard layout with auth guard
│       ├── page.tsx           # Dashboard home
│       └── tasks/page.tsx     # Task management page
├── components/                 # React components
│   ├── auth/                  # Authentication components
│   ├── tasks/                 # Task components
│   ├── ui/                    # Reusable UI components
│   └── layout/                # Layout components
├── lib/                       # Utilities and configurations
│   ├── api/                   # API client and endpoints
│   ├── auth/                  # Authentication utilities
│   └── utils/                 # Validation and error handling
├── types/                     # TypeScript type definitions
└── middleware.ts              # Next.js middleware
```

## API Endpoints

All API calls are made to the backend running at `NEXT_PUBLIC_API_URL`:

### Authentication
- `POST /api/auth/signup` - Create new user account
- `POST /api/auth/token` - Login and get JWT token

### Tasks (requires authentication)
- `GET /api/users/{user_id}/tasks` - List all user's tasks
- `POST /api/users/{user_id}/tasks` - Create new task
- `GET /api/users/{user_id}/tasks/{task_id}` - Get task details
- `PUT /api/users/{user_id}/tasks/{task_id}` - Update task
- `PATCH /api/users/{user_id}/tasks/{task_id}/complete` - Toggle completion
- `DELETE /api/users/{user_id}/tasks/{task_id}` - Delete task

## User Flow

### 1. Authentication
1. Visit homepage (`/`)
2. Click "Create Account" or "Sign In"
3. Fill out form with email and password
4. Upon success, redirected to `/dashboard`

### 2. Task Management
1. Navigate to "View My Tasks" from dashboard
2. Click "Create Task" to add new task
3. Fill in title, description (optional), status, and due date
4. Edit tasks by clicking "Edit" button
5. Mark tasks complete/incomplete with "Complete"/"Undo" button
6. Delete tasks with confirmation dialog

### 3. Session Management
- JWT token stored in `sessionStorage`
- Token automatically included in all API requests
- Session expires after token expiration (default 1 hour)
- On expiration or logout, redirected to `/login`

## Development

### Available Scripts

- `npm run dev` - Start development server (port 3000)
- `npm run build` - Build production bundle
- `npm start` - Start production server
- `npm run lint` - Run ESLint

### Type Checking

```bash
npx tsc --noEmit
```

### Code Quality

The project uses:
- ESLint for code linting
- TypeScript strict mode for type safety
- Prettier-compatible formatting

## Testing

### Manual Testing Checklist

#### Authentication Flow
- [ ] Can create new account with valid email/password
- [ ] Receives validation errors for invalid input
- [ ] Can login with correct credentials
- [ ] Gets error message for wrong password
- [ ] Session persists across page refresh
- [ ] Can logout successfully
- [ ] Unauthenticated users redirected to /login

#### Task Management
- [ ] Can view list of tasks
- [ ] Can create new task
- [ ] Can edit existing task
- [ ] Can mark task as complete
- [ ] Can delete task (with confirmation)
- [ ] Empty state shown when no tasks
- [ ] Loading spinners appear during operations

#### Error Handling
- [ ] Network errors show appropriate message
- [ ] Invalid credentials show error
- [ ] Expired session triggers logout
- [ ] No unhandled errors in console

## Troubleshooting

### Backend Connection Issues

**Problem**: "Network error. Please check your connection."

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Ensure backend CORS allows `http://localhost:3000`

### Authentication Issues

**Problem**: "Invalid token" or constant redirects to login

**Solution**:
1. Clear browser's sessionStorage
2. Check JWT_SECRET matches between frontend and backend
3. Verify token expiration time
4. Check browser console for detailed error messages

### Build Errors

**Problem**: TypeScript compilation errors

**Solution**:
1. Delete `.next` folder: `rm -rf .next`
2. Delete `node_modules`: `rm -rf node_modules`
3. Reinstall dependencies: `npm install`
4. Run type check: `npx tsc --noEmit`

## Production Deployment

### Build for Production

```bash
npm run build
npm start
```

### Environment Variables

Update `.env.local` for production:

```env
NEXT_PUBLIC_API_URL=https://your-backend-api.com
BETTER_AUTH_SECRET=your-production-secret-key
BETTER_AUTH_URL=https://your-frontend-domain.com
```

### Security Considerations

- Never commit `.env.local` to version control
- Use strong JWT secrets in production
- Consider httpOnly cookies instead of sessionStorage
- Enable HTTPS in production
- Implement rate limiting on backend
- Add CSRF protection for mutations

## Contributing

This project follows Spec-Driven Development (SDD) principles. All changes must:
1. Start with a specification (`specs/*/spec.md`)
2. Follow the implementation plan (`specs/*/plan.md`)
3. Execute tasks in order (`specs/*/tasks.md`)
4. Use Claude Code agents for implementation

## License

Private project for learning purposes.

## Support

For issues or questions, create an issue in the project repository.
