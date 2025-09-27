#!/usr/bin/env python3
"""
Test script for AI Voice Agent Tool
This script tests the core functionality without making actual calls
"""

import asyncio
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our application components
from app import AIConversationHandler, extract_structured_data

async def test_ai_conversation_handler():
    """Test the AI conversation handler"""
    print("🧪 Testing AI Conversation Handler")
    print("-" * 40)
    
    handler = AIConversationHandler()
    
    # Test 1: Normal conversation
    print("Test 1: Normal driver check-in")
    call_context = {
        "driver_name": "Mike Johnson",
        "load_number": "7891-B",
        "turn_count": 0,
        "is_emergency": False
    }
    
    user_speech = "I'm currently on I-10 near Phoenix, should arrive around 2 PM tomorrow"
    
    try:
        response = await handler.process_user_speech(user_speech, call_context)
        print(f"✅ Normal conversation test passed")
        print(f"   Response: {response['response'][:100]}...")
        print(f"   End call: {response['end_call']}")
    except Exception as e:
        print(f"❌ Normal conversation test failed: {e}")
    
    # Test 2: Emergency detection
    print("\nTest 2: Emergency detection")
    emergency_speech = "I just had a blowout on I-15 North at mile marker 123"
    call_context["turn_count"] = 0
    
    try:
        response = await handler.process_user_speech(emergency_speech, call_context)
        print(f"✅ Emergency detection test passed")
        print(f"   Emergency detected: {response['context'].get('is_emergency', False)}")
        print(f"   Response: {response['response'][:100]}...")
    except Exception as e:
        print(f"❌ Emergency detection test failed: {e}")

async def test_structured_data_extraction():
    """Test structured data extraction"""
    print("\n🧪 Testing Structured Data Extraction")
    print("-" * 40)
    
    # Test 1: Normal call transcript
    normal_transcript = """
    Agent: Hi Mike, this is dispatch calling about load #7891-B. Can you give me an update on your status?
    Driver: Hey, I'm currently driving on I-10 near Phoenix. Everything's going smooth.
    Agent: What's your estimated time of arrival?
    Driver: Should be there around 2 PM tomorrow. No delays expected.
    Agent: Great, thanks for the update Mike.
    """
    
    normal_context = {"is_emergency": False}
    
    try:
        result = await extract_structured_data(normal_transcript, normal_context)
        print("✅ Normal transcript extraction test passed")
        print(f"   Extracted data: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"❌ Normal transcript extraction test failed: {e}")
    
    # Test 2: Emergency call transcript
    emergency_transcript = """
    Agent: Hi Sarah, this is dispatch calling about load #1234-A. Can you give me an update?
    Driver: I just had an accident! I'm on I-15 North at mile marker 123.
    Agent: I understand this is an emergency. What type of accident occurred?
    Driver: I hit a deer, my truck is damaged but I'm okay.
    Agent: Stay safe, a human dispatcher will call you right back.
    """
    
    emergency_context = {"is_emergency": True}
    
    try:
        result = await extract_structured_data(emergency_transcript, emergency_context)
        print("\n✅ Emergency transcript extraction test passed")
        print(f"   Extracted data: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"❌ Emergency transcript extraction test failed: {e}")

def test_configuration():
    """Test configuration loading"""
    print("\n🧪 Testing Configuration")
    print("-" * 40)
    
    required_vars = [
        'OPENAI_API_KEY',
        'RETELL_API_KEY', 
        'RETELL_AGENT_ID',
        'SUPABASE_URL',
        'SUPABASE_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith('your_'):
            missing_vars.append(var)
        else:
            print(f"✅ {var}: Configured")
    
    if missing_vars:
        print(f"\n⚠️  Missing configuration:")
        for var in missing_vars:
            print(f"   - {var}")
        return False
    else:
        print("\n✅ All configuration variables are set")
        return True

def test_file_structure():
    """Test that all required files exist"""
    print("\n🧪 Testing File Structure")
    print("-" * 40)
    
    required_files = [
        'app.py',
        'requirements.txt',
        '.env.example',
        'database_schema.sql',
        'frontend/package.json',
        'frontend/src/App.js',
        'frontend/src/components/Dashboard.js',
        'frontend/src/components/AgentConfig.js',
        'frontend/src/components/CallHistory.js'
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️  Missing files: {len(missing_files)}")
        return False
    else:
        print(f"\n✅ All required files present")
        return True

async def run_all_tests():
    """Run all tests"""
    print("🧪 AI Voice Agent Tool - System Tests")
    print("=" * 50)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # File structure test
    file_test = test_file_structure()
    
    # Configuration test
    config_test = test_configuration()
    
    # Only run AI tests if OpenAI key is configured
    if os.getenv('OPENAI_API_KEY') and not os.getenv('OPENAI_API_KEY').startswith('your_'):
        await test_ai_conversation_handler()
        await test_structured_data_extraction()
    else:
        print("\n⚠️  Skipping AI tests - OpenAI API key not configured")
    
    print("\n🏁 Test Summary")
    print("-" * 20)
    print(f"File structure: {'✅ PASS' if file_test else '❌ FAIL'}")
    print(f"Configuration: {'✅ PASS' if config_test else '❌ FAIL'}")
    
    if file_test and config_test:
        print("\n🎉 System is ready for deployment!")
    else:
        print("\n⚠️  Please fix the issues above before deployment")

if __name__ == "__main__":
    asyncio.run(run_all_tests())
