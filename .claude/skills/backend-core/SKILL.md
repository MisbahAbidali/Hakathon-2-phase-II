---
name: backend-routes
description: Build backend routes, handle HTTP requests/responses, and connect to databases. Use for API and server-side logic.
---

# Backend Routes & Database Integration

## Instructions

1. **Route setup**
   - Define routes using Express, FastAPI, or your preferred framework
   - Separate routes by resource (e.g., `/users`, `/products`)
   - Support HTTP methods: GET, POST, PUT, DELETE

2. **Request/Response handling**
   - Parse incoming request data (JSON, query params, headers)
   - Validate inputs and handle errors
   - Send structured responses (status codes + JSON payload)

3. **Database connection**
   - Connect to relational (PostgreSQL, MySQL) or NoSQL (MongoDB) databases
   - Use environment variables for credentials
   - Perform CRUD operations within route handlers

## Best Practices
- Keep routes modular and organized
- Use proper HTTP status codes
- Handle exceptions gracefully
- Secure sensitive data
- Write reusable database query functions

## Example Structure
```javascript
// server.js
const express = require('express');
const app = express();
const userRoutes = require('./routes/users');

app.use(express.json());
app.use('/users', userRoutes);

app.listen(3000, () => console.log('Server running on port 3000'));
