# Frontend Setup & Run Guide

## Quick Start (3 minutes)

### Prerequisites

✅ Backend running on `http://localhost:8000`  
✅ Node.js 16+ installed  
✅ npm 8+ installed  

### Step 1: Navigate to Frontend

```bash
cd frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

**First time only.** Downloads ~200MB of dependencies.

### Step 3: Start Development Server

```bash
npm run dev
```

**Output:**
```
  VITE v5.0.7  ready in 250 ms

  ➜  Local:   http://localhost:3000/
  ➜  press h to show help
```

### Step 4: Open in Browser

Click or navigate to: **`http://localhost:3000`**

---

## What You Should See

```
┌─────────────────────────────────────────────────┐
│  🏨 NexCell Premium Hotel                       │
│  AI-Powered Concierge Service         ✓ Live  │
└─────────────────────────────────────────────────┘

┌──────────────────────────────┬──────────────────┐
│                              │                  │
│  💬 Welcome to NexCell...    │  📋 Your Booking │
│                              │                  │
│  [Chat messages here]        │  [Details if    │
│  [...]                       │   booking made] │
│                              │                  │
│  [Type message...]  [Send ➜] │  ✨ Tips         │
│                              │                  │
└──────────────────────────────┴──────────────────┘

┌─────────────────────────────────────────────────┐
│ © 2026 NexCell. Powered by Claude. ✓ Operational
└─────────────────────────────────────────────────┘
```

---

## Architecture

### Frontend Stack
```
React 18
  ├─ components/ (5 components)
  ├─ services/ (API client)
  └─ styles/ (CSS theming)

Vite (Build Tool)
  └─ Fast dev server, HMR

Axios (HTTP Client)
  └─ Communicates with backend
```

### Components

| Component | Purpose |
|-----------|---------|
| `Header` | Hotel name, guest greeting, status |
| `ChatInterface` | Message input, send button, voice placeholder |
| `ConversationHistory` | Display messages, timestamps, tools used |
| `BookingSummary` | Show booking details, confirmation code |
| `Footer` | Footer info, system status |

### How It Works

```
User types message
    ↓
ChatInterface captures input
    ↓
App.jsx sends to backend
    ↓
Backend processes, returns response
    ↓
ConversationHistory displays message
    ↓
If booking: BookingSummary updates
    ↓
User sees response + any booking info
```

---

## Available Scripts

### `npm run dev`
Starts development server with hot reload.
```bash
npm run dev
```
- Opens on `http://localhost:3000`
- Auto-refreshes when you save files
- Fast incremental builds

### `npm run build`
Create optimized production build.
```bash
npm run build
```
- Creates `dist/` folder with minified files
- Ready to deploy
- ~100KB gzipped bundle

### `npm run preview`
Preview production build locally.
```bash
npm run preview
```
- Starts local server with built version
- Good for testing before deployment

### `npm run lint`
Check code quality (if configured).
```bash
npm run lint
```

---

## Directory Structure

```
frontend/
├── src/
│   ├── components/              ← React components
│   │   ├── Header.jsx
│   │   ├── ChatInterface.jsx
│   │   ├── ConversationHistory.jsx
│   │   ├── BookingSummary.jsx
│   │   └── Footer.jsx
│   │
│   ├── services/                ← API calls
│   │   └── api.js
│   │
│   ├── styles/                  ← CSS styling
│   │   ├── theme.css            (colors, typography)
│   │   ├── App.css              (layout)
│   │   ├── Header.css
│   │   ├── ChatInterface.css
│   │   ├── ConversationHistory.css
│   │   ├── BookingSummary.css
│   │   └── Footer.css
│   │
│   ├── App.jsx                  ← Main component
│   └── main.jsx                 ← Entry point
│
├── index.html                   ← HTML template
├── vite.config.js               ← Vite configuration
├── package.json                 ← Dependencies
├── .env.example                 ← Environment template
├── .gitignore                   ← Git ignore
└── README.md                    ← Component docs
```

---

## Environment Setup

### Create .env File

```bash
cp .env.example .env
```

### Contents

**Development:**
```
VITE_API_URL=http://localhost:8000
```

**Production:**
```
VITE_API_URL=https://your-api.com
```

### Why?
- `VITE_` prefix makes variables available in code
- Can switch between environments without code changes
- Never commit `.env` (only `.env.example`)

---

## Testing the Chat

### Try These Messages

1. **"Hello"**
   - Expected: Warm greeting

2. **"What time is check-in?"**
   - Expected: FAQ answer about check-in time

3. **"I want to book a room for July 15-20, budget is $200/night, 2 people"**
   - Expected: Shows available rooms, asks for confirmation

4. **"What's the weather?"**
   - Expected: Weather for San Francisco

5. **"Do you have rooms with ocean view?"**
   - Expected: Room recommendations with explanations

---

## Troubleshooting

### Issue: "Cannot find backend"

**Error:**
```
Failed to fetch from http://localhost:8000
```

**Fix:**
1. Start backend: `python backend/main.py`
2. Check it's running: `curl http://localhost:8000/health`
3. Verify `.env` has correct API URL

### Issue: Port 3000 already in use

**Error:**
```
Port 3000 is already in use
```

**Fix:**
```bash
# Use different port
VITE_PORT=3001 npm run dev
```

Or kill existing process:
```bash
# On Windows
netstat -ano | findstr :3000
taskkill /PID [PID] /F

# On Mac/Linux
lsof -i :3000
kill -9 [PID]
```

### Issue: Changes not showing

**Fix:**
1. Clear browser cache: `Ctrl+Shift+Delete`
2. Hard refresh: `Ctrl+Shift+R`
3. Check browser console: `F12 → Console`

### Issue: Styling looks broken

**Fix:**
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Issue: Blank page

**Fix:**
1. Open browser console: `F12`
2. Check for errors
3. Check network tab for failed requests
4. Restart dev server: `Ctrl+C` then `npm run dev`

---

## How to Customize

### Change Colors

Edit `src/styles/theme.css`:

```css
:root {
  --primary-navy: #1a3a52;      /* Change hotel color */
  --accent-gold: #d4af37;        /* Change accent */
  --white: #ffffff;
  /* ... */
}
```

### Change Hotel Name

Edit `src/components/Header.jsx`:

```jsx
<h1>🏨 Your Hotel Name</h1>
```

### Change API URL

Edit `.env`:

```
VITE_API_URL=http://your-api.com
```

### Add Components

1. Create file: `src/components/MyComponent.jsx`
2. Add to `App.jsx`:
```jsx
import MyComponent from './components/MyComponent'

// In JSX:
<MyComponent />
```

---

## Performance Tips

### Development
- Keep dev server running (don't restart)
- Use browser DevTools Network tab to debug API calls
- Use React DevTools extension (browser extension)

### Production
- Run `npm run build` to optimize
- Use CDN for assets (future enhancement)
- Enable compression on server
- Cache-bust on updates

---

## Deployment

### Option 1: Vercel (Recommended)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
```

Vercel auto-detects Vite and deploys automatically.

### Option 2: GitHub Pages

```bash
# Install gh-pages
npm install --save-dev gh-pages

# Add to package.json:
"deploy": "npm run build && gh-pages -d dist"

# Deploy
npm run deploy
```

### Option 3: Manual

```bash
# Build
npm run build

# Upload `dist/` folder to any web host
```

---

## Next Steps

1. ✅ Frontend running? Continue below
2. ✅ Can send messages? Test with backend
3. ✅ Booking working? Try creating a booking
4. ✅ Ready to deploy? See Deployment section

---

## Features

✅ **Chat Interface** - Type and send messages  
✅ **Message Display** - See conversation history  
✅ **Booking Summary** - Show active bookings  
✅ **Tool Indicators** - See which tools were used  
✅ **Professional Design** - Hotel aesthetic  
✅ **Responsive** - Works on mobile/tablet/desktop  
✅ **Session Management** - Automatic session creation  
✅ **Error Handling** - Clear error messages  

---

## Future Enhancements

- [ ] Voice input (Web Speech API)
- [ ] Dark mode
- [ ] User authentication
- [ ] Booking history
- [ ] Image uploads
- [ ] Preferences persistence

---

## Files Created

```
frontend/
├── package.json              ← Dependencies
├── vite.config.js            ← Build config
├── index.html                ← HTML entry
├── .env.example              ← Environment template
├── .gitignore                ← Git ignore
├── README.md                 ← Docs
│
├── src/
│   ├── main.jsx              ← React entry
│   ├── App.jsx               ← Main component
│   │
│   ├── components/
│   │   ├── Header.jsx        ← Top nav (100 lines)
│   │   ├── ChatInterface.jsx ← Message input (80 lines)
│   │   ├── ConversationHistory.jsx ← Messages (80 lines)
│   │   ├── BookingSummary.jsx ← Booking widget (130 lines)
│   │   └── Footer.jsx        ← Footer (20 lines)
│   │
│   ├── services/
│   │   └── api.js            ← API client (150 lines)
│   │
│   └── styles/
│       ├── theme.css         ← Colors & typography (300 lines)
│       ├── App.css           ← Layout (150 lines)
│       ├── Header.css        ← Header styling (100 lines)
│       ├── ChatInterface.css ← Input styling (150 lines)
│       ├── ConversationHistory.css ← Messages (200 lines)
│       ├── BookingSummary.css    ← Booking widget (200 lines)
│       └── Footer.css        ← Footer (50 lines)
```

---

## Code Quality

- ✅ React best practices
- ✅ Component isolation
- ✅ Responsive CSS
- ✅ Accessibility ready
- ✅ Professional structure
- ✅ Clean, readable code
- ✅ Zero external UI frameworks

---

## Support

**Backend not responding?**
```bash
python backend/main.py
```

**Need to reset?**
```bash
npm install
npm run dev
```

**Check logs:**
```bash
# Backend logs
tail -f logs/hotel_receptionist_*.log

# Browser console
F12 → Console tab
```

---

**You're all set! 🚀**

Frontend running on `http://localhost:3000`
Backend running on `http://localhost:8000`

Try sending a message and see the magic happen!
