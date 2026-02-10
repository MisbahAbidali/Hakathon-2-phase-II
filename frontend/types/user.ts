// types/user.ts
// User entity types for authentication

export interface User {
  id: string;                    // User ID (from JWT "sub" claim)
  email: string;                 // User email address
  created_at?: string;           // Account creation timestamp (ISO 8601)
}

export interface AuthSession {
  user: User;                    // Current user data
  token: string;                 // JWT token
  expiresAt: number;             // Token expiration timestamp (Unix epoch)
}
