"""
Test NeonDB Connection Script

This script tests the connection to NeonDB and initializes the schema.
Run this after setting up your NEON_DATABASE_URL environment variable.
"""

import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.neon_client import NeonClient
from database.models import Base
from sqlalchemy import inspect
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def test_connection():
    """Test database connection."""
    print("=" * 60)
    print("Testing NeonDB Connection")
    print("=" * 60)
    
    # Get database URL
    database_url = os.getenv("NEON_DATABASE_URL")
    
    if not database_url:
        print("❌ ERROR: NEON_DATABASE_URL not found in environment variables")
        print("\nPlease:")
        print("1. Create a .env file in the project root")
        print("2. Add: NEON_DATABASE_URL=postgresql://user:password@host/dbname")
        return False
    
    # Mask password in URL for display
    display_url = database_url
    if "@" in database_url:
        parts = database_url.split("@")
        if ":" in parts[0]:
            user_pass = parts[0].split("://")[1]
            if ":" in user_pass:
                user = user_pass.split(":")[0]
                display_url = database_url.split(":")[0] + f"://{user}:***@{parts[1]}"
    
    print(f"Database URL: {display_url}")
    print()
    
    try:
        # Initialize client
        print("1. Initializing NeonClient...")
        client = NeonClient(database_url=database_url)
        print("   ✓ Client initialized")
        
        # Test connection
        print("\n2. Testing connection...")
        if client.test_connection():
            print("   ✓ Connection successful!")
        else:
            print("   ❌ Connection failed")
            return False
        
        # Check existing tables
        print("\n3. Checking existing tables...")
        inspector = inspect(client.engine)
        existing_tables = inspector.get_table_names()
        
        required_tables = ["users", "conversations", "messages", "documents", "user_preferences"]
        
        if existing_tables:
            print(f"   Found {len(existing_tables)} table(s): {', '.join(existing_tables)}")
        else:
            print("   No tables found")
        
        # Initialize schema
        print("\n4. Initializing schema...")
        missing_tables = [t for t in required_tables if t not in existing_tables]
        
        if missing_tables:
            print(f"   Creating missing tables: {', '.join(missing_tables)}")
            if client.initialize_schema():
                print("   ✓ Schema initialized successfully")
            else:
                print("   ❌ Schema initialization failed")
                return False
        else:
            print("   ✓ All required tables already exist")
        
        # Verify tables
        print("\n5. Verifying tables...")
        inspector = inspect(client.engine)
        final_tables = inspector.get_table_names()
        all_present = all(t in final_tables for t in required_tables)
        
        if all_present:
            print(f"   ✓ All {len(required_tables)} required tables are present")
            for table in required_tables:
                columns = [col['name'] for col in inspector.get_columns(table)]
                print(f"      - {table}: {len(columns)} columns")
        else:
            missing = [t for t in required_tables if t not in final_tables]
            print(f"   ❌ Missing tables: {', '.join(missing)}")
            return False
        
        # Close connection
        client.close()
        
        print("\n" + "=" * 60)
        print("✅ All tests passed! Database is ready to use.")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {e}")
        print("\nTroubleshooting:")
        print("1. Check that NEON_DATABASE_URL is correct")
        print("2. Verify your NeonDB project is active")
        print("3. Check network connectivity")
        print("4. Ensure database credentials are correct")
        return False


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
