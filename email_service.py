"""Email sending functionality via Resend."""
import logging
import resend
from config import settings

logger = logging.getLogger(__name__)

# Configure the Resend SDK with the API key from settings
resend.api_key = settings.resend_api_key


async def send_personalized_email(
    to_email: str,
    first_name: str,
    subject: str,
    body_template: str,
) -> str:
    """
    Send a personalized email via Resend.
    
    Args:
        to_email: Recipient email address
        first_name: Recipient's first name for personalization
        subject: Email subject line
        body_template: Email body (supports {first_name} placeholder)
        
    Returns:
        Email message ID from Resend
        
    Raises:
        Exception: If email sending fails
    """
    try:
        # Personalize subject and body with first_name
        personalized_subject = subject.format(first_name=first_name)
        personalized_body = body_template.format(first_name=first_name)

        # Send email via Resend
        params = {
            "from": "noreply@nonprofit.org",  # Adjust as needed or make configurable
            "to": to_email,
            "subject": personalized_subject,
            "html": f"<p>{personalized_body.replace(chr(10), '<br>')}</p>",
        }

        response = await resend.Emails.send_async(params)

        if response.get("id"):
            logger.info(f"Email sent successfully to {to_email}: {response['id']}")
            return response["id"]
        else:
            raise Exception(f"Failed to send email: {response}")

    except Exception as e:
        logger.error(f"Error sending email to {to_email}: {str(e)}")
        raise


async def send_bulk_emails(
    contacts: list[dict],
    subject: str,
    body_template: str,
) -> dict:
    """
    Send personalized emails to multiple contacts.
    
    Args:
        contacts: List of contact dictionaries with email and first_name
        subject: Email subject template
        body_template: Email body template with {first_name} placeholder
        
    Returns:
        Dictionary with sent count, failed list, and details
    """
    sent_count = 0
    failed_emails = []
    message_ids = []

    for contact in contacts:
        try:
            message_id = await send_personalized_email(
                to_email=contact["email"],
                first_name=contact["first_name"],
                subject=subject,
                body_template=body_template,
            )
            sent_count += 1
            message_ids.append(message_id)
        except Exception as e:
            logger.warning(f"Failed to send email to {contact['email']}: {str(e)}")
            failed_emails.append(
                {
                    "email": contact["email"],
                    "error": str(e),
                }
            )

    return {
        "sent_count": sent_count,
        "failed_count": len(failed_emails),
        "total": len(contacts),
        "failed_emails": failed_emails,
        "message_ids": message_ids,
    }
