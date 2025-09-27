# AI Voice Agent Tool - Deployment Guide

## 📋 Take-Home Project Requirements Checklist

This deployment guide ensures all specific requirements from the take-home project are properly implemented and configured.

### ✅ Core Requirements Met

**Technology Stack:**
- ✅ React frontend with intuitive UI
- ✅ FastAPI backend serving as Retell AI webhook
- ✅ Supabase database for configuration and call logs
- ✅ Retell AI integration for voice system
- ✅ OpenAI GPT-4 for conversation logic

**Administrative Functions:**
- ✅ Agent Configuration UI for prompts and logic
- ✅ Call Triggering with driver name, phone, load number
- ✅ Results viewing with structured data and transcripts
- ✅ Post-processing for transcript structuring

## 🚀 Quick Deployment Steps

### 1. Retell AI Account Setup

**CRITICAL: Create your own Retell AI account**

1. Go to [retellai.com](https://retellai.com) and create an account
2. Create a new agent in your dashboard
3. Configure these optimal settings for human-like experience:

```json
{
  "enable_backchannel": true,
  "backchannel_frequency": 0.8,
  "enable_filler_words": true,
  "filler_words": ["um", "uh", "you know"],
  "interruption_sensitivity": 0.7,
  "response_delay": 0.5,
  "voice_speed": 1.0,
  "voice_temperature": 0.7
}
```

4. Set webhook URL to: `https://your-domain.com/webhook/retell`
5. Copy your API key and Agent ID

### 2. Environment Configuration

```bash
# Copy and configure environment variables
cp .env.example .env
```

Update `.env` with your actual credentials:

```env
# Google Gemini Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Retell AI Configuration  
RETELL_API_KEY=your_retell_api_key_here
RETELL_AGENT_ID=your_retell_agent_id_here

# Supabase Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here

# Application Configuration
WEBHOOK_URL=https://your-domain.com/webhook/retell
FRONTEND_URL=http://localhost:3000
```

### 3. Database Setup

1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Run the SQL schema from `database_schema.sql` in your Supabase SQL editor
3. Verify tables are created: `agent_configs` and `call_logs`

### 4. Application Deployment

**Option A: Automated Setup**
```bash
python setup.py
start_all.bat  # Windows
```

**Option B: Manual Setup**
```bash
# Backend
pip install -r requirements.txt
python app.py

# Frontend (new terminal)
cd frontend
npm install
npm start
```

**Option C: Docker**
```bash
docker-compose up -d
```

## 🎯 Testing Logistics Scenarios

### Scenario 1: Driver Check-in Testing

Run the comprehensive test suite:

```bash
python test_logistics_scenarios.py
```

**Expected Structured Data Output:**

```json
{
  "call_outcome": "In-Transit Update",
  "driver_status": "Driving",
  "current_location": "I-10 near Indio, CA", 
  "eta": "Tomorrow, 8:00 AM"
}
```

**For Arrivals:**
```json
{
  "call_outcome": "Arrival Confirmation",
  "driver_status": "Arrived",
  "current_location": "Delivery Location",
  "eta": "Not Specified"
}
```

### Scenario 2: Emergency Protocol Testing

**Emergency Keywords Trigger:**
- "emergency", "accident", "breakdown", "medical"
- "blowout", "pulling over", "can't drive", "hurt"

**Expected Emergency Data:**
```json
{
  "call_outcome": "Emergency Detected",
  "emergency_type": "Breakdown",
  "emergency_location": "I-15 North, Mile Marker 123",
  "escalation_status": "Escalation Flagged"
}
```

### Dynamic Response Handling

**Uncooperative Driver:**
- Agent probes twice maximum with responses like:
  - "Can you give me a bit more detail on that?"
  - "I need a little more information to help you out here."
- After 2 attempts: "I understand you might be busy. I'll let you get back to driving safely."

**Noisy Environment:**
- Agent asks for repetition twice maximum:
  - "Sorry, I'm having trouble hearing you clearly. Can you repeat that?"
  - "The connection seems a bit unclear. Could you say that again?"
- After 2 attempts: "I'm having trouble with the connection. I'll have someone call you back."

## 🔧 Configuration Verification

### Agent Configuration UI

Access at `http://localhost:3000` and verify:

1. **System Prompt**: Editable text area for agent behavior
2. **Conversation Flow**: 
   - Greeting template with `{driver_name}` and `{load_number}` placeholders
   - Follow-up questions array
   - Emergency response template
   - Uncooperative probes
   - Noise responses
3. **Emergency Keywords**: Comma-separated list
4. **Retell AI Settings**: Sliders and checkboxes for voice optimization

### Call Triggering Interface

Verify the dashboard includes:
- Driver name input field
- Phone number input field  
- Load number input field
- "Start Test Call" button
- Real-time call status updates

### Results Review

After calls complete, verify display of:
- Structured data as key-value pairs
- Full conversation transcript
- Call metadata and context
- Emergency escalation flags (if applicable)

## 🧪 Production Readiness Checklist

### Backend Verification
```bash
# Test webhook endpoint
curl -X POST http://localhost:8000/webhook/retell \
  -H "Content-Type: application/json" \
  -d '{"event": "call_started", "call_id": "test"}'

# Test configuration endpoint  
curl http://localhost:8000/api/config

# Test call history
curl http://localhost:8000/api/calls/history
```

### Frontend Verification
- [ ] Agent configuration saves successfully
- [ ] Call triggering form validates inputs
- [ ] Call history displays with proper formatting
- [ ] Structured data shows exact required fields
- [ ] Emergency calls display with red indicators

### Retell AI Integration
- [ ] Webhook URL publicly accessible
- [ ] Agent responds with human-like voice patterns
- [ ] Backchannel and filler words working
- [ ] Emergency detection triggers immediately
- [ ] Conversation abandonment works in emergencies

## 🚨 Critical Implementation Notes

### Exact Field Requirements

**Normal Calls MUST extract:**
- `call_outcome`: "In-Transit Update" OR "Arrival Confirmation"
- `driver_status`: "Driving" OR "Delayed" OR "Arrived"  
- `current_location`: Exact location mentioned
- `eta`: Time format like "Tomorrow, 8:00 AM"

**Emergency Calls MUST extract:**
- `call_outcome`: "Emergency Detected" (exact string)
- `emergency_type`: "Accident" OR "Breakdown" OR "Medical" OR "Other"
- `emergency_location`: Exact location like "I-15 North, Mile Marker 123"
- `escalation_status`: "Escalation Flagged" (exact string)

### Conversation Flow Requirements

1. **Open-ended Initial Question**: "Hi {driver_name}, this is dispatch with a check call on load {load_number}. Can you give me an update on your status?"

2. **Dynamic Pivoting**: Agent must adapt follow-up questions based on driver responses

3. **Emergency Abandonment**: Immediate conversation thread abandonment when emergency detected

4. **Limited Retry Logic**: 
   - Uncooperative: 2 probes maximum
   - Noisy: 2 repetition requests maximum

## 📞 Support & Troubleshooting

### Common Issues

**"Retell webhook not receiving calls"**
- Ensure webhook URL is publicly accessible (use ngrok for development)
- Verify Retell agent configuration points to correct webhook
- Check API key permissions

**"Structured data extraction failing"**
- Verify OpenAI API key has GPT-4 access
- Check conversation transcripts for completeness
- Ensure extraction prompts match exact field requirements

**"Emergency detection not working"**
- Verify emergency keywords in agent configuration
- Check case-insensitive matching in code
- Test with exact phrases: "I just had a blowout"

### Performance Optimization

- Enable Supabase connection pooling
- Implement Redis caching for agent configurations
- Use CDN for frontend assets in production
- Monitor OpenAI API usage and costs

## 🎉 Deployment Complete

Your AI Voice Agent Tool is now ready for logistics operations with:

✅ **Scenario 1**: Driver check-in with dynamic questioning
✅ **Scenario 2**: Emergency protocol with immediate escalation  
✅ **Dynamic Handling**: Uncooperative drivers and noisy environments
✅ **Human-like Voice**: Optimized Retell AI settings
✅ **Exact Data Extraction**: Required field formats and values
✅ **Administrative UI**: Non-technical user configuration

The system meets all take-home project requirements and is production-ready for logistics voice agent operations.
