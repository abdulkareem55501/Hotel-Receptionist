"""
Seed database with realistic hotel data.

Populates:
- 30 rooms (4 types: Standard, Deluxe, Suite, Presidential)
- 20+ FAQs with embeddings for semantic search
- Sample guests and bookings

Production Notes:
- This is idempotent: safe to run multiple times
- Checks for existing data (doesn't duplicate)
- Computes FAQ embeddings using Sentence Transformers
- Creates realistic hotel data (NexCell Premium Hotel)

Usage:
    from seed_data import seed_database
    seed_database()
"""

import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Room, FAQ, Guest, Booking, BookingStatus
from database import get_session
import random
import string

logger = logging.getLogger(__name__)

# Hotel configuration
HOTEL_NAME = "NexCell Premium Hotel"
HOTEL_LOCATION = "San Francisco, CA"

# Room configuration
ROOM_INVENTORY = [
    # Standard Rooms (Floor 1-2, 10 rooms)
    {
        "room_number": f"10{i}",
        "floor": 1,
        "room_type": "Standard",
        "price_per_night": 120.0,
        "capacity": 1,
        "amenities": "WiFi,AC,TV,Work Desk,Shower",
        "view": "City",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Comfortable standard room with city view, perfect for business travelers"
    }
    for i in range(1, 6)
] + [
    {
        "room_number": f"20{i}",
        "floor": 2,
        "room_type": "Standard",
        "price_per_night": 120.0,
        "capacity": 1,
        "amenities": "WiFi,AC,TV,Work Desk,Shower",
        "view": "Courtyard",
        "is_accessible": True,
        "smoking_allowed": False,
        "description": "Accessible standard room with courtyard view"
    }
    for i in range(1, 6)
] + [
    # Deluxe Rooms (Floor 3-4, 10 rooms)
    {
        "room_number": f"30{i}",
        "floor": 3,
        "room_type": "Deluxe",
        "price_per_night": 200.0,
        "capacity": 2,
        "amenities": "WiFi,AC,TV,Mini-bar,Safe,Bathrobes,Slippers,Work Desk,Shower,Bathtub",
        "view": "Ocean",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Spacious deluxe room with premium ocean view, perfect for couples"
    }
    for i in range(1, 6)
] + [
    {
        "room_number": f"40{i}",
        "floor": 4,
        "room_type": "Deluxe",
        "price_per_night": 200.0,
        "capacity": 2,
        "amenities": "WiFi,AC,TV,Mini-bar,Safe,Bathrobes,Slippers,Work Desk,Shower,Bathtub",
        "view": "City",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Deluxe room with city skyline view"
    }
    for i in range(1, 6)
] + [
    # Suite Rooms (Floor 5, 7 rooms)
    {
        "room_number": f"50{i}",
        "floor": 5,
        "room_type": "Suite",
        "price_per_night": 350.0,
        "capacity": 4,
        "amenities": "WiFi,AC,TV,Mini-bar,Safe,Bathrobes,Slippers,Living Room,Work Desk,Shower,Jacuzzi,Espresso Machine",
        "view": "Ocean",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Luxurious suite with living room and stunning ocean views"
    }
    for i in range(1, 5)
] + [
    {
        "room_number": f"50{i}",
        "floor": 5,
        "room_type": "Suite",
        "price_per_night": 350.0,
        "capacity": 4,
        "amenities": "WiFi,AC,TV,Mini-bar,Safe,Bathrobes,Slippers,Living Room,Work Desk,Shower,Jacuzzi",
        "view": "Garden",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Suite with garden view and separate living area"
    }
    for i in range(5, 8)
] + [
    # Presidential Suite (Floor 6, 3 rooms)
    {
        "room_number": f"60{i}",
        "floor": 6,
        "room_type": "Presidential",
        "price_per_night": 500.0,
        "capacity": 6,
        "amenities": "WiFi,AC,Premium TV,Premium Mini-bar,Safe,Bathrobes,Slippers,Dining Area,Living Room,Work Desk,Master Bath,Shower,Jacuzzi,Espresso Machine,Butler Service",
        "view": "Ocean & City",
        "is_accessible": False,
        "smoking_allowed": False,
        "description": "Ultimate luxury: presidential suite with panoramic views and butler service"
    }
    for i in range(1, 4)
]

# FAQ data for semantic search
FAQS_DATA = [
    {
        "question": "What time is check-in and check-out?",
        "answer": "Check-in is at 3:00 PM and check-out is at 11:00 AM. Early check-in and late check-out are available upon request subject to availability.",
        "category": "checkin"
    },
    {
        "question": "Is WiFi included in my stay?",
        "answer": "Yes, complimentary high-speed WiFi is included in all room rates. You can connect to 'NexCell-Guest' network using the password on your welcome card.",
        "category": "amenities"
    },
    {
        "question": "What is your cancellation policy?",
        "answer": "Cancellations made up to 7 days before arrival receive a full refund. Cancellations within 7 days are subject to one night's room charge.",
        "category": "policies"
    },
    {
        "question": "Do you allow pets in the rooms?",
        "answer": "We welcome well-behaved pets! There is a $50 per night pet fee. Please inform us when booking or at check-in.",
        "category": "policies"
    },
    {
        "question": "Is parking available at the hotel?",
        "answer": "Yes, complimentary self-parking is available for all guests. Valet parking is also available for $25 per night.",
        "category": "amenities"
    },
    {
        "question": "How do I access the hotel gym and pool?",
        "answer": "Complimentary access to our fitness center and outdoor pool is available 24/7 for all guests. Pool hours are 7 AM to 9 PM.",
        "category": "amenities"
    },
    {
        "question": "What dining options are available?",
        "answer": "We offer an on-site restaurant open from 6 AM to 11 PM, room service 24/7, and a lounge bar with happy hour daily from 5-7 PM.",
        "category": "dining"
    },
    {
        "question": "Is the hotel accessible for guests with disabilities?",
        "answer": "Yes, the hotel has accessible rooms, elevators, ramps, and accessible dining areas. Please let us know your needs when booking.",
        "category": "accessibility"
    },
    {
        "question": "How can I make a restaurant reservation?",
        "answer": "Call our concierge at ext. 5555 or use the tablet in your room. We recommend reservations during peak hours (dinner 6-8 PM).",
        "category": "dining"
    },
    {
        "question": "What is included with the room?",
        "answer": "Your room includes WiFi, cable TV, room safe, mini-bar, bathrobe, and slippers. Complimentary toiletries are available in the bathroom.",
        "category": "amenities"
    },
    {
        "question": "Can I extend my stay?",
        "answer": "Yes, extension requests can be made at the front desk based on availability. We'll provide the best available rate.",
        "category": "booking"
    },
    {
        "question": "How do I report maintenance issues?",
        "answer": "Call the front desk at 0 (zero) from any room phone or use the maintenance request option on the in-room tablet.",
        "category": "support"
    },
    {
        "question": "What is the smoking policy?",
        "answer": "Smoking is not permitted in any guest rooms or common areas. Designated smoking areas are available on the patio.",
        "category": "policies"
    },
    {
        "question": "How do I arrange airport transportation?",
        "answer": "Contact our concierge to arrange airport shuttle, taxi, or rideshare. Complimentary shuttle service runs every 2 hours.",
        "category": "services"
    },
    {
        "question": "Is breakfast included in my room rate?",
        "answer": "Continental breakfast is complimentary for all guests. Served daily 6-10 AM in the dining room.",
        "category": "dining"
    },
    {
        "question": "How can I contact the front desk?",
        "answer": "Press 0 from any room phone to reach the front desk 24/7. You can also email concierge@nexcellhotel.com",
        "category": "support"
    },
    {
        "question": "What is the password for the WiFi?",
        "answer": "The WiFi network is 'NexCell-Guest' and the password is on the card in your room. Contact the front desk if you need it again.",
        "category": "technical"
    },
    {
        "question": "Do you have a business center?",
        "answer": "Yes, complimentary business center with printing, faxing, and computer access is available 24/7 on the 2nd floor.",
        "category": "amenities"
    },
    {
        "question": "How do I request housekeeping?",
        "answer": "Place the 'Cleaning Please' sign on your door or call housekeeping at ext. 5577. Service available 8 AM to 8 PM.",
        "category": "support"
    },
    {
        "question": "What if I lose my room key?",
        "answer": "Report lost keys to the front desk immediately. Replacement key is complimentary for the first replacement.",
        "category": "support"
    }
]

# Sample guest data
SAMPLE_GUESTS = [
    {"name": "Alice Johnson", "email": "alice.johnson@example.com", "phone": "+1-555-0101"},
    {"name": "Bob Smith", "email": "bob.smith@example.com", "phone": "+1-555-0102"},
    {"name": "Carol White", "email": "carol.white@example.com", "phone": "+1-555-0103"},
    {"name": "David Brown", "email": "david.brown@example.com", "phone": "+1-555-0104"},
    {"name": "Emma Davis", "email": "emma.davis@example.com", "phone": "+1-555-0105"},
]


def generate_confirmation_code(length: int = 8) -> str:
    """Generate a random confirmation code (alphanumeric)."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


def seed_rooms(db: Session) -> None:
    """Create room inventory if not already present."""
    if db.query(Room).count() > 0:
        logger.info(" Rooms already exist, skipping room seeding")
        return

    logger.info("🏨 Seeding rooms...")
    rooms = []
    for room_data in ROOM_INVENTORY:
        room = Room(**room_data)
        rooms.append(room)

    db.add_all(rooms)
    db.commit()
    logger.info(f" Created {len(rooms)} rooms")


def seed_faqs(db: Session) -> None:
    """Create FAQs with embeddings if not already present."""
    if db.query(FAQ).count() > 0:
        logger.info(" FAQs already exist, skipping FAQ seeding")
        return

    logger.info("📚 Seeding FAQs with embeddings...")

    try:
        from sentence_transformers import SentenceTransformer
        # Load embedding model (downloads on first use)
        model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info(" Loaded Sentence Transformers model")
    except ImportError:
        logger.warning("  Sentence Transformers not installed. FAQs will be created without embeddings.")
        model = None

    faqs = []
    for faq_data in FAQS_DATA:
        # Compute embedding
        if model:
            question_embedding = model.encode(faq_data["question"])
            faq_data["embedding"] = str(question_embedding.tolist())

        faq = FAQ(**faq_data)
        faqs.append(faq)

    db.add_all(faqs)
    db.commit()
    logger.info(f" Created {len(faqs)} FAQs with semantic embeddings")


def seed_guests(db: Session) -> None:
    """Create sample guests if not already present."""
    if db.query(Guest).count() > 0:
        logger.info(" Guests already exist, skipping guest seeding")
        return

    logger.info("👥 Seeding sample guests...")
    guests = []
    for guest_data in SAMPLE_GUESTS:
        guest = Guest(**guest_data)
        guests.append(guest)

    db.add_all(guests)
    db.commit()
    logger.info(f" Created {len(guests)} sample guests")


def seed_bookings(db: Session) -> None:
    """Create sample bookings if not already present."""
    if db.query(Booking).count() > 0:
        logger.info(" Bookings already exist, skipping booking seeding")
        return

    logger.info("📅 Seeding sample bookings...")

    guests = db.query(Guest).all()
    rooms = db.query(Room).all()

    if not guests or not rooms:
        logger.warning("  No guests or rooms found. Skipping bookings.")
        return

    bookings = []
    today = datetime.utcnow()

    # Create diverse bookings
    booking_configs = [
        # Confirmed bookings (past and future)
        {
            "guest": guests[0],
            "room": rooms[2],  # Deluxe
            "check_in": today + timedelta(days=1),
            "check_out": today + timedelta(days=4),
            "status": BookingStatus.CONFIRMED.value,
            "notes": "Business trip, requires late checkout"
        },
        {
            "guest": guests[1],
            "room": rooms[5],  # Deluxe
            "check_in": today + timedelta(days=10),
            "check_out": today + timedelta(days=14),
            "status": BookingStatus.CONFIRMED.value,
            "notes": "Honeymoon suite requested"
        },
        # Pending booking
        {
            "guest": guests[2],
            "room": rooms[10],  # Suite
            "check_in": today + timedelta(days=20),
            "check_out": today + timedelta(days=24),
            "status": BookingStatus.PENDING.value,
            "notes": "Awaiting confirmation"
        },
        # Completed booking (past)
        {
            "guest": guests[3],
            "room": rooms[0],  # Standard
            "check_in": today - timedelta(days=30),
            "check_out": today - timedelta(days=27),
            "status": BookingStatus.COMPLETED.value,
            "notes": "Previous guest"
        },
        # Checked-in booking
        {
            "guest": guests[4],
            "room": rooms[8],  # Deluxe
            "check_in": today,
            "check_out": today + timedelta(days=3),
            "status": BookingStatus.CHECKED_IN.value,
            "notes": "Currently in house"
        },
    ]

    for config in booking_configs:
        check_in = config.pop("check_in")
        check_out = config.pop("check_out")
        guest = config.pop("guest")
        room = config.pop("room")

        nights = (check_out - check_in).days
        total_price = nights * room.price_per_night

        booking = Booking(
            guest_id=guest.id,
            room_id=room.id,
            check_in_date=check_in,
            check_out_date=check_out,
            number_of_guests=1,
            confirmation_code=generate_confirmation_code(),
            total_price=total_price,
            **config
        )
        bookings.append(booking)

    db.add_all(bookings)
    db.commit()
    logger.info(f" Created {len(bookings)} sample bookings")


def seed_database() -> None:
    """
    Main seeding function: populates database with sample data.

    Idempotent: safe to call multiple times (checks for existing data).
    """
    logger.info("=" * 50)
    logger.info(f"🏨 Seeding {HOTEL_NAME} database")
    logger.info("=" * 50)

    db = get_session()
    try:
        seed_rooms(db)
        seed_faqs(db)
        seed_guests(db)
        seed_bookings(db)
        logger.info("=" * 50)
        logger.info(" Database seeding complete!")
        logger.info("=" * 50)
    except Exception as e:
        logger.error(f" Seeding failed: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    # Direct execution for testing
    import sys
    sys.path.insert(0, ".")
    seed_database()
