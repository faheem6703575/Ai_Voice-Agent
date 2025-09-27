# AI Voice Agent Tool - Take-Home Project Implementation

A functional web application that allows non-technical administrators to configure, test, and review calls made by an adaptive AI voice agent for logistics operations. This implementation fulfills all requirements specified in the take-home project brief.

## 🎯 Project Requirements Fulfilled

**Core Administrative Functions:**
- ✅ **Agent Configuration UI**: Simple interface to define prompts and logic that guide agent conversations
- ✅ **Call Triggering & Results**: Dashboard to enter driver name, phone number, and load number, trigger calls, and view structured results
- ✅ **Backend Logic**: FastAPI webhook for Retell AI with real-time conversation guidance and post-processing

**Logistics Scenarios Implemented:**
- ✅ **Scenario 1**: Driver Check-in with open-ended questioning and dynamic pivoting
- ✅ **Scenario 2**: Emergency Protocol with immediate conversation abandonment and escalation

## 🚀 Key Features

- **Intuitive Administrative Interface**: Three core functions accessible to non-technical users
- **Dynamic Conversation Logic**: AI adapts questioning based on driver responses
- **Emergency Detection**: Immediate protocol switch when emergency keywords detected
- **Human-like Voice Experience**: Optimized Retell AI settings with backchannel, filler words, and interruption sensitivity
- **Structured Data Extraction**: Post-call processing extracts key-value pairs from transcripts
- **Edge Case Handling**: Manages uncooperative drivers and noisy environments with limited retry logic

## 🛠 Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React with Tailwind CSS
- **Database**: Supabase (PostgreSQL)
- **AI Voice**: Retell AI
- **AI Logic**: Google Gemini Pro
- **Deployment**: Docker & Docker Compose

## 📋 Prerequisites

- Python 3.8+ 
- Node.js 16+
- Google Gemini API Key
- Retell AI Account & API Key
- Supabase Account & Project

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8+
- Node.js 16+
- **Retell AI Account** (create your own at [retellai.com](https://retellai.com))
- Google Gemini API Key (get from [ai.google.dev](https://ai.google.dev))
- Supabase Account

### Option 1: Automated Setup (Recommended)

1. **Run the automated setup:**
```bash
python setup.py
```

2. **Configure your API credentials in `.env`:**
```env
# Google Gemini Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Retell AI Configuration (CREATE YOUR OWN ACCOUNT)
RETELL_API_KEY=your_retell_api_key_here
RETELL_AGENT_ID=your_retell_agent_id_here

# Supabase Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here

# Webhook Configuration
WEBHOOK_URL=https://your-domain.com/webhook/retell
```

3. **Setup Supabase database:**
   - Create a new Supabase project at [supabase.com](https://supabase.com)
   - Go to SQL Editor and run the complete schema from `database_schema.sql`
   - Verify tables `agent_configs` and `call_logs` are created

4. **Configure Retell AI Agent:**
   - Create new agent in your Retell AI dashboard
   - Set webhook URL to your public endpoint: `https://your-domain.com/webhook/retell`
   - Enable advanced settings: backchannel, filler words, interruption sensitivity
   - Copy Agent ID to your `.env` file

5. **Start the application:**
```bash
# Windows
start_all.bat

# Or manually:
# Terminal 1 (Backend)
python app.py

# Terminal 2 (Frontend)  
cd frontend
npm start
```

6. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Docker Setup

1. **Configure environment variables:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

2. **Start with Docker Compose:**
```bash
docker-compose up -d
```

### Option 3: Manual Setup

#### Backend Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Configure your API keys in .env

# Run backend
uvicorn app:app --reload --port 8000
```

#### Frontend Setup
```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 🔧 Configuration

### Retell AI Setup

1. Create a Retell AI account at [retellai.com](https://retellai.com)
2. Create a new agent in your dashboard
3. Configure the webhook URL: `https://your-domain.com/webhook/retell`
4. Copy your API key and Agent ID to `.env`

### Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to Settings > API to get your URL and anon key
3. Run the SQL schema from `database_schema.sql`
4. Update `.env` with your Supabase credentials

### Google Gemini Setup

1. Get your API key from [ai.google.dev](https://ai.google.dev)
2. Create a new project and enable the Generative AI API
3. Add your API key to the `.env` file
4. Ensure you have access to Gemini Pro model

## 📱 Usage Guide

### 1. Agent Configuration
- Navigate to the "Agent Config" tab
- Customize the system prompt to define agent behavior
- Configure conversation flow templates
- Set emergency keywords for automatic detection
- Save your configuration

### 2. Triggering Test Calls
- Go to the Dashboard
- Enter driver name, phone number, and load number
- Click "Start Test Call" to initiate
- The agent will call the number and conduct the conversation

### 3. Reviewing Call Results
- Visit the "Call History" tab
- View all past calls with their status
- Click "View Details" to see:
  - Full conversation transcript
  - Extracted structured data
  - Call context and metadata

## 🎯 Logistics Scenarios Implementation

### Scenario 1: Driver Check-in ("Dispatch")
**Context**: Agent calls driver about specific load (e.g., Mike, Load #7891-B)
**Goal**: Open-ended questioning with dynamic pivoting based on responses

**Initial Question**: *"Hi Mike, this is Dispatch with a check call on load 7891-B. Can you give me an update on your status?"*

**Success Case - Extracted Data**:
```json
{
  "call_outcome": "In-Transit Update" | "Arrival Confirmation",
  "driver_status": "Driving" | "Delayed" | "Arrived", 
  "current_location": "I-10 near Indio, CA",
  "eta": "Tomorrow, 8:00 AM"
}
```

### Scenario 2: Emergency Protocol ("Dispatch")
**Context**: Driver interrupts routine call with emergency (e.g., "I just had a blowout")
**Goal**: Immediate conversation abandonment, gather critical info, escalate

**Emergency Response**: Agent immediately switches protocol and informs human dispatcher will call back

**Success Case - Extracted Data**:
```json
{
  "call_outcome": "Emergency Detected",
  "emergency_type": "Accident" | "Breakdown" | "Medical" | "Other",
  "emergency_location": "I-15 North, Mile Marker 123", 
  "escalation_status": "Escalation Flagged"
}
```

### Dynamic Response Handling (Special Cases)

**Uncooperative Driver**: 
- Probes for information after one-word answers
- Ends call politely after 2 attempts if driver remains unresponsive

**Noisy Environment**:
- Asks driver to repeat themselves when speech-to-text is garbled
- Ends call after 2 repetition requests with connection excuse

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/api/calls/trigger` | Initiate a new call |
| POST | `/webhook/retell` | Retell AI webhook handler |
| GET | `/api/calls/history` | Retrieve call history |
| GET | `/api/config` | Get agent configuration |
| POST | `/api/config` | Update agent configuration |

## 🧪 Testing & Validation

### Comprehensive Logistics Testing
```bash
# Test both logistics scenarios with exact requirements
python test_logistics_scenarios.py

# Validate all take-home project requirements
python validate_requirements.py

# General system testing
python test_system.py
```

**Test Coverage:**
- ✅ Scenario 1: Driver check-in with dynamic questioning
- ✅ Scenario 2: Emergency protocol with conversation abandonment  
- ✅ Uncooperative driver handling (2 probe limit)
- ✅ Noisy environment handling (2 repetition limit)
- ✅ Retell AI advanced settings (backchannel, filler words, interruption sensitivity)
- ✅ Structured data extraction with exact field requirements
- ✅ Administrative UI functionality (config, trigger, review)

## 🚀 Deployment

### Production Deployment

1. **Environment Setup:**
```bash
# Set production environment variables
export ENVIRONMENT=production
export WEBHOOK_URL=https://your-domain.com/webhook/retell
```

2. **Docker Production:**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **Manual Production:**
```bash
# Backend
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Frontend
cd frontend
npm run build
# Serve build folder with nginx or similar
```

### Webhook Configuration

Ensure your webhook endpoint is publicly accessible:
- Use ngrok for development: `ngrok http 8000`
- Configure your production domain in Retell AI dashboard
- Update `WEBHOOK_URL` in your environment variables

## 🔒 Security Considerations

- Never commit API keys to version control
- Use environment variables for all sensitive data
- Implement rate limiting for production deployments
- Regularly rotate API keys
- Use HTTPS for all webhook endpoints

## 📊 Monitoring & Logging

The application includes comprehensive logging:
- All API requests and responses
- Call events and status changes
- Error tracking and debugging info
- Performance metrics

Monitor logs with:
```bash
# View backend logs
tail -f app.log

# Docker logs
docker-compose logs -f backend
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `python test_system.py`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section below
2. Review the test output: `python test_system.py`
3. Check application logs
4. Create an issue in the repository

## 🔧 Troubleshooting

### Common Issues

**"Failed to initiate call"**
- ✅ Verify Retell AI API key and Agent ID are correct
- ✅ Check webhook URL is publicly accessible (use ngrok for development)
- ✅ Ensure phone number format is correct (+1234567890)
- ✅ Confirm Retell agent is configured with correct webhook endpoint

**"Gemini API error"**
- ✅ Verify Gemini API key is valid and active
- ✅ Check that Generative AI API is enabled in your Google Cloud project
- ✅ Ensure you have access to Gemini Pro model
- ✅ Verify API quota limits are not exceeded

**"Database connection failed"**
- ✅ Verify Supabase URL and anon key are correct
- ✅ Check database schema from `database_schema.sql` is properly executed
- ✅ Ensure network connectivity to Supabase
- ✅ Verify tables `agent_configs` and `call_logs` exist

**"Emergency detection not working"**
- ✅ Check emergency keywords in agent configuration
- ✅ Test with exact phrases: "I just had a blowout", "accident", "breakdown"
- ✅ Verify case-insensitive matching in conversation logic

**"Structured data extraction failing"**
- ✅ Ensure conversation transcripts are complete
- ✅ Check Gemini API responses for extraction prompts
- ✅ Verify exact field names match requirements

**Frontend won't start**
- ✅ Run `npm install` in frontend directory
- ✅ Check Node.js version (16+ required)
- ✅ Clear npm cache: `npm cache clean --force`

### Debug Mode

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
python app.py
```

### Webhook Testing

Test webhook locally with ngrok:
```bash
# Install ngrok and expose local server
ngrok http 8000

# Use the ngrok URL in Retell AI webhook configuration
# Example: https://abc123.ngrok.io/webhook/retell
```

## 📋 Take-Home Project Checklist

**✅ Technology Stack Requirements:**
- [x] React frontend for administrative interface
- [x] FastAPI backend serving as Retell AI webhook
- [x] Supabase database for configuration and call logs
- [x] Retell AI integration with advanced voice settings
- [x] Google Gemini Pro for conversation logic

**✅ Administrative Functions:**
- [x] Agent Configuration UI for prompts and logic
- [x] Call Triggering with driver name, phone, load number
- [x] Results viewing with structured data and transcripts
- [x] Post-processing for transcript structuring

**✅ Logistics Scenarios:**
- [x] Scenario 1: Driver check-in with open-ended questioning
- [x] Scenario 2: Emergency protocol with conversation abandonment
- [x] Dynamic response handling for uncooperative drivers
- [x] Noisy environment management with limited retries

**✅ Retell AI Optimization:**
- [x] Backchannel responses ("mm-hmm", "yeah")
- [x] Filler words ("um", "uh", "you know")
- [x] Interruption sensitivity optimization
- [x] Human-like voice experience settings

**✅ Structured Data Requirements:**
- [x] Exact field names and values as specified
- [x] Normal calls: call_outcome, driver_status, current_location, eta
- [x] Emergency calls: call_outcome, emergency_type, emergency_location, escalation_status

## 🎉 Project Status: COMPLETE

This implementation fully satisfies all requirements specified in the take-home project brief. The system is ready for demonstration and production deployment with comprehensive testing, documentation, and validation scripts.
