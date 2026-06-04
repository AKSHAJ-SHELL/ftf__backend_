"""Supabase database client and operations."""
import logging
from typing import Optional
from supabase import create_client
from config import settings

logger = logging.getLogger(__name__)

# Initialize Supabase client
supabase = create_client(settings.supabase_url, settings.supabase_key)


async def create_contact(email: str, first_name: str, last_name: Optional[str] = None) -> dict:
    """
    Create a new contact in Supabase.
    
    Args:
        email: Contact email address
        first_name: Contact's first name
        last_name: Contact's last name (optional)
        
    Returns:
        Created contact record
        
    Raises:
        Exception: If contact creation fails or email already exists
    """
    try:
        response = supabase.table("contacts").insert(
            {
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
            }
        ).execute()

        if response.data:
            logger.info(f"Contact created: {email}")
            return response.data[0]
        else:
            raise Exception("No data returned from insert")

    except Exception as e:
        logger.error(f"Error creating contact: {str(e)}")
        # Check if it's a unique constraint violation (duplicate email)
        if "unique" in str(e).lower() or "duplicate" in str(e).lower():
            raise ValueError(f"Email {email} already exists")
        raise


async def get_all_contacts() -> list[dict]:
    """
    Retrieve all contacts from Supabase.
    
    Returns:
        List of all contact records
        
    Raises:
        Exception: If retrieval fails
    """
    try:
        response = supabase.table("contacts").select("*").execute()
        logger.info(f"Retrieved {len(response.data)} contacts")
        return response.data

    except Exception as e:
        logger.error(f"Error retrieving contacts: {str(e)}")
        raise


async def get_contact_by_email(email: str) -> Optional[dict]:
    """
    Retrieve a contact by email address.
    
    Args:
        email: Contact email address
        
    Returns:
        Contact record if found, None otherwise
        
    Raises:
        Exception: If query fails
    """
    try:
        response = supabase.table("contacts").select("*").eq("email", email).execute()

        if response.data:
            return response.data[0]
        return None

    except Exception as e:
        logger.error(f"Error retrieving contact by email: {str(e)}")
        raise
