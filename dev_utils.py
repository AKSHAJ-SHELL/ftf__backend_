"""
Quick reference for common development tasks.

Run with: python dev_utils.py [command]
"""
import asyncio
import sys
from database import supabase


async def test_supabase_connection():
    """Test Supabase connection."""
    try:
        response = supabase.table("contacts").select("*").limit(1).execute()
        print("✅ Supabase connection successful!")
        print(f"   Sample response: {response}")
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")


async def test_resend_connection():
    """Test Resend API connection."""
    try:
        from email_service import resend_client
        # Resend doesn't have a simple test endpoint, but we can check the client
        print("✅ Resend client initialized!")
        print(f"   API Key configured: {bool(resend_client.api_key)}")
    except Exception as e:
        print(f"❌ Resend initialization failed: {e}")


async def create_sample_contacts():
    """Create sample contacts for testing."""
    from database import create_contact
    
    samples = [
        ("alice@nonprofit.org", "Alice", "Smith"),
        ("bob@nonprofit.org", "Bob", "Jones"),
        ("charlie@nonprofit.org", "Charlie", "Brown"),
    ]
    
    for email, first_name, last_name in samples:
        try:
            result = await create_contact(email, first_name, last_name)
            print(f"✅ Created: {email}")
        except ValueError as e:
            if "already exists" in str(e):
                print(f"⚠️  Already exists: {email}")
            else:
                print(f"❌ Error: {e}")


async def list_all_contacts():
    """List all contacts."""
    from database import get_all_contacts
    
    try:
        contacts = await get_all_contacts()
        print(f"📋 Found {len(contacts)} contacts:")
        for contact in contacts:
            print(f"  - {contact['email']} ({contact['first_name']} {contact['last_name'] or ''})")
    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    """Run CLI commands."""
    if len(sys.argv) < 2:
        print("Usage: python dev_utils.py [command]")
        print("")
        print("Commands:")
        print("  test-supabase    - Test Supabase connection")
        print("  test-resend      - Test Resend API")
        print("  sample-contacts  - Create sample contacts")
        print("  list-contacts    - List all contacts")
        return
    
    command = sys.argv[1]
    
    if command == "test-supabase":
        await test_supabase_connection()
    elif command == "test-resend":
        await test_resend_connection()
    elif command == "sample-contacts":
        await create_sample_contacts()
    elif command == "list-contacts":
        await list_all_contacts()
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    asyncio.run(main())
