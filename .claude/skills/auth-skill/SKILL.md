---
name: auth-skill
description: Secure user authentication including signup, signin, password hashing, JWT tokens, and Better Auth integration.
---

# Auth Skill

## Instructions
- Implement signup, signin, and logout flows
- Hash passwords securely (bcrypt/argon2)
- Generate and verify JWT access tokens
- Integrate Better Auth and handle callbacks

## Best Practices
- Never store plain-text passwords
- Use env variables for secrets
- Validate all inputs
- Handle errors securely

## Example
```js
const hash = await hashPassword(password);
const token = generateJWT(userId);
verifyJWT(token);
