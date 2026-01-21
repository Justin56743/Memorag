# Quick Start Guide - NeonDB Connection

## 🚀 Fast Setup (3 Steps)

### Step 1: Get Your NeonDB Connection String

1. Go to [NeonDB Console](https://console.neon.tech/)
2. Create a new project (or select existing)
3. Copy your connection string from the dashboard
   - Format: `postgresql://user:password@host.neon.tech/dbname?sslmode=require`

### Step 2: Add to .env File

Create a `.env` file in the project root:

```env
NEON_DATABASE_URL=postgresql://your-username:your-password@ep-xxx-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
GEMINI_API_KEY=your-gemini-api-key
```

### Step 3: Test Connection & Initialize Schema

```bash
python scripts/test_db_connection.py
```

That's it! ✅

## 📋 What the Test Script Does

- ✅ Tests your database connection
- ✅ Creates all required tables (users, conversations, messages, documents, user_preferences)
- ✅ Verifies the setup is correct

## 🔍 Troubleshooting

**Connection failed?**
- Check your `.env` file has `NEON_DATABASE_URL` set correctly
- Verify your NeonDB project is active (not paused)
- Ensure you copied the entire connection string

**Need more help?** See [docs/NEONDB_SETUP.md](docs/NEONDB_SETUP.md) for detailed instructions.
