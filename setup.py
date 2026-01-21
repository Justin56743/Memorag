"""
Setup script for the Agentic RAG Application.

This script helps initialize the project structure.
"""

from pathlib import Path
import os


def create_directories():
    """Create necessary directories."""
    directories = [
        "indexes",
        "documents",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def check_env_file():
    """Check if .env file exists."""
    if not Path(".env").exists():
        print("⚠ Warning: .env file not found. Please copy .env.example to .env and configure it.")
    else:
        print("✓ .env file found")


def main():
    """Main setup function."""
    print("Setting up Agentic RAG Application...")
    print("-" * 50)
    
    create_directories()
    check_env_file()
    
    print("-" * 50)
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env and configure your API keys")
    print("2. Initialize the database schema: psql $NEON_DATABASE_URL -f database/schema.sql")
    print("3. Install dependencies: pip install -r requirements.txt")
    print("4. Run the app: streamlit run app.py")


if __name__ == "__main__":
    main()
