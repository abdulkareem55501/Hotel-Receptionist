"""
Booking Manager Tool

Manages booking lifecycle: create, read, modify, cancel.

Key Features:
- Create new bookings with validation
- Retrieve booking by ID or confirmation code
- Modify existing bookings (dates, room)
- Cancel bookings gracefully
- Prevent double-booking (date conflicts)
- Generate confirmation codes
- Calculate total price

Business Rules:
- check_out_date MUST be > check_in_date
- Room must exist
- Guest email must be unique
- No double-booking (date conflicts)
- Only specific status transitions allowed
"""

import logging
from datetime import datetime
from typing import Dict, Any, Optional
import random
import string
from sqlalchemy.orm import Session
from sqlalchemy import and_

from database import get_session
from models import Room, Booking, Guest, BookingStatus

logger = logging.getLogger(__name__)


def generate_confirmation_code(length: int = 8) -> str:
    """Generate random alphanumeric confirmation code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


def _check_date_conflicts(
    db: Session,
    room_id: int,
    check_in: datetime,
    check_out: datetime,
    exclude_booking_id: Optional[int] = None
) -> bool:
    """
    Check if room has conflicting bookings.

    Args:
        db: Database session
        room_id: Room ID to check
        check_in: Check-in date
        check_out: Check-out date
        exclude_booking_id: Booking ID to exclude (for modifications)

    Returns:
        True if conflicts exist, False if room is available
    """
    query = db.query(Booking).filter(
        and_(
            Booking.room_id == room_id,
            Booking.status.in_([
                BookingStatus.CONFIRMED.value,
                BookingStatus.CHECKED_IN.value
            ]),
            # Overlap check
            and_(check_out > Booking.check_in_date, check_in < Booking.check_out_date)
        )
    )

    if exclude_booking_id:
        query = query.filter(Booking.id != exclude_booking_id)

    return query.first() is not None


async def manage_booking(
    action: str,
    guest_name: Optional[str] = None,
    guest_email: Optional[str] = None,
    guest_phone: Optional[str] = None,
    room_id: Optional[int] = None,
    check_in_date: Optional[str] = None,
    check_out_date: Optional[str] = None,
    number_of_guests: Optional[int] = None,
    booking_id: Optional[int] = None,
    confirmation_code: Optional[str] = None,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Manage bookings: create, read, modify, or cancel.

    Args:
        action: "create" | "get" | "modify" | "cancel"
        guest_name: Guest full name (required for create)
        guest_email: Guest email (required for create, must be unique)
        guest_phone: Guest phone (optional)
        room_id: Room ID (required for create)
        check_in_date: Check-in date YYYY-MM-DD (required for create)
        check_out_date: Check-out date YYYY-MM-DD (required for create)
        number_of_guests: Number of guests (required for create)
        booking_id: Booking ID (required for modify/cancel/get)
        confirmation_code: Confirmation code (alternative to booking_id)
        notes: Special requests/notes

    Returns:
        Dictionary with success status and booking details/error
    """
    logger.info(f"📅 Booking action: {action}")

    db = get_session()
    try:
        # ====================================================================
        # CREATE BOOKING
        # ====================================================================
        if action == "create":
            # Validate required fields
            if not all([guest_name, guest_email, room_id, check_in_date, check_out_date, number_of_guests]):
                return {
                    "success": False,
                    "error": "Missing required fields for create: guest_name, guest_email, room_id, check_in_date, check_out_date, number_of_guests"
                }

            # Parse dates
            try:
                check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
                check_out = datetime.strptime(check_out_date, "%Y-%m-%d")
            except ValueError as e:
                return {"success": False, "error": f"Invalid date format: {str(e)}"}

            # Validate dates
            if check_out <= check_in:
                return {"success": False, "error": "Check-out must be after check-in"}

            # Verify room exists
            room = db.query(Room).filter(Room.id == room_id).first()
            if not room:
                return {"success": False, "error": f"Room {room_id} not found"}

            # Verify capacity
            if number_of_guests > room.capacity:
                return {
                    "success": False,
                    "error": f"Room capacity is {room.capacity}, but {number_of_guests} guests requested"
                }

            # Check for date conflicts
            if _check_date_conflicts(db, room_id, check_in, check_out):
                return {
                    "success": False,
                    "error": f"Room {room_id} is already booked for those dates"
                }

            # Check if guest email already exists
            existing_guest = db.query(Guest).filter(Guest.email == guest_email).first()
            if existing_guest:
                guest = existing_guest
                logger.info(f"   Using existing guest: {guest.id}")
            else:
                # Create new guest
                guest = Guest(
                    name=guest_name,
                    email=guest_email,
                    phone=guest_phone
                )
                db.add(guest)
                db.flush()  # Get guest.id without committing
                logger.info(f"   Created new guest: {guest.id}")

            # Calculate total price
            num_nights = (check_out - check_in).days
            total_price = num_nights * room.price_per_night

            # Create booking
            confirmation_code_generated = generate_confirmation_code()
            booking = Booking(
                guest_id=guest.id,
                room_id=room_id,
                check_in_date=check_in,
                check_out_date=check_out,
                number_of_guests=number_of_guests,
                status=BookingStatus.CONFIRMED.value,
                confirmation_code=confirmation_code_generated,
                total_price=total_price,
                notes=notes
            )
            db.add(booking)
            db.commit()

            logger.info(f"✅ Booking created: {booking.id} with code {confirmation_code_generated}")

            return {
                "success": True,
                "action": "create",
                "booking_id": booking.id,
                "confirmation_code": confirmation_code_generated,
                "guest_name": guest.name,
                "guest_email": guest.email,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "check_in_date": check_in_date,
                "check_out_date": check_out_date,
                "number_of_nights": num_nights,
                "price_per_night": room.price_per_night,
                "total_price": total_price,
                "status": "confirmed"
            }

        # ====================================================================
        # GET BOOKING
        # ====================================================================
        elif action == "get":
            if booking_id:
                booking = db.query(Booking).filter(Booking.id == booking_id).first()
            elif confirmation_code:
                booking = db.query(Booking).filter(Booking.confirmation_code == confirmation_code).first()
            else:
                return {"success": False, "error": "Provide either booking_id or confirmation_code"}

            if not booking:
                return {"success": False, "error": "Booking not found"}

            room = db.query(Room).filter(Room.id == booking.room_id).first()
            guest = db.query(Guest).filter(Guest.id == booking.guest_id).first()

            return {
                "success": True,
                "action": "get",
                "booking_id": booking.id,
                "confirmation_code": booking.confirmation_code,
                "guest_name": guest.name,
                "guest_email": guest.email,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "check_in_date": booking.check_in_date.strftime("%Y-%m-%d"),
                "check_out_date": booking.check_out_date.strftime("%Y-%m-%d"),
                "number_of_guests": booking.number_of_guests,
                "total_price": booking.total_price,
                "status": booking.status,
                "notes": booking.notes,
                "created_at": booking.created_at.isoformat()
            }

        # ====================================================================
        # MODIFY BOOKING
        # ====================================================================
        elif action == "modify":
            if not booking_id:
                return {"success": False, "error": "booking_id required for modify"}

            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return {"success": False, "error": f"Booking {booking_id} not found"}

            # Can only modify pending or confirmed bookings
            if booking.status not in [BookingStatus.PENDING.value, BookingStatus.CONFIRMED.value]:
                return {
                    "success": False,
                    "error": f"Cannot modify booking with status '{booking.status}'"
                }

            # Update fields if provided
            updated = False

            if check_in_date or check_out_date:
                new_check_in = datetime.strptime(check_in_date, "%Y-%m-%d") if check_in_date else booking.check_in_date
                new_check_out = datetime.strptime(check_out_date, "%Y-%m-%d") if check_out_date else booking.check_out_date

                if new_check_out <= new_check_in:
                    return {"success": False, "error": "Check-out must be after check-in"}

                # Check for conflicts with new dates
                if _check_date_conflicts(db, booking.room_id, new_check_in, new_check_out, booking_id):
                    return {"success": False, "error": "New dates conflict with other bookings"}

                booking.check_in_date = new_check_in
                booking.check_out_date = new_check_out
                updated = True

                # Recalculate total price
                room = db.query(Room).filter(Room.id == booking.room_id).first()
                num_nights = (new_check_out - new_check_in).days
                booking.total_price = num_nights * room.price_per_night

            if room_id:
                new_room = db.query(Room).filter(Room.id == room_id).first()
                if not new_room:
                    return {"success": False, "error": f"Room {room_id} not found"}

                # Check capacity
                if booking.number_of_guests > new_room.capacity:
                    return {
                        "success": False,
                        "error": f"New room capacity is {new_room.capacity}, but {booking.number_of_guests} guests booked"
                    }

                # Check for conflicts
                if _check_date_conflicts(db, room_id, booking.check_in_date, booking.check_out_date, booking_id):
                    return {"success": False, "error": "New room is not available for those dates"}

                booking.room_id = room_id
                updated = True

                # Recalculate price with new room
                num_nights = (booking.check_out_date - booking.check_in_date).days
                booking.total_price = num_nights * new_room.price_per_night

            if notes is not None:
                booking.notes = notes
                updated = True

            if not updated:
                return {"success": False, "error": "No fields provided to update"}

            db.commit()
            logger.info(f"✅ Booking {booking_id} modified")

            return {
                "success": True,
                "action": "modify",
                "booking_id": booking.id,
                "confirmation_code": booking.confirmation_code,
                "message": "Booking updated successfully"
            }

        # ====================================================================
        # CANCEL BOOKING
        # ====================================================================
        elif action == "cancel":
            if not booking_id:
                return {"success": False, "error": "booking_id required for cancel"}

            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return {"success": False, "error": f"Booking {booking_id} not found"}

            # Can only cancel confirmed, pending, or checked-in bookings
            if booking.status == BookingStatus.CANCELLED.value:
                return {"success": False, "error": "Booking is already cancelled"}

            old_status = booking.status
            booking.status = BookingStatus.CANCELLED.value
            db.commit()

            logger.info(f"✅ Booking {booking_id} cancelled (was {old_status})")

            return {
                "success": True,
                "action": "cancel",
                "booking_id": booking.id,
                "confirmation_code": booking.confirmation_code,
                "message": f"Booking cancelled successfully. Refund policy applies."
            }

        else:
            return {
                "success": False,
                "error": f"Unknown action: {action}. Use 'create', 'get', 'modify', or 'cancel'"
            }

    except Exception as e:
        logger.error(f"❌ Booking operation failed: {str(e)}")
        db.rollback()
        return {"success": False, "error": f"Database error: {str(e)}"}

    finally:
        db.close()
