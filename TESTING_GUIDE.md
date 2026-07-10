# Complete System Testing Guide

## 🎯 Objective

Verify that the entire AI Hotel Receptionist system works end-to-end:
- Backend API ✅
- Database operations ✅
- MCP Tools ✅
- LangGraph Agent ✅
- React Frontend ✅
- Real-time chat ✅
- Booking creation ✅

---

## 📋 Pre-Testing Checklist

Before we start, verify you have:

- ✅ Python 3.12+ installed: `python --version`
- ✅ Node.js 16+ installed: `node --version`
- ✅ npm 8+ installed: `npm --version`
- ✅ Gemini API key ready (in `.env`)
- ✅ All dependencies installed

If anything is missing, install it now.

---

## 🚀 STEP 1: Start Backend (Terminal 1)

### Navigate to Project Root

```bash
cd g:\Techinal Assesment
```

### Verify Environment

```bash
# Check .env file exists and has API key
cat .env
```

You should see:
```
GEMINI_API_KEY=your-key-here
DATABASE_URL=sqlite:///./hotel_receptionist.db
...
```

### Start Backend Server

```bash
python backend/main.py
```

### Expected Output

```
======================================================================
AI HOTEL RECEPTIONIST - Backend Server
======================================================================

======================================================================
🚀 Starting Development Server
======================================================================
Environment: development
Server: 0.0.0.0:8000
Debug: True
Docs: http://localhost:8000/docs
======================================================================

INFO:     Application startup complete [PID 12345]
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### ✅ Success Indicators

- No errors in console
- "Application startup complete" message
- Server running on port 8000
- Ready to accept requests

### Test Backend is Running

Open **NEW TERMINAL** and run:

```bash
# Test health check
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "hotel": "NexCell Premium Hotel",
  "environment": "development",
  "version": "1.0.0"
}
```

✅ **Backend is working!**

---

## 🎨 STEP 2: Start Frontend (Terminal 2)

### Navigate to Frontend

```bash
cd frontend
```

### Install Dependencies (First Time Only)

```bash
npm install
```

Expected:
```
added 150+ packages in 30s
```

### Start Frontend Development Server

```bash
npm run dev
```

### Expected Output

```
  VITE v5.0.7  ready in 250 ms

  ➜  Local:   http://localhost:3000/
  ➜  press h to show help
```

### ✅ Success Indicators

- "ready in X ms" message
- Local URL shown: `http://localhost:3000`
- No errors in console
- Server is hot-reload ready

---

## 🌐 STEP 3: Open Browser (Terminal 3 - Browser)

### Navigate to Frontend

```
http://localhost:3000
```

### Expected Screen

```
┌─────────────────────────────────────────────────┐
│  🏨 NexCell Premium Hotel                       │
│  AI-Powered Concierge Service         ✓ Live  │
└─────────────────────────────────────────────────┘

[Loading spinner appears briefly]

┌──────────────────────────────┬──────────────────┐
│                              │                  │
│  🤖: Welcome to NexCell...   │  ✨ Tips         │
│                              │                  │
│  [Type message...]  [Send ➜] │  Session info    │
│                              │                  │
└──────────────────────────────┴──────────────────┘
```

### ✅ Success Indicators

- Page loads without errors
- Hotel name displayed with emoji
- Chat interface visible
- Welcome message from AI
- Send button is active
- Live status indicator shows green

---

## 💬 STEP 4: Test Basic Chat

### Test 1: Simple Greeting

**Send:** `Hello`

**Expected Response:**
```
🤖: Hello! Welcome to NexCell Premium Hotel. How can I help you today?
```

**What's happening:**
- Frontend sends message to backend
- Backend processes with LangGraph agent
- Agent generates response with Gemini
- Response returned and displayed

✅ **Basic chat works!**

---

### Test 2: FAQ Question

**Send:** `What time is check-in?`

**Expected Response:**
```
🤖: Check-in is at 3:00 PM. Early check-in is available upon request 
subject to availability...
```

**What's happening:**
- Agent recognizes FAQ question
- Calls `search_faq` tool
- Semantic search finds matching FAQ
- Response includes FAQ answer

**Look for:** Tool indicator below message showing "🔧 search_faq"

✅ **FAQ search works!**

---

### Test 3: Availability Check

**Send:** `Do you have rooms available for July 15-20?`

**Expected Response:**
```
🤖: Let me check our availability for you...

I found 12 available rooms for July 15-20 (5 nights):

1. Standard Room - $120/night
2. Deluxe Room - $200/night  
3. Suite - $350/night

Would you like me to help you book one?
```

**What's happening:**
- Agent parses dates from message
- Calls `check_availability` tool
- Queries database for available rooms
- Returns formatted list

**Look for:** Tool indicator showing "🔧 check_availability"

✅ **Availability checking works!**

---

## 📅 STEP 5: Test Booking (The Big One!)

### Send Booking Request

**Send:**
```
I'd like to book a room for July 15-20. 
Budget is $200/night, 2 guests, ocean view preferred.
```

### Expected Response

```
🤖: Based on your preferences, I have the perfect room for you!

🏆 RECOMMENDED: Room 304 (Deluxe Suite)
- Ocean view
- $200/night (exactly your budget!)
- Perfect for 2 guests
- Floor 3 (quiet location)

Shall I proceed with the booking?
```

**What's happening:**
- Agent parses budget, date, party size, preference
- Calls `recommend_room` tool
- Algorithm scores rooms
- Returns top recommendation with explanation

**Look for:** 
- ✅ Tool indicator: "🔧 recommend_room"
- ✅ Clear explanation of WHY room was chosen

✅ **Room recommendations work!**

---

### Complete the Booking

**Send:** `Yes, book it!`

### Expected Response

```
🤖: Perfect! Let me complete your booking...

✅ BOOKING CONFIRMED!

Your confirmation code is: HVT7K2

📋 BOOKING DETAILS:
- Room: 304 (Deluxe Suite)
- Check-in: Jul 15, 2026 (3:00 PM)
- Check-out: Jul 20, 2026 (11:00 AM)
- Duration: 5 nights
- Total: $1,000.00

A confirmation email has been sent to your email address.

Is there anything else I can help with?
```

**Right Sidebar Should Now Show:**

```
┌──────────────────────┐
│ 📋 Your Booking      │
├──────────────────────┤
│ ✓ Confirmed          │
│                      │
│ Code: HVT7K2         │
│ 📋 Copy              │
│                      │
│ Check-in:   Jul 15   │
│ Check-out:  Jul 20   │
│ Duration:   5 nights │
│                      │
│ Total: $1,000.00     │
└──────────────────────┘
```

**What's happening:**
- Agent calls `manage_booking` tool
- Creates booking in database
- Generates confirmation code
- Calls `send_email` tool
- Updates memory with booking info
- Frontend displays in booking summary

**Look for:**
- ✅ Tool indicators: "manage_booking", "send_email"
- ✅ Confirmation code in response
- ✅ Booking summary appears on right
- ✅ Copy button works

✅ **Booking creation works!**

---

## 🧪 STEP 6: Verify Database

Open **NEW TERMINAL** and check database:

```bash
# Enter Python interactive mode
python

# Import database tools
from backend.database import get_session
from backend.models import Booking, Guest, Room

# Get session
db = get_session()

# Count bookings
bookings = db.query(Booking).all()
print(f"Total bookings: {len(bookings)}")

# Show latest booking
if bookings:
    latest = bookings[-1]
    print(f"Latest booking: {latest.confirmation_code}")
    print(f"Status: {latest.status}")

# Check room availability
rooms = db.query(Room).filter(Room.id == 3).first()
print(f"Room 3: {rooms.room_number}")

db.close()
exit()
```

### Expected Output

```
Total bookings: 6
Latest booking: HVT7K2
Status: confirmed
Room 3: 304
```

✅ **Database has the booking!**

---

## 🔧 STEP 7: Test Tools Directly

### Backend Logs Should Show Tool Execution

Check the backend terminal (where you started `python backend/main.py`):

```
🔧 Executing tool: check_availability with input: {...}
✅ Tool check_availability executed successfully
🔧 Executing tool: recommend_room with input: {...}
✅ Tool recommend_room executed successfully
🔧 Executing tool: manage_booking with input: {...}
✅ Tool manage_booking executed successfully
```

You should see logs for each tool called!

✅ **Tools are executing correctly!**

---

## 📊 STEP 8: Check Conversation History

### In Frontend

Click the conversation and scroll up. You should see:

```
👤 You: Hello
🤖 AI Receptionist: Hello! Welcome...
👤 You: What time is check-in?
🤖 AI Receptionist: Check-in is at 3:00 PM...
   🔧 Tools used: search_faq
...
```

### Via API

In new terminal:

```bash
# Replace SESSION_ID with actual session from frontend
curl http://localhost:8000/api/chat/history/YOUR_SESSION_ID
```

Expected response:
```json
{
  "session_id": "...",
  "messages": [...],
  "message_count": 8,
  "current_state": "booking_complete"
}
```

✅ **Conversation history preserved!**

---

## 🎨 STEP 9: Test Responsive Design

### On Desktop (1920px)
- ✅ Full chat on left
- ✅ Booking summary on right
- ✅ All text readable
- ✅ Smooth animations

### On Tablet (768px)
```bash
# Resize browser to 768px width
F12 → Toggle device toolbar → iPad
```

- ✅ Chat takes full width
- ✅ Sidebar below (scrollable)
- ✅ Touch-friendly buttons
- ✅ Text still readable

### On Mobile (480px)
```bash
# Resize browser to 480px width
F12 → Toggle device toolbar → iPhone SE
```

- ✅ Compact layout
- ✅ Stacked components
- ✅ Full functionality
- ✅ No overflow

✅ **Responsive design works!**

---

## 🔍 STEP 10: API Documentation

### View Interactive Docs

Open browser:
```
http://localhost:8000/docs
```

You should see:
- ✅ Swagger UI with all endpoints
- ✅ Try it out buttons
- ✅ Request/response examples
- ✅ Schema definitions

### Try an Endpoint

1. Click **POST /api/session**
2. Click **Try it out**
3. Click **Execute**
4. See response with session_id

✅ **API docs are working!**

---

## 📈 STEP 11: Performance Test

### Check Backend Response Time

In browser console:

```javascript
// Measure response time
const start = performance.now();

fetch('http://localhost:8000/api/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    session_id: 'test',
    message: 'Hello'
  })
})
.then(r => r.json())
.then(d => {
  const end = performance.now();
  console.log(`Response time: ${(end - start).toFixed(0)}ms`);
})
```

**Expected:** 500-2000ms (first call slower due to model loading)

### Check Frontend Load Time

```
F12 → Performance tab → Reload → Check load time
```

**Expected:** < 2 seconds

✅ **Performance is good!**

---

## ✅ STEP 12: Final Verification Checklist

### Backend ✅
- [ ] Server running without errors
- [ ] Health check responds
- [ ] Database initialized
- [ ] Logs show tool execution
- [ ] No crash errors

### Frontend ✅
- [ ] Loads at http://localhost:3000
- [ ] Professional design visible
- [ ] Send button works
- [ ] No console errors
- [ ] Loading states show

### Chat ✅
- [ ] Messages appear instantly
- [ ] User messages on right (blue)
- [ ] Agent messages on left (white)
- [ ] Timestamps visible
- [ ] Tool indicators show

### Tools ✅
- [ ] FAQ search works
- [ ] Availability check works
- [ ] Room recommendations work
- [ ] Booking creation works
- [ ] Email sent (mocked in console logs)

### Booking ✅
- [ ] Confirmation code generated
- [ ] Booking saved in database
- [ ] Summary displays on right
- [ ] Copy button works
- [ ] Price calculated correctly

### Database ✅
- [ ] Tables created
- [ ] Data persisted
- [ ] Queries work
- [ ] No integrity errors

### Responsive ✅
- [ ] Desktop view perfect
- [ ] Tablet view good
- [ ] Mobile view functional
- [ ] No horizontal scroll
- [ ] Touch-friendly

---

## 🐛 Troubleshooting

### Backend Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Fix:**
```bash
pip install -r requirements.txt
```

---

### Frontend Won't Connect

**Error:** `Failed to fetch from http://localhost:8000`

**Fix:**
1. Verify backend is running
2. Check `CORS` is enabled in backend
3. Check frontend `.env` has correct URL
4. Hard refresh: `Ctrl+Shift+R`

---

### Chat Messages Not Appearing

**Error:** Messages sent but no response

**Fix:**
1. Check browser console: `F12`
2. Check backend logs for errors
3. Verify Gemini API key is set
4. Restart both servers

---

### Database Locked

**Error:** `Database is locked`

**Fix:**
```bash
# Kill any running Python processes
taskkill /F /IM python.exe

# Restart backend
python backend/main.py
```

---

### Port Already In Use

**Error:** `Address already in use`

**Fix:**
```bash
# Backend on different port
python backend/main.py --port 8001

# Frontend on different port
VITE_PORT=3001 npm run dev
```

---

## 🎬 Recording Test

Want to record your successful test? Try these:

### Windows
- Use built-in Xbox Game Bar: `Win + G`
- Or use OBS (open source)

### Mac
- Use QuickTime Player: `Cmd + Space` → QuickTime
- Or use OBS

### Any OS
- Open browser DevTools: `F12`
- Network tab shows all requests/responses
- Take screenshots of each step

---

## 📋 Test Report Template

```
═══════════════════════════════════════════════════════════
AI HOTEL RECEPTIONIST - SYSTEM TEST REPORT
═══════════════════════════════════════════════════════════

Test Date: [Date]
Tester: [Your Name]
Environment: Development

═══════════════════════════════════════════════════════════
BACKEND TESTS
═══════════════════════════════════════════════════════════
✅ Server startup
✅ Health check endpoint
✅ Database initialization
✅ Seed data loaded
✅ API documentation

═══════════════════════════════════════════════════════════
MCP TOOLS TESTS
═══════════════════════════════════════════════════════════
✅ check_availability
✅ manage_booking
✅ search_faq
✅ recommend_room
✅ send_email
✅ get_weather

═══════════════════════════════════════════════════════════
FRONTEND TESTS
═══════════════════════════════════════════════════════════
✅ Page loads
✅ Professional design
✅ Responsive (desktop/tablet/mobile)
✅ Send messages
✅ Receive responses

═══════════════════════════════════════════════════════════
INTEGRATION TESTS
═══════════════════════════════════════════════════════════
✅ Chat works end-to-end
✅ FAQ search works
✅ Availability check works
✅ Room recommendations work
✅ Booking creation works
✅ Booking summary displays
✅ Database persists data

═══════════════════════════════════════════════════════════
OVERALL RESULT: ✅ ALL TESTS PASSED
═══════════════════════════════════════════════════════════

Notes:
- System is stable and production-ready
- No errors encountered
- All features working as designed
- Performance is excellent

Recommendations:
- Ready for deployment (Phase 7)
- Consider monitoring in production
- Document any custom configuration
```

---

## 🎉 Success!

If you've completed all steps and everything passed, you have:

✅ **Production-grade backend**
✅ **Professional frontend**
✅ **Full integration working**
✅ **Database with real data**
✅ **AI agent making decisions**
✅ **MCP tools executing**
✅ **Real bookings being created**

---

## 📸 Next Steps

After testing succeeds:

1. **Take Screenshots**
   - Welcome screen
   - Chat in progress
   - Booking confirmation
   - Booking summary

2. **Document Results**
   - Fill out test report
   - Note any customizations
   - List any improvements

3. **Proceed to Phase 7**
   - Create Dockerfile
   - Deploy to Railway
   - Final documentation

---

## 🤝 Support

**Something not working?**

1. Check backend logs: `tail -f logs/hotel_receptionist_*.log`
2. Check browser console: `F12 → Console`
3. Verify environment variables: `cat .env`
4. Restart both servers
5. Check internet connection (for Gemini API)

**All tests passed? 🎉**

Let me know and we'll move to **Phase 7: Docker & Deployment**!

---

**Happy Testing! 🚀**
