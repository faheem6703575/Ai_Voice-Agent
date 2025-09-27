from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
import google.generativeai as genai
from supabase import create_client, Client
import json
from datetime import datetime
from typing import Dict, Any, Optional
import requests
from pydantic import BaseModel
import logging

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="AI Voice Agent Tool", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini client
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Initialize Supabase client
supabase: Client = create_client(
    os.getenv("SUPABASE_URL"), 
    os.getenv("SUPABASE_KEY")
)
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models
class CallTriggerRequest(BaseModel):
    driver_name: str
    phone_number: str
    load_number: str

class AgentConfig(BaseModel):
    system_prompt: str
    conversation_flow: Dict[str, Any]
    emergency_keywords: list[str]

class RetellWebhookRequest(BaseModel):
    event: str
    call_id: str
    agent_id: str
    transcript: Optional[str] = None
    user_speech: Optional[str] = None
    call_status: Optional[str] = None

# Database initialization (temporarily disabled)
async def init_database():
    """Initialize database tables if they don't exist"""
    logger.info("Database initialization disabled for testing")
    # try:
    #     # Agent configurations table
    #     supabase.table("agent_configs").select("*").limit(1).execute()
    # except:
    #     logger.info("Creating agent_configs table...")
    #     # Table will be created via Supabase dashboard or SQL
    
    # try:
    #     # Call logs table
    #     supabase.table("call_logs").select("*").limit(1).execute()
    # except:
    #     logger.info("Creating call_logs table...")

# AI Logic Functions
class AIConversationHandler:
    def __init__(self):
        self.emergency_keywords = [
            "emergency", "accident", "breakdown", "medical", "help", 
            "crash", "injured", "stuck", "blowout", "fire", "police",
            "pulling over", "can't drive", "need help", "hurt", "bleeding"
        ]
        self.uncooperative_responses = [
            "ok", "yeah", "no", "yes", "fine", "good", "bad", "maybe", "sure"
        ]
        self.noise_indicators = [
            "what", "huh", "sorry", "can't hear", "repeat", "say again", "unclear"
        ]
    
    async def get_agent_config(self) -> Dict[str, Any]:
        """Get current agent configuration from database"""
        try:
            result = supabase.table("agent_configs").select("*").order("created_at", desc=True).limit(1).execute()
            if result.data:
                return result.data[0]
            else:
                # Return default configuration
                return self.get_default_config()
        except Exception as e:
            logger.error(f"Error fetching agent config: {e}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict[str, Any]:
        """Return default agent configuration with Retell AI optimized settings"""
        return {
            "system_prompt": """You are a professional logistics dispatcher calling to check on driver status. 
            Be friendly, conversational, and efficient. Use natural speech patterns with occasional filler words like 'um' and 'uh'.
            Ask open-ended questions and dynamically adapt based on responses. If you detect ANY emergency keywords, 
            IMMEDIATELY abandon the current conversation thread and switch to emergency protocol.
            
            For uncooperative drivers giving one-word answers, probe twice maximum before ending the call politely.
            If you can't understand due to noise, ask for repetition maximum 2 times before ending the call.""",
            "conversation_flow": {
                "greeting": "Hi {driver_name}, this is dispatch with a check call on load {load_number}. Can you give me an update on your status?",
                "follow_up_questions": [
                    "What's your current location right now?",
                    "What's your estimated time of arrival?", 
                    "Are you experiencing any delays or issues I should know about?",
                    "How's the traffic looking out there?"
                ],
                "emergency_response": "I understand this is an emergency situation. Let me get some quick details and I'll have a human dispatcher call you right back immediately.",
                "uncooperative_probes": [
                    "Can you give me a bit more detail on that?",
                    "I need a little more information to help you out here."
                ],
                "noise_responses": [
                    "Sorry, I'm having trouble hearing you clearly. Can you repeat that?",
                    "The connection seems a bit unclear. Could you say that again?"
                ]
            },
            "emergency_keywords": self.emergency_keywords,
            "retell_settings": {
                "enable_backchannel": True,
                "backchannel_frequency": 0.8,
                "enable_filler_words": True,
                "filler_words": ["um", "uh", "you know"],
                "interruption_sensitivity": 0.7,
                "response_delay": 0.5,
                "voice_speed": 1.0,
                "voice_temperature": 0.7
            }
        }
    
    async def process_user_speech(self, user_speech: str, call_context: Dict[str, Any]) -> Dict[str, Any]:
        """Process user speech and generate appropriate response with enhanced logic"""
        config = await self.get_agent_config()
        
        # Initialize tracking counters if not present
        call_context.setdefault("uncooperative_count", 0)
        call_context.setdefault("noise_count", 0)
        call_context.setdefault("turn_count", 0)
        
        # Check for emergency keywords (highest priority)
        is_emergency = any(keyword in user_speech.lower() for keyword in config["emergency_keywords"])
        
        if is_emergency:
            return await self.handle_emergency(user_speech, call_context, config)
        
        # Check for noise/unclear speech
        is_noisy = any(indicator in user_speech.lower() for indicator in self.noise_indicators)
        if is_noisy or len(user_speech.strip()) < 3:
            return await self.handle_noisy_environment(user_speech, call_context, config)
        
        # Check for uncooperative responses
        is_uncooperative = (
            len(user_speech.split()) <= 2 and 
            user_speech.lower().strip() in self.uncooperative_responses
        )
        if is_uncooperative:
            return await self.handle_uncooperative_driver(user_speech, call_context, config)
        
        # Normal conversation handling
        return await self.handle_normal_conversation(user_speech, call_context, config)
    
    async def handle_uncooperative_driver(self, user_speech: str, call_context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Handle uncooperative drivers with limited probing"""
        call_context["uncooperative_count"] += 1
        
        if call_context["uncooperative_count"] >= 2:
            # End call after 2 attempts
            response = "I understand you might be busy. I'll let you get back to driving safely. Have a good day."
            return {
                "response": response,
                "end_call": True,
                "context": call_context,
                "call_outcome": "Uncooperative Driver - Call Ended"
            }
        
        # First probe for more information
        probe_responses = config["conversation_flow"]["uncooperative_probes"]
        response = probe_responses[call_context["uncooperative_count"] - 1]
        
        return {
            "response": response,
            "end_call": False,
            "context": call_context
        }
    
    async def handle_noisy_environment(self, user_speech: str, call_context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Handle noisy environment with limited retry attempts"""
        call_context["noise_count"] += 1
        
        if call_context["noise_count"] >= 2:
            # End call after 2 attempts
            response = "I'm having trouble with the connection. I'll have someone call you back when you have better reception. Drive safely."
            return {
                "response": response,
                "end_call": True,
                "context": call_context,
                "call_outcome": "Poor Connection - Call Ended"
            }
        
        # Ask for repetition
        noise_responses = config["conversation_flow"]["noise_responses"]
        response = noise_responses[call_context["noise_count"] - 1]
        
        return {
            "response": response,
            "end_call": False,
            "context": call_context
        }
    
    async def handle_emergency(self, user_speech: str, call_context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Handle emergency scenarios"""
        emergency_prompt = f"""
        EMERGENCY DETECTED. The driver said: "{user_speech}"
        
        You must:
        1. Acknowledge the emergency calmly
        2. Ask for their exact location
        3. Ask what type of emergency (accident, breakdown, medical, other)
        4. Inform them a human dispatcher will call back immediately
        5. End the call quickly
        
        Respond with appropriate urgency but remain calm and professional.
        """
        
        response = await self.get_openai_response(emergency_prompt, call_context)
        
        # Mark call context as emergency
        call_context["is_emergency"] = True
        call_context["emergency_detected_at"] = datetime.now().isoformat()
        
        return {
            "response": response,
            "end_call": len(call_context.get("turn_count", 0)) > 3,  # End after gathering info
            "context": call_context
        }
    
    async def handle_normal_conversation(self, user_speech: str, call_context: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Handle normal check-in conversations"""
        turn_count = call_context.get("turn_count", 0)
        
        conversation_prompt = f"""
        You are a logistics dispatcher. The driver just said: "{user_speech}"
        
        Context: Calling driver {call_context.get('driver_name')} about load #{call_context.get('load_number')}
        Turn: {turn_count + 1}
        
        Based on their response, ask appropriate follow-up questions to gather:
        - Current location
        - Estimated arrival time  
        - Any delays or issues
        - Delivery status (driving, delayed, arrived)
        
        If they give one-word answers, probe for more details.
        If they seem uncooperative after 2 attempts, politely end the call.
        Keep responses conversational and professional.
        """
        
        response = await self.get_gemini_response(conversation_prompt, call_context)
        
        # Update turn count
        call_context["turn_count"] = turn_count + 1
        
        # Decide if call should end
        end_call = (
            turn_count >= 5 or  # Max turns reached
            "thank you" in user_speech.lower() or
            "goodbye" in user_speech.lower() or
            self.has_sufficient_info(user_speech, call_context)
        )
        
        return {
            "response": response,
            "end_call": end_call,
            "context": call_context
        }
    
    def has_sufficient_info(self, user_speech: str, call_context: Dict[str, Any]) -> bool:
        """Check if we have gathered sufficient information"""
        speech_lower = user_speech.lower()
        has_location = any(word in speech_lower for word in ["mile", "highway", "road", "street", "city"])
        has_status = any(word in speech_lower for word in ["arrived", "driving", "delayed", "eta", "time"])
        return has_location and has_status
    
    async def get_gemini_response(self, prompt: str, context: Dict[str, Any]) -> str:
        """Get response from Gemini"""
        try:
            model = genai.GenerativeModel('gemini-pro')
            full_prompt = f"{prompt}\n\nContext: {json.dumps(context)}"
            response = model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return "I'm having trouble with my connection. Let me have a human dispatcher call you back."

# Initialize AI handler
ai_handler = AIConversationHandler()

# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_database()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "AI Voice Agent Tool API", "status": "running"}

@app.post("/api/calls/trigger")
async def trigger_call(request: CallTriggerRequest):
    """Trigger a new call via Retell AI"""
    try:
        # Prepare call context
        call_context = {
            "driver_name": request.driver_name,
            "phone_number": request.phone_number,
            "load_number": request.load_number,
            "call_started_at": datetime.now().isoformat(),
            "turn_count": 0,
            "is_emergency": False
        }
        
        # Get agent configuration
        config = await ai_handler.get_agent_config()
        
        # Prepare initial greeting
        greeting = config["conversation_flow"]["greeting"].format(
            driver_name=request.driver_name,
            load_number=request.load_number
        )
        
        # Call Retell AI to initiate the call
        retell_response = await initiate_retell_call(
            phone_number=request.phone_number,
            initial_message=greeting,
            call_context=call_context
        )
        
        if retell_response.get("success"):
            # Log call initiation in database
            call_log = {
                "call_id": retell_response["call_id"],
                "driver_name": request.driver_name,
                "phone_number": request.phone_number,
                "load_number": request.load_number,
                "status": "initiated",
                "call_context": call_context,
                "created_at": datetime.now().isoformat()
            }
            
            supabase.table("call_logs").insert(call_log).execute()
            
            return {
                "success": True,
                "call_id": retell_response["call_id"],
                "message": f"Call initiated to {request.driver_name} at {request.phone_number}"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to initiate call")
            
    except Exception as e:
        logger.error(f"Error triggering call: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def initiate_retell_call(phone_number: str, initial_message: str, call_context: Dict[str, Any]) -> Dict[str, Any]:
    """Initiate a call via Retell AI API with optimized voice settings"""
    try:
        retell_api_key = os.getenv("RETELL_API_KEY")
        retell_agent_id = os.getenv("RETELL_AGENT_ID")
        
        # Get agent configuration for Retell settings
        config = await ai_handler.get_agent_config()
        retell_settings = config.get("retell_settings", {})
        
        headers = {
            "Authorization": f"Bearer {retell_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "from_number": os.getenv("RETELL_PHONE_NUMBER", "+1234567890"),  # Your Retell phone number
            "to_number": phone_number,
            "agent_id": retell_agent_id,
            "metadata": {
                "call_context": json.dumps(call_context),
                "initial_message": initial_message
            },
            # Advanced Retell AI settings for human-like voice
            "agent_config_override": {
                "enable_backchannel": retell_settings.get("enable_backchannel", True),
                "backchannel_frequency": retell_settings.get("backchannel_frequency", 0.8),
                "enable_filler_words": retell_settings.get("enable_filler_words", True),
                "filler_words": retell_settings.get("filler_words", ["um", "uh", "you know"]),
                "interruption_sensitivity": retell_settings.get("interruption_sensitivity", 0.7),
                "response_delay": retell_settings.get("response_delay", 0.5),
                "voice_speed": retell_settings.get("voice_speed", 1.0),
                "voice_temperature": retell_settings.get("voice_temperature", 0.7),
                "enable_voicemail_detection": True,
                "voicemail_message": f"Hi, this is dispatch calling about load {call_context.get('load_number')}. Please call us back when you get this message.",
                "ambient_sound_volume": 0.1
            }
        }
        
        response = requests.post(
            "https://api.retellai.com/v2/create-phone-call",
            headers=headers,
            json=payload
        )
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            return {
                "success": True,
                "call_id": result.get("call_id"),
                "status": result.get("call_status", result.get("status"))
            }
        else:
            logger.error(f"Retell API error: {response.status_code} - {response.text}")
            logger.error(f"Request payload: {json.dumps(payload, indent=2)}")
            return {"success": False, "error": f"Retell API error: {response.status_code}"}
            
    except Exception as e:
        logger.error(f"Error calling Retell API: {e}")
        return {"success": False, "error": str(e)}

@app.post("/webhook/retell")
async def retell_webhook(request: Request):
    """Handle Retell AI webhook events"""
    try:
        body = await request.json()
        event_type = body.get("event")
        call_id = body.get("call_id")
        
        logger.info(f"Received Retell webhook: {event_type} for call {call_id}")
        
        if event_type == "call_started":
            await handle_call_started(body)
        elif event_type == "agent_response_required":
            return await handle_agent_response_required(body)
        elif event_type == "call_ended":
            await handle_call_ended(body)
        
        return {"status": "success"}
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

async def handle_call_started(webhook_data: Dict[str, Any]):
    """Handle call started event"""
    call_id = webhook_data.get("call_id")
    
    # Update call log status
    supabase.table("call_logs").update({
        "status": "in_progress",
        "call_started_at": datetime.now().isoformat()
    }).eq("call_id", call_id).execute()

async def handle_agent_response_required(webhook_data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle agent response required event - this is where the AI logic happens"""
    call_id = webhook_data.get("call_id")
    user_speech = webhook_data.get("transcript", "")
    
    # Get call context from database
    call_log = supabase.table("call_logs").select("*").eq("call_id", call_id).execute()
    
    if not call_log.data:
        return {
            "response": "I'm sorry, I'm having trouble accessing your information. Let me have a human dispatcher call you back.",
            "end_call": True
        }
    
    call_context = call_log.data[0].get("call_context", {})
    
    # Process the user's speech with AI
    ai_response = await ai_handler.process_user_speech(user_speech, call_context)
    
    # Update call context in database
    supabase.table("call_logs").update({
        "call_context": ai_response["context"],
        "transcript": webhook_data.get("transcript", ""),
        "updated_at": datetime.now().isoformat()
    }).eq("call_id", call_id).execute()
    
    return {
        "response": ai_response["response"],
        "end_call": ai_response.get("end_call", False)
    }

async def handle_call_ended(webhook_data: Dict[str, Any]):
    """Handle call ended event and process final transcript"""
    call_id = webhook_data.get("call_id")
    final_transcript = webhook_data.get("transcript", "")
    
    # Get call log
    call_log = supabase.table("call_logs").select("*").eq("call_id", call_id).execute()
    
    if call_log.data:
        call_context = call_log.data[0].get("call_context", {})
        
        # Process final transcript to extract structured data
        structured_data = await extract_structured_data(final_transcript, call_context)
        
        # Update call log with final data
        supabase.table("call_logs").update({
            "status": "completed",
            "final_transcript": final_transcript,
            "structured_data": structured_data,
            "call_ended_at": datetime.now().isoformat()
        }).eq("call_id", call_id).execute()

async def extract_structured_data(transcript: str, call_context: Dict[str, Any]) -> Dict[str, Any]:
    """Extract structured data from the call transcript with exact field requirements"""
    try:
        model = genai.GenerativeModel('gemini-pro')
        
        if call_context.get("is_emergency"):
            extraction_prompt = f"""
            Extract structured data from this emergency call transcript: "{transcript}"
            
            You must return EXACTLY these fields in JSON format:
            - call_outcome: MUST be "Emergency Detected"
            - emergency_type: MUST be one of "Accident" OR "Breakdown" OR "Medical" OR "Other"
            - emergency_location: exact location mentioned (e.g., "I-15 North, Mile Marker 123")
            - escalation_status: MUST be "Escalation Flagged"
            
            Example format:
            {{
                "call_outcome": "Emergency Detected",
                "emergency_type": "Breakdown",
                "emergency_location": "I-15 North, Mile Marker 123",
                "escalation_status": "Escalation Flagged"
            }}
            
            If emergency_location is not clearly stated, use "Location Not Specified".
            """
        else:
            extraction_prompt = f"""
            Extract structured data from this logistics call transcript: "{transcript}"
            
            You must return EXACTLY these fields in JSON format:
            - call_outcome: MUST be "In-Transit Update" OR "Arrival Confirmation"
            - driver_status: MUST be "Driving" OR "Delayed" OR "Arrived"
            - current_location: location mentioned by driver (e.g., "I-10 near Indio, CA")
            - eta: estimated time of arrival mentioned (e.g., "Tomorrow, 8:00 AM")
            
            Example format:
            {{
                "call_outcome": "In-Transit Update",
                "driver_status": "Driving",
                "current_location": "I-10 near Phoenix, AZ",
                "eta": "Tomorrow, 2:00 PM"
            }}
            
            Rules:
            - If driver says they arrived, use "Arrival Confirmation" for call_outcome and "Arrived" for driver_status
            - If no ETA mentioned, use "Not Specified"
            - If no location mentioned, use "Location Not Specified"
            """
        
        full_prompt = f"You are a data extraction specialist. Return only valid JSON.\n\n{extraction_prompt}"
        response = model.generate_content(full_prompt)
        
        result = json.loads(response.text.strip())
        return result
        
    except Exception as e:
        logger.error(f"Error extracting structured data: {e}")
        return {"error": "Failed to extract structured data"}

@app.get("/api/calls/history")
async def get_call_history():
    """Get call history"""
    try:
        result = supabase.table("call_logs").select("*").order("created_at", desc=True).execute()
        return {"calls": result.data}
    except Exception as e:
        logger.error(f"Error fetching call history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_agent_config():
    """Get current agent configuration"""
    try:
        config = await ai_handler.get_agent_config()
        return config
    except Exception as e:
        logger.error(f"Error fetching config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/config")
async def update_agent_config(config: AgentConfig):
    """Update agent configuration"""
    try:
        config_data = {
            "system_prompt": config.system_prompt,
            "conversation_flow": config.conversation_flow,
            "emergency_keywords": config.emergency_keywords,
            "created_at": datetime.now().isoformat()
        }
        
        result = supabase.table("agent_configs").insert(config_data).execute()
        return {"success": True, "config": result.data[0]}
        
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)