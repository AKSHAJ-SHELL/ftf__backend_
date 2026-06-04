"""Main FastAPI application."""
import logging
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from schemas import (
    ContactCreate,
    ContactResponse,
    SendEmailRequest,
    EmailSentResponse,
    ErrorResponse,
)
from database import create_contact, get_all_contacts, get_contact_by_email
from email_service import send_bulk_emails

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Nonprofit Backend API",
    description="Lightweight API for managing contacts and sending personalized emails",
    version="0.1.0",
    debug=settings.debug,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Log application startup."""
    logger.info("FastAPI application started")


@app.on_event("shutdown")
async def shutdown_event():
    """Log application shutdown."""
    logger.info("FastAPI application shutting down")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "message": "Service is running"}


@app.post(
    "/api/contacts",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Duplicate email or validation error"},
        500: {"model": ErrorResponse, "description": "Server error"},
    },
)
async def add_contact(contact: ContactCreate):
    """
    Create a new contact.
    
    Accepts email, first_name, and optional last_name.
    Returns the created contact record with ID and timestamp.
    
    - **email**: Email address (must be unique)
    - **first_name**: Contact's first name
    - **last_name**: Contact's last name (optional)
    """
    try:
        # Check if contact already exists
        existing = await get_contact_by_email(contact.email)
        if existing:
            logger.warning(f"Attempted to create duplicate contact: {contact.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contact with this email already exists",
            )

        # Create contact in Supabase
        result = await create_contact(
            email=contact.email,
            first_name=contact.first_name,
            last_name=contact.last_name,
        )

        logger.info(f"Contact created successfully: {contact.email}")
        return ContactResponse(**result)

    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Error creating contact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create contact",
        )


@app.post(
    "/api/send-email",
    response_model=EmailSentResponse,
    responses={
        400: {"model": ErrorResponse, "description": "No contacts found"},
        500: {"model": ErrorResponse, "description": "Email sending failed"},
    },
)
async def send_email(request: SendEmailRequest):
    """
    Send personalized emails to all contacts.
    
    Fetches all contacts from the database, personalizes the email template
    with each contact's first name, and sends via Resend.
    
    - **subject**: Email subject (supports {first_name} placeholder)
    - **body_template**: Email body (supports {first_name} placeholder)
    
    Example:
    ```json
    {
        "subject": "Hello {first_name}!",
        "body_template": "Hi {first_name},\\n\\nThank you for your support!\\n\\nBest regards"
    }
    ```
    """
    try:
        # Retrieve all contacts
        contacts = await get_all_contacts()

        if not contacts:
            logger.warning("Attempted to send email but no contacts found")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No contacts found in database",
            )

        logger.info(f"Sending personalized emails to {len(contacts)} contacts")

        # Send bulk personalized emails
        result = await send_bulk_emails(
            contacts=contacts,
            subject=request.subject,
            body_template=request.body_template,
        )

        logger.info(f"Email campaign completed: {result['sent_count']} sent, {result['failed_count']} failed")

        # Return summary
        return EmailSentResponse(
            status="success" if result["failed_count"] == 0 else "partial",
            message=f"Sent to {result['sent_count']} of {result['total']} contacts",
            recipients_count=result["sent_count"],
        )

    except Exception as e:
        logger.error(f"Error sending emails: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send emails",
        )


@app.get("/api/contacts")
async def list_contacts():
    """
    Retrieve all contacts.
    
    Returns a list of all contact records in the database.
    """
    try:
        contacts = await get_all_contacts()
        logger.info(f"Retrieved {len(contacts)} contacts")
        return {"contacts": contacts, "count": len(contacts)}

    except Exception as e:
        logger.error(f"Error retrieving contacts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve contacts",
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
