# Voice Feature Setup Guide

Complete guide to enabling and using full voice I/O (speech-to-text and text-to-speech) features.

---

## Overview

The AI Hotel Receptionist now includes **full voice capabilities**:

✅ **Speech-to-Text** (Whisper API)
- User speaks into microphone
- Audio converted to text using OpenAI Whisper
- Transcribed text sent to chat agent

✅ **Text-to-Speech** (Google Cloud TTS)
- Agent response converted to speech
- Audio played back to user
- Professional voice quality

✅ **End-to-End Voice Chat**
- Single button: "Voice" to speak
- System processes: transcribe → chat → synthesize
- Audio response plays automatically

---

## Prerequisites

1. **OpenAI API Key** (for Whisper speech-to-text)
   - Get it at: https://platform.openai.com/api-keys

2. **Google Cloud Project** (for text-to-speech)
   - Create at: https://console.cloud.google.com
   - Enable Text-to-Speech API
   - Create service account and download JSON credentials

3. **Modern Web Browser**
   - Chrome, Firefox, Safari, Edge (latest versions)
   - Microphone permission required

---

## Backend Setup

### 1. Install Dependencies

```bash
cd backend
pip install openai google-cloud-texttospeech
```

Or update requirements.txt:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Edit `.env`:

```env
# OpenAI API Key (for Whisper)
OPENAI_API_KEY=sk-your-openai-api-key-here

# Google Cloud (for Text-to-Speech)
GOOGLE_APPLICATION_CREDENTIALS=/path/to/google-credentials.json

# Enable voice features
ENABLE_VOICE=true
```

### 3. Set Up Google Cloud Credentials

**Option A: Local File**
```bash
# Set path to JSON credentials file
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

**Option B: Environment Variable**
```bash
# Or in .env file
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

**Option C: Docker**
```yaml
# docker-compose.yml
services:
  backend:
    environment:
      GOOGLE_APPLICATION_CREDENTIALS: /app/google-credentials.json
    volumes:
      - ./google-credentials.json:/app/google-credentials.json
```

### 4. Verify Voice Status

```bash
# Check if voice features are ready
curl http://localhost:8000/api/voice/status
```

Expected response:
```json
{
  "speech_to_text": true,
  "text_to_speech": true,
  "voice_chat_available": true,
  "status": "ready"
}
```

---

## Frontend Setup

Voice features are **built into the React frontend**. No additional setup required!

The VoiceButton component:
- ✅ Automatically detects browser support
- ✅ Handles microphone permissions
- ✅ Records, encodes, and sends audio
- ✅ Plays response audio automatically

**Microphone Permission**: Browser will request permission on first use.

---

## API Endpoints for Voice

### 1. Voice Chat (Full End-to-End)

```bash
curl -X POST http://localhost:8000/api/voice/chat \
  -F "file=@audio.wav" \
  -F "session_id=your-session-id"
```

**Request**: WAV, MP3, or WebM audio file  
**Response**:
```json
{
  "session_id": "uuid",
  "transcribed_text": "I'd like to book a room",
  "response_text": "Great! What dates...",
  "response_audio": "base64-encoded-mp3",
  "audio_type": "mp3",
  "has_audio": true,
  "tool_calls": [...],
  "timestamp": "2026-07-09T15:00:00"
}
```

### 2. Transcribe Only

```bash
curl -X POST http://localhost:8000/api/voice/transcribe \
  -F "file=@audio.wav"
```

Returns just the transcribed text.

### 3. Synthesize Only

```bash
curl -X POST http://localhost:8000/api/voice/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Welcome to our hotel!"}'
```

Returns audio in base64 format.

### 4. Voice Status

```bash
curl http://localhost:8000/api/voice/status
```

Check if voice features are enabled.

---

## Using Voice in the Frontend

### Basic Flow

1. **Open chat interface**
   - Visit http://localhost:3000
   - See "Voice" button next to Send button

2. **Click "Voice" button**
   - Browser requests microphone permission
   - Button shows "🎤 Voice" when ready

3. **Speak your message**
   - Button shows "🔴 Stop" while recording
   - Visual indicator shows "Listening..."

4. **Stop recording**
   - Button reverts to "🎤 Voice"
   - Button shows "Processing..." indicator
   - Audio being sent to server

5. **Get response**
   - Transcribed text appears in chat
   - Agent response displayed
   - Response audio plays automatically
   - Can listen again by clicking speaker icon

### Keyboard Shortcut (Optional)

Add to VoiceButton:
```javascript
// Press 'V' to toggle voice recording
document.addEventListener('keydown', (e) => {
  if (e.key === 'v' || e.key === 'V') {
    // Toggle voice recording
  }
});
```

---

## Troubleshooting

### Voice Button Shows "Not Supported"

**Cause**: Browser doesn't support Web Audio API  
**Solution**: Use modern browser (Chrome, Firefox, Safari, Edge latest versions)

### "Microphone permission denied"

**Cause**: Browser permission blocked  
**Solution**: 
1. Check browser permissions (usually top-right corner)
2. Allow microphone access for localhost:3000
3. Refresh page and try again

### "Speech-to-Text disabled" error

**Cause**: OPENAI_API_KEY not set  
**Solution**:
```bash
# Check if key is set
echo $OPENAI_API_KEY

# Add to .env file
OPENAI_API_KEY=sk-your-key-here

# Restart backend
```

### "Text-to-Speech disabled" error

**Cause**: Google credentials not configured  
**Solution**:
```bash
# Check if credentials file exists
ls -la /path/to/google-credentials.json

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/google-credentials.json"

# Or add to .env
GOOGLE_APPLICATION_CREDENTIALS=/path/to/google-credentials.json

# Restart backend
```

### Audio playback not working

**Cause**: Browser autoplay policy  
**Solution**:
- Click to unmute audio in browser
- Some browsers require user interaction before playing

### Poor audio quality

**Cause**: Low sampling rate or compression  
**Solution**:
- Check microphone quality
- Try different audio format
- Speak clearly and at normal volume

### API rate limiting

**Cause**: Too many requests to OpenAI or Google APIs  
**Solution**:
- Wait a few minutes before retry
- Upgrade API plan for higher limits
- Use caching for common responses

---

## Cost Considerations

### OpenAI Whisper API

- Pricing: $0.02 per minute of audio
- Example: 100 voice messages of 30 seconds = ~$1 cost

### Google Cloud Text-to-Speech

- Pricing: $16 per 1M characters
- Example: 100 responses of 200 characters = ~$0.0003 cost

### Cost Optimization Tips

1. **Cache responses**: Store common Q&A responses
2. **Batch processing**: Process multiple requests together
3. **Use shorter responses**: Reduce TTS cost
4. **Monitor usage**: Set up billing alerts

---

## Advanced Configuration

### Custom Voice Settings

```python
# backend/voice.py

# Customize Whisper model
model="whisper-1"  # or "whisper-small", "whisper-base"

# Customize voice characteristics
voice_name="en-US-Neural2-C"  # Different voice options available
speaking_rate=1.0  # 0.25-4.0 (1.0 = normal)
pitch=0.0  # -20.0 to 20.0 (0 = normal)
```

### Fallback to Text-Only Mode

If voice APIs fail, system falls back to text:

```python
# Graceful degradation
if not processor.whisper_enabled:
    return {"error": "Voice not available, use text chat"}
```

---

## Deployment Considerations

### Railway Deployment

1. **Set environment variables**:
   - OPENAI_API_KEY
   - GOOGLE_APPLICATION_CREDENTIALS (base64 encoded)

2. **Upload Google credentials**:
   ```bash
   # Encode credentials to base64
   cat google-credentials.json | base64
   # Add as GOOGLE_CREDENTIALS_JSON variable
   ```

3. **Decode in Docker**:
   ```dockerfile
   RUN echo $GOOGLE_CREDENTIALS_JSON | base64 -d > /app/google-credentials.json
   ENV GOOGLE_APPLICATION_CREDENTIALS=/app/google-credentials.json
   ```

### Self-Hosted Deployment

1. Mount credentials file as volume
2. Set GOOGLE_APPLICATION_CREDENTIALS path
3. Ensure Python packages installed
4. Test endpoints before going live

---

## Testing Voice Features

### Test Script

```bash
#!/bin/bash

# 1. Check voice status
echo "Checking voice status..."
curl http://localhost:8000/api/voice/status

# 2. Test transcription (requires audio.wav file)
echo "Testing transcription..."
curl -X POST http://localhost:8000/api/voice/transcribe \
  -F "file=@audio.wav"

# 3. Test synthesis
echo "Testing synthesis..."
curl -X POST http://localhost:8000/api/voice/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, this is a test."}'
```

### Manual Testing

1. Open browser DevTools (F12)
2. Go to Console
3. Run tests:
   ```javascript
   // Check browser support
   navigator.mediaDevices.getUserMedia({audio: true})
     .then(stream => console.log("Microphone OK"))
     .catch(err => console.error("Microphone error:", err))

   // Test audio playback
   const audio = new Audio("data:audio/mp3;base64,...")
   audio.play()
   ```

---

## Disabling Voice Features

If you want to disable voice features:

```env
# .env
ENABLE_VOICE=false
```

Or remove API keys:
```bash
# Unset environment variables
unset OPENAI_API_KEY
unset GOOGLE_APPLICATION_CREDENTIALS
```

The system will gracefully fall back to text-only chat.

---

## API Key Best Practices

✅ **Do**:
- Store keys in environment variables
- Use different keys per environment (dev, staging, prod)
- Rotate keys regularly
- Monitor API usage

❌ **Don't**:
- Commit keys to version control
- Share keys via email/chat
- Use same key across environments
- Leave unlimited API quota

---

## Support & Resources

- **OpenAI Whisper**: https://platform.openai.com/docs/guides/speech-to-text
- **Google Cloud TTS**: https://cloud.google.com/text-to-speech/docs
- **Web Audio API**: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API
- **MediaRecorder API**: https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder

---

## Summary

Voice I/O adds a natural, conversational dimension to the AI Hotel Receptionist. With proper setup of API keys and browser permissions, users can:

- Speak naturally to book rooms
- Get voice responses read aloud
- Experience hands-free interaction
- Receive confirmation messages via audio

**Status**: ✅ Production Ready  
**Fallback**: ✅ Text-only mode if APIs unavailable  
**Browser Support**: ✅ All modern browsers

Enjoy your voice-enabled AI receptionist! 🎤🔊
