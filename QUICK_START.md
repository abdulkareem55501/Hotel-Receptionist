# Quick Start Guide - AI Hotel Receptionist

## Prerequisites

- Python 3.12+
- pip (Python package manager)
- Git (optional, for version control)
- A Google Gemini API key (get from https://ai.google.dev/)

---

## Setup (5 minutes)

### 1. Navigate to Project Directory

```bash
cd g:\Techinal Assesment
```

### 2. Create Python Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI & Uvicorn (web server)
- SQLAlchemy (ORM)
- Sentence Transformers (embeddings)
- ChromaDB (vector database)
- Google Generative AI (Gemini LLM)
- LangGraph (agent framework)
- And more...

### 4. Set Environment Variables

Copy `.env.example` to `.env`:

```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

Edit `.env` and set your Gemini API key:

```
GEMINI_API_KEY=your-api-key-here
```

That's it! Everything else has defaults.

---

## Running the Application

### Option 1: Run with Python (Recommended for Development)

```bash
python backend/main.py
```

You should see:
```
🚀 Starting Development Server
Environment: development
Server: 0.0.0.0:8000
Debug: True
Docs: http://localhost:8000/docs
```

### Option 2: Run with Uvicorn Directly

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### Option 3: Run in Production Mode

```bash
ENVIRONMENT=production python backend/main.py
```

---

## Testing the System

Run the comprehensive test suite:

```bash
python test_system.py
```

This will:
✅ Test configuration loading
✅ Test database initialization
✅ Test seed data loading
✅ Test all 6 MCP tools
✅ Test LangGraph agent
✅ Test FastAPI endpoints

Expected output:
```
✅ Passed: 15
❌ Failed: 0
Total Tests: 15
Success Rate: 100.0%

🎉 All tests passed!
```

---

## Testing Endpoints Manually

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "hotel": "NexCell Premium Hotel",
  "environment": "development",
  "version": "1.0.0"
}
```

### 2. Initialize Session

```bash
curl -X POST http://localhost:8000/api/session
```

Response:
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "hotel_name": "NexCell Premium Hotel",
  "welcome_message": "Welcome to NexCell Premium Hotel! How can I help you with your stay today?"
}
```

### 3. Send Chat Message

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "I want to book a room for July 15-20"
  }'
```

Response:
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "response": "Great! I'd love to help you book a room...",
  "tool_calls": [...],
  "timestamp": "2026-07-09T15:30:45.123456"
}
```

### 4. Check Availability

```bash
curl "http://localhost:8000/api/availability?check_in=2026-07-15&check_out=2026-07-20"
```

### 5. Get Hotel Info

```bash
curl http://localhost:8000/api/hotel/info
```

### 6. View API Documentation

Open your browser:
```
http://localhost:8000/docs
```

This shows interactive Swagger documentation for all endpoints!

---

## Project Structure

```
hotel-ai-receptionist/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── main.py                # Entry point
│   ├── agent.py               # LangGraph agent
│   ├── config.py              # Configuration
│   ├── database.py            # Database setup
│   ├── logging_config.py      # Logging
│   ├── memory.py              # Conversation memory
│   ├── models.py              # Database models
│   ├── mcp_server.py          # MCP server
│   ├── prompts.py             # Agent prompts
│   ├── rag.py                 # ChromaDB setup
│   ├── schemas.py             # API schemas
│   ├── seed_data.py           # Sample data
│   └── tools/
│       ├── availability.py    # Room availability checker
│       ├── booking.py         # Booking manager
│       ├── email.py           # Email sender
│       ├── faq.py             # FAQ search
│       ├── preferences.py     # Room recommender
│       └── weather.py         # Weather tool
│
├── test_system.py             # Comprehensive test suite
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
└── QUICK_START.md           # This file
```

---

## Key Architecture Points

### 1. Database (SQLite)
- Zero configuration (file-based)
- 5 tables: Rooms, Bookings, Guests, FAQs, Preferences
- Auto-seeded with realistic data

### 2. MCP Tools (6 Total)
- `check_availability` - Check room availability
- `manage_booking` - CRUD bookings
- `search_faq` - Semantic FAQ search (AI-powered)
- `recommend_room` - Smart room recommendations
- `send_email` - Send confirmations
- `get_weather` - Weather information

### 3. LangGraph Agent
- Maintains conversation memory
- Routes to appropriate tools
- Uses Google Gemini for NLP
- Produces natural responses

### 4. FastAPI Backend
- RESTful API with type validation
- WebSocket ready (for future voice)
- CORS enabled for frontend
- Auto-generated docs at `/docs`

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"

```bash
pip install -r requirements.txt
```

### "GEMINI_API_KEY not set"

1. Get API key from https://ai.google.dev/
2. Add to `.env`:
   ```
   GEMINI_API_KEY=your-key-here
   ```

### "Port 8000 already in use"

```bash
ENVIRONMENT=development python backend/main.py --port 8001
```

### Tests are failing

1. Check Python version (need 3.12+)
   ```bash
   python --version
   ```

2. Ensure all dependencies installed
   ```bash
   pip install -r requirements.txt --upgrade
   ```

3. Check `.env` file is set up correctly
   ```bash
   cat .env
   ```

---

## Next Steps

After confirming tests pass:

1. **Frontend Development** (React)
   - Chat UI component
   - Voice button
   - Professional styling
   - Deployment to Vercel

2. **Docker & Production**
   - Dockerfile
   - docker-compose.yml
   - Railway deployment

3. **Documentation**
   - Architecture diagrams
   - API documentation
   - Deployment guide

---

## API Examples

### Book a Room

```bash
curl -X POST http://localhost:8000/api/booking \
  -H "Content-Type: application/json" \
  -d '{
    "guest_name": "John Doe",
    "guest_email": "john@example.com",
    "room_id": 1,
    "check_in_date": "2026-07-15",
    "check_out_date": "2026-07-20",
    "number_of_guests": 2
  }'
```

### Search FAQs

```bash
curl "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is your cancellation policy?"
  }'
```

---

## Performance Notes

- **First start**: ~5-10 seconds (model loading)
- **Subsequent requests**: <1 second (cached models)
- **Database**: SQLite handles 100+ concurrent users
- **Vector search**: <100ms for FAQ queries

---

## Database Persistence

Data is stored in:
```
hotel_receptionist.db
```

This is a SQLite file. To reset the database:

```bash
# Backup first
cp hotel_receptionist.db hotel_receptionist.db.backup

# Delete to reset (will recreate on startup)
rm hotel_receptionist.db
```

---

## Logs

Logs are stored in:
```
logs/hotel_receptionist_YYYYMMDD.log
```

View logs:
```bash
# Last 50 lines
tail -50 logs/hotel_receptionist_*.log

# Real-time
tail -f logs/hotel_receptionist_*.log
```

---

## Success Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with GEMINI_API_KEY
- [ ] Tests pass (`python test_system.py`)
- [ ] Server starts (`python backend/main.py`)
- [ ] API docs accessible (`http://localhost:8000/docs`)
- [ ] Health check passes (`curl http://localhost:8000/health`)

---

## Need Help?

Check the logs:
```bash
tail -f logs/hotel_receptionist_*.log
```

View API docs:
```
http://localhost:8000/docs
```

All error messages are logged with context!

---

## Production Deployment

### Railway

1. Connect GitHub repo
2. Set environment variables in Railway dashboard
3. Deploy!

### Docker

```bash
docker build -t hotel-receptionist .
docker run -p 8000:8000 -e GEMINI_API_KEY=xxx hotel-receptionist
```

---

**Ready? Let's go! 🚀**

Run: `python backend/main.py`
