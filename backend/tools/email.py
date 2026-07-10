"""
Email Notification Tool

Sends confirmation emails and notifications to guests.

Key Features:
- Mocks email sending (no SMTP dependency)
- Supports multiple email types
- Formats professional email templates
- Logs email sending for audit trail
- Returns confirmation status

Email Types:
1. booking_confirmation - New booking created
2. booking_cancellation - Booking cancelled
3. booking_modification - Booking modified
4. general_inquiry - Generic guest inquiry

Production Note:
For production, replace mock_send_email() with actual SMTP client
(smtplib or third-party service like SendGrid, Mailgun)
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def _format_confirmation_email(
    recipient_name: str,
    booking_details: Optional[Dict[str, Any]] = None
) -> str:
    """Format booking confirmation email body."""
    body = f"""
Dear {recipient_name},

Thank you for booking with NexCell Premium Hotel! We're excited to welcome you.

BOOKING CONFIRMATION DETAILS
{'=' * 50}
Confirmation Code: {booking_details.get('confirmation_code', 'N/A')}
Room: {booking_details.get('room_number', 'N/A')} ({booking_details.get('room_type', 'N/A')})
Check-in: {booking_details.get('check_in_date', 'N/A')} (3:00 PM)
Check-out: {booking_details.get('check_out_date', 'N/A')} (11:00 AM)
Number of Guests: {booking_details.get('number_of_guests', 'N/A')}
Total Price: ${booking_details.get('total_price', 0):.2f}

WHAT TO EXPECT
{'=' * 50}
✅ Your room is reserved and ready
✅ Early check-in available (subject to availability)
✅ Late checkout available for $25/hour
✅ 24/7 front desk support

HOTEL AMENITIES
{'=' * 50}
🏊 Outdoor pool (7 AM - 9 PM)
💪 Fitness center (24/7)
🍽️ On-site restaurant & room service (24/7)
🚗 Complimentary self-parking
📶 Complimentary WiFi

QUESTIONS?
{'=' * 50}
Call our concierge: +1-555-HOTEL-1
Email: reservations@nexcellhotel.com

We look forward to your stay!

Best regards,
NexCell Premium Hotel Team
San Francisco, CA
"""
    return body


def _format_cancellation_email(
    recipient_name: str,
    booking_details: Optional[Dict[str, Any]] = None
) -> str:
    """Format booking cancellation email body."""
    body = f"""
Dear {recipient_name},

Your booking has been cancelled as requested.

CANCELLATION DETAILS
{'=' * 50}
Confirmation Code: {booking_details.get('confirmation_code', 'N/A')}
Original Check-in: {booking_details.get('check_in_date', 'N/A')}
Cancellation Date: {datetime.now().strftime('%Y-%m-%d')}

REFUND INFORMATION
{'=' * 50}
Refunds are processed within 5-7 business days.
If you have questions about your refund, please contact:
reservations@nexcellhotel.com

We hope to welcome you again in the future!

Best regards,
NexCell Premium Hotel Team
"""
    return body


def _format_modification_email(
    recipient_name: str,
    booking_details: Optional[Dict[str, Any]] = None
) -> str:
    """Format booking modification email body."""
    body = f"""
Dear {recipient_name},

Your booking has been modified. Here are the updated details:

UPDATED BOOKING DETAILS
{'=' * 50}
Confirmation Code: {booking_details.get('confirmation_code', 'N/A')}
New Check-in: {booking_details.get('check_in_date', 'N/A')}
New Check-out: {booking_details.get('check_out_date', 'N/A')}
Room: {booking_details.get('room_number', 'N/A')}
New Total: ${booking_details.get('total_price', 0):.2f}

If this is not what you requested, please contact us immediately.

Best regards,
NexCell Premium Hotel Team
"""
    return body


def _format_general_inquiry_email(
    recipient_name: str,
    message: Optional[str] = None
) -> str:
    """Format general inquiry response."""
    body = f"""
Dear {recipient_name},

Thank you for contacting NexCell Premium Hotel!

We have received your inquiry and will respond within 24 hours.

Message Received: {message or 'N/A'}

If you need immediate assistance, please call our concierge at +1-555-HOTEL-1

Best regards,
NexCell Premium Hotel Team
"""
    return body


def mock_send_email(
    recipient_email: str,
    recipient_name: str,
    email_type: str,
    subject: str,
    body: str
) -> bool:
    """
    Mock email sending (replace with real SMTP in production).

    In production, integrate with:
    - smtplib (built-in)
    - SendGrid API
    - Mailgun API
    - AWS SES
    """
    logger.info(f"📧 Mock Email Sent")
    logger.info(f"   To: {recipient_email}")
    logger.info(f"   Name: {recipient_name}")
    logger.info(f"   Type: {email_type}")
    logger.info(f"   Subject: {subject}")
    logger.info(f"   Body (first 100 chars): {body[:100]}...")
    return True


async def send_email(
    recipient_email: str,
    recipient_name: str,
    email_type: str,
    booking_details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Send email notification to guest.

    Args:
        recipient_email: Guest email address
        recipient_name: Guest name for greeting
        email_type: Type of email (booking_confirmation, booking_cancellation, etc.)
        booking_details: Booking info (for booking emails)

    Returns:
        Dictionary with:
        - success: True if email sent
        - message: Confirmation message
        - error: Error message if failed
    """
    logger.info(f"📧 Sending {email_type} email to {recipient_email}")

    try:
        # Validate inputs
        if not recipient_email or "@" not in recipient_email:
            return {
                "success": False,
                "error": f"Invalid email address: {recipient_email}"
            }

        if not recipient_name:
            return {
                "success": False,
                "error": "Recipient name required"
            }

        # Format email based on type
        if email_type == "booking_confirmation":
            subject = f"✅ Booking Confirmed - {booking_details.get('confirmation_code', 'N/A')}"
            body = _format_confirmation_email(recipient_name, booking_details)

        elif email_type == "booking_cancellation":
            subject = f"❌ Booking Cancelled - {booking_details.get('confirmation_code', 'N/A')}"
            body = _format_cancellation_email(recipient_name, booking_details)

        elif email_type == "booking_modification":
            subject = f"📝 Booking Updated - {booking_details.get('confirmation_code', 'N/A')}"
            body = _format_modification_email(recipient_name, booking_details)

        elif email_type == "general_inquiry":
            subject = "Thank you for contacting NexCell Hotel"
            body = _format_general_inquiry_email(recipient_name)

        else:
            return {
                "success": False,
                "error": f"Unknown email type: {email_type}"
            }

        # Send email (mocked)
        success = mock_send_email(
            recipient_email,
            recipient_name,
            email_type,
            subject,
            body
        )

        if success:
            logger.info(f"✅ Email sent to {recipient_email}")
            return {
                "success": True,
                "message": f"Email sent to {recipient_email}",
                "email_type": email_type,
                "recipient": recipient_email
            }
        else:
            logger.error(f"❌ Failed to send email to {recipient_email}")
            return {
                "success": False,
                "error": f"Failed to send email to {recipient_email}"
            }

    except Exception as e:
        logger.error(f"❌ Email sending error: {str(e)}")
        return {
            "success": False,
            "error": f"Email service error: {str(e)}"
        }
