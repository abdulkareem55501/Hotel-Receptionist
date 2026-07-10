# AI Hotel Receptionist

A production-quality artificial intelligence system that serves as an intelligent hotel receptionist. This project was developed as a comprehensive technical assessment for NexCell Solutions, demonstrating full-stack development, AI integration, and professional software engineering practices.

## Overview

This application provides an AI receptionist capable of handling real hotel operations. The system understands natural guest requests, manages room availability, processes bookings, answers frequently asked questions, and makes personalized room recommendations based on guest preferences.

Key capabilities:
- Natural conversation understanding using Google Gemini 2.5 Flash
- Real-time room availability checking with advanced filtering
- Complete booking lifecycle management with confirmation codes
- Semantic FAQ search powered by embeddings
- Intelligent room matching based on guest preferences and budget
- Weather information and hotel detail provision
- Full-duplex voice support (speech-to-text and text-to-speech)

The architecture combines modern web frameworks with sophisticated AI patterns. A FastAPI backend orchestrates the system, LangGraph manages conversation state and decision flows, MCP tools handle external operations, and React provides an intuitive user interface.

## Technology Stack

**Backend Services:**
- Python 3.12 with FastAPI for the REST API
- Google Generative AI (Gemini 2.5 Flash) for language understanding
- LangGraph for multi-step agent orchestration
- SQLAlchemy ORM for database operations
- SQLite for development database

**AI and Search:**
- Sentence Transformers for semantic embeddings
- ChromaDB for vector storage and retrieval
- Model Context Protocol (MCP) for tool integration

**Frontend:**
- React 18 with Vite build tooling
- Axios for HTTP communication
- CSS with CSS variables for theming

**Voice Features (Optional):**
- OpenAI Whisper for speech-to-text transcription
- Google Cloud Text-to-Speech for audio synthesis

**Deployment:**
- Docker and Docker Compose for containerization
- Railway for cloud deployment

## Getting Started

### Prerequisites

Before starting, ensure you have installed:
- Python 3.12 or newer
- Node.js 18 or newer (required for the frontend)
- Docker and Docker Compose (for containerized deployment)
- A Google Gemini API key

### Quick Setup with Docker (Recommended)

1. Clone the repository and navigate to the project directory.

2. Copy the environment template and configure it:
   ```bash
   cp .env.example .env
   ```

3. Edit the `.env` file and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

4. Build and start the application:
   ```bash
   docker-compose up --build
   ```

5. Access the application:
   - Frontend: Open http://localhost:3000 in your browser
   - Backend API: Available at http://localhost:8000
   - API Documentation: View at http://localhost:8000/docs

The system will initialize the database, seed sample data, and be ready for use within a minute.

### Local Development Setup

If you prefer to run without Docker:

**Backend Setup:**
```bash
cd backend
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
cp ../.env.example ../.env

# Edit ../.env with your API key, then:
python main.py
```

The backend will be available at http://localhost:8000.

**Frontend Setup (in a separate terminal):**
```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at http://localhost:3000.

## Using the Application

### Text Chat

Type your request in the chat box and press Enter. The AI receptionist understands hotel-related inquiries such as:
- "Do you have any deluxe rooms available for July 15-20?"
- "What is your cancellation policy?"
- "I'd like to book a room for 2 guests with an ocean view"

### Voice Chat (Optional)

If you've configured the voice APIs, click the Voice button to speak your request. The system will transcribe your speech, process it through the chat logic, and read the response back to you.

### Common Tasks

**Check Availability:** Ask about room availability for specific dates, room types, or price ranges. The system filters available rooms based on your criteria.

**Make a Booking:** Request a room booking. The system will find matching rooms, confirm the booking, and provide a confirmation code.

**Ask Questions:** Inquire about hotel policies, amenities, or services. The system searches a database of frequently asked questions using semantic similarity.

**Get Recommendations:** Describe your preferences and budget. The AI matches you with suitable rooms using a scoring algorithm.

## Architecture

The application follows a layered architecture with clear separation of concerns.

**API Layer (app.py):** FastAPI handles HTTP requests, session management, and response formatting. All endpoints validate input through Pydantic models and return structured responses.

**Agent Layer (agent.py):** The HotelReceptionistAgent processes messages through the LangGraph workflow. It maintains conversation state, decides which tools to invoke, and generates contextual responses.

**Tool Layer (tools/):** Six specialized tools handle specific operations. Each tool includes validation, error handling, and database operations. Tools are coordinated through the MCP server.

**Data Layer (models.py, database.py):** SQLAlchemy provides type-safe database operations. The schema includes rooms, bookings, guests, FAQs, and preferences with proper relationships and constraints.

**Memory Layer (memory.py):** Conversation state is tracked across multiple turns. The system maintains guest information, booking context, and preferences for personalized service.

## MCP Tools

The system provides six tools through the Model Context Protocol, enabling the AI to perform concrete actions:

1. **check_availability:** Determines which rooms are available for requested dates, with filtering by type, price, and capacity.

2. **manage_booking:** Handles the complete booking lifecycle including creation, modification, and cancellation with confirmation codes.

3. **search_faq:** Uses semantic similarity to find relevant answers from the FAQ database, improving on simple keyword matching.

4. **match_preferences:** Scores rooms against guest preferences using budget, view, noise level, capacity, amenities, and accessibility requirements.

5. **send_email:** Sends professional email confirmations for bookings, modifications, and cancellations.

6. **get_weather:** Provides weather information for the hotel location and guest destinations.

All tools implement robust error handling and return structured results for the agent to process.

## Database

The system uses SQLite for development with SQLAlchemy ORM. The schema includes:

- Rooms (30 sample rooms with pricing, capacity, and amenities)
- Bookings (full lifecycle support with status tracking)
- Guests (profile information and preferences)
- FAQs (20 professional Q&A pairs with semantic embeddings)
- Room Preferences (guest preference history)

Database initialization is automatic on first run. Sample data provides a realistic environment for testing.

## Features

The system implements all core requirements and several enhancements:

**Core Features:**
- Natural language conversation with multi-turn context
- Room availability checking and filtering
- Booking creation, modification, and cancellation
- FAQ question answering
- Guest preference tracking
- Hotel information provision

**Advanced Features:**
- Semantic search using embeddings
- Conversation memory with state management
- Voice input and output (optional)
- Preference-based room matching
- Professional email notifications
- Weather integration

**Production Features:**
- Comprehensive error handling
- Structured logging with file rotation
- Database connection pooling
- Async request handling
- Docker containerization
- Health check endpoints
- CORS and security configuration

## Configuration

All configuration comes from environment variables defined in `.env`. The system never hardcodes sensitive values like API keys.

Key variables:
- `GEMINI_API_KEY`: Required for AI functionality
- `DATABASE_URL`: Connection string (defaults to SQLite)
- `HOST` and `PORT`: Server binding configuration
- `ENVIRONMENT`: Development or production mode
- `ALLOWED_ORIGINS`: CORS configuration

See `.env.example` for a complete list of configuration options.

## Testing

The system has been tested with multiple scenarios covering all core functionality.

**To test:**
1. Start the application using Docker Compose
2. Open the frontend at http://localhost:3000
3. Send messages to test different capabilities:
   - "What rooms do you have available?"
   - "Can you recommend a room for 2 people with a view?"
   - "I'd like to make a booking"
   - "What's your cancellation policy?"

See TESTING_GUIDE.md for comprehensive test scenarios.

## Documentation

Additional documentation is provided for different aspects of the system:

- **QUICK_START.md**: Backend initialization and setup
- **FRONTEND_SETUP.md**: Frontend installation and configuration
- **TESTING_GUIDE.md**: Comprehensive testing procedures
- **DEPLOYMENT_GUIDE.md**: Docker and Railway deployment
- **IMPLEMENTATION_SUMMARY.md**: Detailed architecture overview
- **PRODUCTION_SETUP.md**: Production deployment checklist
- **VOICE_FEATURE_SETUP.md**: Voice feature configuration

## Deployment

The application is ready for production deployment.

**Docker Deployment:**
Build and run using provided Dockerfiles and docker-compose configuration. The setup includes proper volume management for database persistence and logs.

**Cloud Deployment:**
Railway configuration is included. Connect your GitHub repository to Railway, configure environment variables, and deploy automatically on push.

See DEPLOYMENT_GUIDE.md for detailed instructions.

## Code Quality

The codebase follows professional software engineering standards:

- Type hints throughout for code clarity and IDE support
- Comprehensive error handling with appropriate HTTP status codes
- Professional logging for debugging and monitoring
- Clean architecture with separation of concerns
- Pydantic models for data validation
- Async/await patterns for performance
- No hardcoded values or debug code
- Security best practices (no SQL injection, XSS protection, etc.)

## Security

The system implements security best practices:

- API keys stored only in environment variables
- Input validation through Pydantic models
- SQL injection prevention via ORM
- CORS properly configured for frontend
- Session-based conversation isolation
- No sensitive data in logs

## Performance

The architecture supports efficient operation:

- Database connection pooling
- Async request processing
- In-memory conversation caching
- Vector embedding caching
- Efficient database queries with indexes

## Future Enhancements

Potential improvements for production environments:

- Migration to PostgreSQL for scalability
- Centralized logging service integration
- Performance monitoring and alerting
- Kubernetes deployment support
- Multi-language support
- Advanced analytics
- Payment processing integration

## Support

For questions about the implementation:

1. Review the relevant documentation file
2. Check TESTING_GUIDE.md for known issues
3. Review application logs in the logs directory
4. Check API documentation at http://localhost:8000/docs

## Assessment Criteria

This project satisfies all requirements from the NexCell Solutions technical assessment:

- Full voice conversation support with natural interaction
- Complete agentic architecture using LangGraph
- Six integrated MCP tools exceeding the three-tool requirement
- Professional full-stack implementation
- Comprehensive documentation
- Production-ready deployment configuration
- Professional code quality and software engineering practices

## License

Internal assessment project for NexCell Solutions.

---

**Status:** Production Ready | Last Updated: July 2026
