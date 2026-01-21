# NeonDB Setup Guide

This guide will walk you through connecting your application to NeonDB (Postgres).

## Step 1: Create a NeonDB Account

1. Go to [NeonDB](https://neon.tech/)
2. Sign up for a free account (or log in if you already have one)
3. Create a new project

## Step 2: Get Your Connection String

### Option A: From NeonDB Dashboard

1. After creating a project, you'll see your connection string in the dashboard
2. It will look like:
   ```
   postgresql://username:password@ep-xxx-xxx.us-east-2.aws.neon.tech/dbname?sslmode=require
   ```

### Option B: From Connection Details

1. Click on your project in the NeonDB dashboard
2. Go to the "Connection Details" section
3. Copy the connection string
4. It should include:
   - Username
   - Password
   - Host (e.g., `ep-xxx-xxx.us-east-2.aws.neon.tech`)
   - Database name
   - SSL mode (usually `require`)

## Step 3: Configure Your .env File

1. Create a `.env` file in the project root (if it doesn't exist)
2. Add your NeonDB connection string:

```env
NEON_DATABASE_URL=postgresql://username:password@ep-xxx-xxx.us-east-2.aws.neon.tech/dbname?sslmode=require
```

**Important Notes:**
- Replace `username`, `password`, `ep-xxx-xxx`, and `dbname` with your actual values
- Keep the `?sslmode=require` parameter for secure connections
- Never commit your `.env` file to version control (it's already in `.gitignore`)

## Step 4: Initialize the Database Schema

You have two options to initialize the database schema:

### Option A: Using the Test Script (Recommended)

Run the connection test script which will also initialize the schema:

```bash
python scripts/test_db_connection.py
```

This script will:
- Test your connection
- Create all required tables
- Verify the setup

### Option B: Using psql Command Line

If you have `psql` installed:

```bash
psql "your-neon-connection-string" -f database/schema.sql
```

### Option C: Using NeonDB SQL Editor

1. Go to your NeonDB project dashboard
2. Click on "SQL Editor"
3. Copy the contents of `database/schema.sql`
4. Paste and execute it in the SQL editor

## Step 5: Verify Connection

Run the test script to verify everything is working:

```bash
python scripts/test_db_connection.py
```

Expected output:
```
============================================================
Testing NeonDB Connection
============================================================
Database URL: postgresql://username:***@ep-xxx-xxx.us-east-2.aws.neon.tech/dbname

1. Initializing NeonClient...
   ✓ Client initialized

2. Testing connection...
   ✓ Connection successful!

3. Checking existing tables...
   Found 5 table(s): users, conversations, messages, documents, user_preferences

4. Initializing schema...
   ✓ All required tables already exist

5. Verifying tables...
   ✓ All 5 required tables are present
      - users: 3 columns
      - conversations: 5 columns
      - messages: 7 columns
      - documents: 7 columns
      - user_preferences: 5 columns

============================================================
✅ All tests passed! Database is ready to use.
============================================================
```

## Troubleshooting

### Connection Errors

**Error: "connection refused" or "timeout"**
- Check your internet connection
- Verify the host address is correct
- Ensure your NeonDB project is active (not paused)

**Error: "authentication failed"**
- Double-check your username and password
- Make sure you copied the entire connection string correctly
- Try regenerating the password in NeonDB dashboard

**Error: "database does not exist"**
- Verify the database name in your connection string
- Check that your NeonDB project has a database created

### SSL Connection Issues

If you get SSL-related errors:
- Ensure `?sslmode=require` is in your connection string
- Some networks may block SSL connections - check firewall settings

### Schema Initialization Errors

**Error: "relation already exists"**
- This is normal if tables already exist
- The script handles this gracefully

**Error: "permission denied"**
- Ensure your database user has CREATE TABLE permissions
- Check that you're using the correct database user

## Connection String Format

The NeonDB connection string follows this format:

```
postgresql://[username]:[password]@[host]/[database]?[parameters]
```

Example:
```
postgresql://myuser:mypassword@ep-cool-darkness-123456.us-east-2.aws.neon.tech/neondb?sslmode=require
```

## Using Connection Pooling

The `NeonClient` automatically uses connection pooling for better performance:
- Pool size: 10 connections (configurable)
- Max overflow: 20 additional connections
- Connection verification: Enabled (pool_pre_ping)

You can adjust these in `database/neon_client.py` if needed.

## Next Steps

Once your database is connected:
1. ✅ Run `python scripts/test_db_connection.py` to verify
2. ✅ Start implementing the application logic
3. ✅ Test user creation and conversation storage

## Additional Resources

- [NeonDB Documentation](https://neon.tech/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
