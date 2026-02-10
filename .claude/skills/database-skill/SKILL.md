---
name: database-skill
description: Learn to design database schemas, create tables, and manage migrations. Use for backend and full-stack development.
---

# Database Skill: Tables, Migrations & Schema Design

## Instructions

1. **Schema Design**
   - Identify entities and relationships
   - Normalize tables to reduce redundancy
   - Define primary keys and foreign keys
   - Plan indexes for performance optimization

2. **Table Creation**
   - Use SQL `CREATE TABLE` statements
   - Include appropriate data types
   - Set constraints (NOT NULL, UNIQUE, DEFAULT)
   - Include timestamps if needed (`created_at`, `updated_at`)

3. **Migrations**
   - Use migration tools (e.g., Alembic for Python, Rails migrations, Sequelize for Node.js)
   - Version control your schema changes
   - Write reversible migration scripts
   - Test migrations in a dev environment before production

## Best Practices
- Use meaningful table and column names
- Avoid redundant data and maintain normalization
- Index columns that are frequently queried
- Maintain consistent naming conventions
- Keep migrations small and focused
- Document schema changes for team clarity

## Example Table Structure
```sql
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
