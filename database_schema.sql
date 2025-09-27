-- Supabase Database Schema for AI Voice Agent Tool

-- Agent configurations table
CREATE TABLE IF NOT EXISTS agent_configs (
    id BIGSERIAL PRIMARY KEY,
    system_prompt TEXT NOT NULL,
    conversation_flow JSONB NOT NULL,
    emergency_keywords TEXT[] NOT NULL,
    retell_settings JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Call logs table
CREATE TABLE IF NOT EXISTS call_logs (
    id BIGSERIAL PRIMARY KEY,
    call_id VARCHAR(255) UNIQUE NOT NULL,
    driver_name VARCHAR(255) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    load_number VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'initiated',
    call_context JSONB,
    transcript TEXT,
    final_transcript TEXT,
    structured_data JSONB,
    call_started_at TIMESTAMPTZ,
    call_ended_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_call_logs_call_id ON call_logs(call_id);
CREATE INDEX IF NOT EXISTS idx_call_logs_status ON call_logs(status);
CREATE INDEX IF NOT EXISTS idx_call_logs_created_at ON call_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_agent_configs_created_at ON agent_configs(created_at DESC);

-- Insert default agent configuration with enhanced settings
INSERT INTO agent_configs (system_prompt, conversation_flow, emergency_keywords, retell_settings)
VALUES (
    'You are a professional logistics dispatcher calling to check on driver status. Be friendly, conversational, and efficient. Use natural speech patterns with occasional filler words like ''um'' and ''uh''. Ask open-ended questions and dynamically adapt based on responses. If you detect ANY emergency keywords, IMMEDIATELY abandon the current conversation thread and switch to emergency protocol. For uncooperative drivers giving one-word answers, probe twice maximum before ending the call politely. If you can''t understand due to noise, ask for repetition maximum 2 times before ending the call.',
    '{
        "greeting": "Hi {driver_name}, this is dispatch with a check call on load {load_number}. Can you give me an update on your status?",
        "follow_up_questions": [
            "What''s your current location right now?",
            "What''s your estimated time of arrival?",
            "Are you experiencing any delays or issues I should know about?",
            "How''s the traffic looking out there?"
        ],
        "emergency_response": "I understand this is an emergency situation. Let me get some quick details and I''ll have a human dispatcher call you right back immediately.",
        "uncooperative_probes": [
            "Can you give me a bit more detail on that?",
            "I need a little more information to help you out here."
        ],
        "noise_responses": [
            "Sorry, I''m having trouble hearing you clearly. Can you repeat that?",
            "The connection seems a bit unclear. Could you say that again?"
        ]
    }',
    ARRAY['emergency', 'accident', 'breakdown', 'medical', 'help', 'crash', 'injured', 'stuck', 'blowout', 'fire', 'police', 'pulling over', 'can''t drive', 'need help', 'hurt', 'bleeding'],
    '{
        "enable_backchannel": true,
        "backchannel_frequency": 0.8,
        "enable_filler_words": true,
        "filler_words": ["um", "uh", "you know"],
        "interruption_sensitivity": 0.7,
        "response_delay": 0.5,
        "voice_speed": 1.0,
        "voice_temperature": 0.7
    }'
) ON CONFLICT DO NOTHING;
