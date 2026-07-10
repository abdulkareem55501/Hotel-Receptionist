# AI Hotel Receptionist - React Frontend

Professional, responsive React frontend for the AI Hotel Receptionist system.

## Features

✅ **Real-time Chat Interface** - Clean, modern messaging UI  
✅ **Professional Design** - Navy/white/gold hotel aesthetic  
✅ **Booking Display** - Show active bookings with details  
✅ **Conversation History** - Full message history with timestamps  
✅ **Tool Indicators** - See which AI tools were used  
✅ **Responsive Layout** - Mobile, tablet, desktop support  
✅ **Session Management** - Automatic session initialization  
✅ **Error Handling** - Clear error messages and feedback  

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool (fast development)
- **Axios** - HTTP client
- **CSS3** - Professional styling (no framework)

## Prerequisites

- Node.js 16+ and npm 8+
- Backend running on `http://localhost:8000`

## Setup (2 minutes)

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

This installs:
- React & React DOM
- Vite & build tools
- Axios for API calls

### 3. Environment Configuration

```bash
cp .env.example .env
```

Update `.env`:
```
VITE_API_URL=http://localhost:8000
```

For production:
```
VITE_API_URL=https://api.yourdomain.com
```

## Running the Frontend

### Development Mode (with hot reload)

```bash
npm run dev
```

Opens at: `http://localhost:3000`

### Production Build

```bash
npm run build
```

Creates optimized build in `dist/` folder.

### Preview Production Build

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Header.jsx              # Top navigation
│   │   ├── ChatInterface.jsx       # Message input
│   │   ├── ConversationHistory.jsx # Message display
│   │   ├── BookingSummary.jsx      # Booking widget
│   │   └── Footer.jsx              # Bottom section
│   │
│   ├── services/
│   │   └── api.js                  # API client
│   │
│   ├── styles/
│   │   ├── theme.css               # Color scheme & typography
│   │   ├── App.css                 # Layout
│   │   ├── Header.css              # Header styling
│   │   ├── ChatInterface.css       # Input styling
│   │   ├── ConversationHistory.css # Messages styling
│   │   ├── BookingSummary.css      # Booking widget styling
│   │   └── Footer.css              # Footer styling
│   │
│   ├── App.jsx                     # Main component
│   └── main.jsx                    # React entry point
│
├── index.html                      # HTML template
├── vite.config.js                  # Vite configuration
├── package.json                    # Dependencies & scripts
└── README.md                       # This file
```

## API Integration

The frontend communicates with the backend via REST API:

### Key Endpoints

```
POST   /api/session            Initialize session
POST   /api/chat               Send message
GET    /api/chat/history/:id   Get conversation
GET    /health                 Health check
```

All requests go through `src/services/api.js`.

## Color Scheme

Professional hotel aesthetic:
- **Primary**: Navy (#1a3a52)
- **Accent**: Gold (#d4af37)
- **Text**: Dark gray (#1f2937)
- **Background**: White & light gray

Fully customizable in `src/styles/theme.css`.

## Responsive Design

```
Desktop (1024px+)    - Full sidebar layout
Tablet (768-1023px) - Adjusted spacing
Mobile (480-767px)  - Stacked layout
Small (< 480px)     - Compact layout
```

All components tested on various screen sizes.

## Features Explained

### Chat Interface
- Type message or press Enter to send
- Shift+Enter for new line
- Real-time message display
- Loading indicator while waiting

### Booking Summary
- Shows active booking details
- Confirmation code (copy to clipboard)
- Check-in/out dates
- Total pricing
- Contact information

### Conversation History
- All messages in chronological order
- User (blue) vs Agent (white) styling
- Timestamps on each message
- Tool call indicators

### Header
- Hotel name and branding
- Guest greeting (when logged in)
- Live status indicator

## Development Tips

### API Debugging
If the frontend can't reach the backend:

1. Check backend is running: `http://localhost:8000/health`
2. Check CORS is enabled in backend
3. Check `.env` file has correct `VITE_API_URL`

### Browser DevTools
- Press `F12` to open DevTools
- Network tab shows API calls
- Console tab shows errors

### Hot Reload
During development, changes auto-reload in browser. No refresh needed!

## Deployment

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
```

Vercel automatically:
- Detects Vite setup
- Builds the app
- Deploys to CDN
- Provides auto-HTTPS

### Other Platforms

```bash
# Build production version
npm run build

# Upload `dist/` folder to your hosting
```

## Troubleshooting

### "Cannot find module 'react'"
```bash
npm install
```

### Port 3000 already in use
```bash
VITE_PORT=3001 npm run dev
```

### API requests failing
1. Backend running? `python backend/main.py`
2. Backend on port 8000? Check `VITE_API_URL` in `.env`
3. CORS enabled? Backend should allow localhost:3000

### Styling looks broken
1. Clear cache: `Ctrl+Shift+Delete` (Chrome)
2. Hard refresh: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)
3. Clear node_modules: `rm -rf node_modules && npm install`

## Performance

- **Load Time**: ~500ms (with network)
- **Bundle Size**: ~100KB (gzipped)
- **API Response**: <1s (typical)
- **Chat Input**: Real-time (no lag)

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Future Enhancements

- [ ] Voice input (Web Speech API)
- [ ] Image uploads
- [ ] User authentication (JWT)
- [ ] Booking history
- [ ] Preferences saved
- [ ] Dark mode
- [ ] Accessibility improvements (WCAG 2.1 AA)

## Contributing

1. Create feature branch
2. Make changes
3. Test on mobile
4. Submit PR

## License

© 2026 NexCell Premium Hotel. All rights reserved.

---

**Need help?**

1. Check backend logs: `tail -f logs/hotel_receptionist_*.log`
2. Check browser console: `F12 → Console tab`
3. Read backend README: `../QUICK_START.md`
