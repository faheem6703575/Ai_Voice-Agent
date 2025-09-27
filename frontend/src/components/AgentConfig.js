import React, { useState, useEffect } from 'react';
import { Save, RefreshCw, Settings, MessageSquare, AlertTriangle } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const AgentConfig = () => {
  const [config, setConfig] = useState({
    system_prompt: '',
    conversation_flow: {
      greeting: '',
      follow_up_questions: [],
      emergency_response: '',
      uncooperative_probes: [],
      noise_responses: []
    },
    emergency_keywords: [],
    retell_settings: {
      enable_backchannel: true,
      backchannel_frequency: 0.8,
      enable_filler_words: true,
      filler_words: ['um', 'uh', 'you know'],
      interruption_sensitivity: 0.7,
      response_delay: 0.5,
      voice_speed: 1.0,
      voice_temperature: 0.7
    }
  });
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    setIsLoading(true);
    try {
      const response = await axios.get('/api/config');
      // Ensure the response data has the correct structure
      const configData = response.data;
      if (configData && typeof configData === 'object') {
        setConfig({
          system_prompt: configData.system_prompt || '',
          conversation_flow: {
            greeting: configData.conversation_flow?.greeting || '',
            follow_up_questions: Array.isArray(configData.conversation_flow?.follow_up_questions) 
              ? configData.conversation_flow.follow_up_questions 
              : [],
            emergency_response: configData.conversation_flow?.emergency_response || '',
            uncooperative_probes: Array.isArray(configData.conversation_flow?.uncooperative_probes)
              ? configData.conversation_flow.uncooperative_probes
              : [],
            noise_responses: Array.isArray(configData.conversation_flow?.noise_responses)
              ? configData.conversation_flow.noise_responses
              : []
          },
          emergency_keywords: Array.isArray(configData.emergency_keywords) 
            ? configData.emergency_keywords 
            : [],
          retell_settings: {
            enable_backchannel: configData.retell_settings?.enable_backchannel ?? true,
            backchannel_frequency: configData.retell_settings?.backchannel_frequency ?? 0.8,
            enable_filler_words: configData.retell_settings?.enable_filler_words ?? true,
            filler_words: Array.isArray(configData.retell_settings?.filler_words)
              ? configData.retell_settings.filler_words
              : ['um', 'uh', 'you know'],
            interruption_sensitivity: configData.retell_settings?.interruption_sensitivity ?? 0.7,
            response_delay: configData.retell_settings?.response_delay ?? 0.5,
            voice_speed: configData.retell_settings?.voice_speed ?? 1.0,
            voice_temperature: configData.retell_settings?.voice_temperature ?? 0.7
          }
        });
      }
    } catch (error) {
      console.error('Error loading config:', error);
      toast.error('Failed to load configuration');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSaveConfig = async () => {
    setIsSaving(true);
    try {
      const response = await axios.post('/api/config', config);
      if (response.data.success) {
        toast.success('Configuration saved successfully');
      }
    } catch (error) {
      console.error('Error saving config:', error);
      toast.error('Failed to save configuration');
    } finally {
      setIsSaving(false);
    }
  };

  const handlePromptChange = (e) => {
    setConfig({
      ...config,
      system_prompt: e.target.value
    });
  };

  const handleConversationFlowChange = (field, value) => {
    setConfig({
      ...config,
      conversation_flow: {
        ...config.conversation_flow,
        [field]: value
      }
    });
  };

  const handleFollowUpQuestionChange = (index, value) => {
    const newQuestions = [...config.conversation_flow.follow_up_questions];
    newQuestions[index] = value;
    handleConversationFlowChange('follow_up_questions', newQuestions);
  };

  const addFollowUpQuestion = () => {
    const newQuestions = [...config.conversation_flow.follow_up_questions, ''];
    handleConversationFlowChange('follow_up_questions', newQuestions);
  };

  const removeFollowUpQuestion = (index) => {
    const newQuestions = config.conversation_flow.follow_up_questions.filter((_, i) => i !== index);
    handleConversationFlowChange('follow_up_questions', newQuestions);
  };

  const handleKeywordsChange = (e) => {
    const keywords = e.target.value.split(',').map(k => k.trim()).filter(k => k);
    setConfig({
      ...config,
      emergency_keywords: keywords
    });
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Agent Configuration</h1>
        <p className="text-gray-600">Configure the AI agent's behavior and conversation flow</p>
      </div>

      <div className="space-y-8">
        {/* System Prompt */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-4">
            <Settings className="h-5 w-5 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">System Prompt</h2>
          </div>
          <p className="text-gray-600 text-sm mb-4">
            Define the core instructions and personality for the AI agent
          </p>
          <textarea
            value={config.system_prompt}
            onChange={handlePromptChange}
            rows={6}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            placeholder="Enter the system prompt that defines how the agent should behave..."
          />
        </div>

        {/* Conversation Flow */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-4">
            <MessageSquare className="h-5 w-5 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Conversation Flow</h2>
          </div>

          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Initial Greeting
              </label>
              <input
                type="text"
                value={config.conversation_flow.greeting || ''}
                onChange={(e) => handleConversationFlowChange('greeting', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                placeholder="Hi {driver_name}, this is dispatch calling about load #{load_number}..."
              />
              <p className="text-xs text-gray-500 mt-1">
                Use {'{driver_name}'} and {'{load_number}'} as placeholders
              </p>
            </div>
            {/* Follow-up Questions */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Follow-up Questions
              </label>
              <div className="space-y-2">
                {Array.isArray(config.conversation_flow.follow_up_questions) && 
                 config.conversation_flow.follow_up_questions.map((question, index) => (
                  <div key={index} className="flex items-center space-x-2">
                    <input
                      type="text"
                      value={question || ''}
                      onChange={(e) => handleFollowUpQuestionChange(index, e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                      placeholder="Enter a follow-up question..."
                    />
                    <button
                      onClick={() => removeFollowUpQuestion(index)}
                      className="px-3 py-2 text-red-600 hover:text-red-800 transition-colors"
                    >
                      Remove
                    </button>
                  </div>
                ))}
                <button
                  onClick={addFollowUpQuestion}
                  className="text-primary-600 hover:text-primary-800 text-sm font-medium transition-colors"
                >
                  + Add Question
                </button>
              </div>
            </div>

            {/* Emergency Response */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Emergency Response Template
              </label>
              <textarea
                value={config.conversation_flow.emergency_response || ''}
                onChange={(e) => handleConversationFlowChange('emergency_response', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                placeholder="I understand this is an emergency. Let me get some quick details..."
                rows={6}
              />
            </div>
          </div>
        </div>

        {/* Emergency Keywords */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-4">
            <AlertTriangle className="h-5 w-5 text-red-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Emergency Keywords</h2>
          </div>
          <p className="text-gray-600 text-sm mb-4">
            Keywords that trigger emergency protocol (comma-separated)
          </p>
          <input
            type="text"
            value={Array.isArray(config.emergency_keywords) ? config.emergency_keywords.join(', ') : ''}
            onChange={handleKeywordsChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            placeholder="emergency, accident, breakdown, medical, help, blowout, pulling over..."
          />
          <div className="mt-2 flex flex-wrap gap-2">
            {Array.isArray(config.emergency_keywords) && config.emergency_keywords.map((keyword, index) => (
              <span
                key={index}
                className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800"
              >
                {keyword}
              </span>
            ))}
          </div>
        </div>

        {/* Retell AI Voice Settings */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center mb-4">
            <Settings className="h-5 w-5 text-blue-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Retell AI Voice Settings</h2>
          </div>
          <p className="text-gray-600 text-sm mb-6">
            Configure advanced voice settings for human-like conversation experience
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Backchannel Settings */}
            <div>
              <label className="flex items-center mb-2">
                <input
                  type="checkbox"
                  checked={config.retell_settings.enable_backchannel}
                  onChange={(e) => setConfig({
                    ...config,
                    retell_settings: {
                      ...config.retell_settings,
                      enable_backchannel: e.target.checked
                    }
                  })}
                  className="mr-2"
                />
                <span className="text-sm font-medium text-gray-700">Enable Backchannel</span>
              </label>
              <p className="text-xs text-gray-500 mb-2">Adds "mm-hmm", "yeah" responses while listening</p>
              <div>
                <label className="block text-xs text-gray-600 mb-1">Backchannel Frequency</label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={config.retell_settings.backchannel_frequency}
                  onChange={(e) => setConfig({
                    ...config,
                    retell_settings: {
                      ...config.retell_settings,
                      backchannel_frequency: parseFloat(e.target.value)
                    }
                  })}
                  className="w-full"
                />
                <span className="text-xs text-gray-500">{config.retell_settings.backchannel_frequency}</span>
              </div>
            </div>

            {/* Filler Words */}
            <div>
              <label className="flex items-center mb-2">
                <input
                  type="checkbox"
                  checked={config.retell_settings.enable_filler_words}
                  onChange={(e) => setConfig({
                    ...config,
                    retell_settings: {
                      ...config.retell_settings,
                      enable_filler_words: e.target.checked
                    }
                  })}
                  className="mr-2"
                />
                <span className="text-sm font-medium text-gray-700">Enable Filler Words</span>
              </label>
              <p className="text-xs text-gray-500 mb-2">Adds natural "um", "uh" pauses</p>
              <input
                type="text"
                value={Array.isArray(config.retell_settings.filler_words) ? config.retell_settings.filler_words.join(', ') : ''}
                onChange={(e) => setConfig({
                  ...config,
                  retell_settings: {
                    ...config.retell_settings,
                    filler_words: e.target.value.split(',').map(w => w.trim()).filter(w => w)
                  }
                })}
                className="w-full px-2 py-1 text-xs border border-gray-300 rounded"
                placeholder="um, uh, you know"
              />
            </div>

            {/* Interruption Sensitivity */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Interruption Sensitivity</label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={config.retell_settings.interruption_sensitivity}
                onChange={(e) => setConfig({
                  ...config,
                  retell_settings: {
                    ...config.retell_settings,
                    interruption_sensitivity: parseFloat(e.target.value)
                  }
                })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>Less Sensitive</span>
                <span>{config.retell_settings.interruption_sensitivity}</span>
                <span>More Sensitive</span>
              </div>
            </div>

            {/* Response Delay */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Response Delay (seconds)</label>
              <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={config.retell_settings.response_delay}
                onChange={(e) => setConfig({
                  ...config,
                  retell_settings: {
                    ...config.retell_settings,
                    response_delay: parseFloat(e.target.value)
                  }
                })}
                className="w-full"
              />
              <span className="text-xs text-gray-500">{config.retell_settings.response_delay}s</span>
            </div>

            {/* Voice Speed */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Voice Speed</label>
              <input
                type="range"
                min="0.5"
                max="2"
                step="0.1"
                value={config.retell_settings.voice_speed}
                onChange={(e) => setConfig({
                  ...config,
                  retell_settings: {
                    ...config.retell_settings,
                    voice_speed: parseFloat(e.target.value)
                  }
                })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>Slower</span>
                <span>{config.retell_settings.voice_speed}x</span>
                <span>Faster</span>
              </div>
            </div>

            {/* Voice Temperature */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Voice Temperature</label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={config.retell_settings.voice_temperature}
                onChange={(e) => setConfig({
                  ...config,
                  retell_settings: {
                    ...config.retell_settings,
                    voice_temperature: parseFloat(e.target.value)
                  }
                })}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>More Consistent</span>
                <span>{config.retell_settings.voice_temperature}</span>
                <span>More Varied</span>
              </div>
            </div>
          </div>
        </div>

        {/* Save Button */}
        <div className="flex justify-end space-x-4">
          <button
            onClick={loadConfig}
            className="flex items-center px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 transition-colors"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Reset
          </button>
          <button
            onClick={handleSaveConfig}
            disabled={isSaving}
            className="flex items-center px-6 py-2 bg-primary-600 text-white font-medium rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isSaving ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Saving...
              </>
            ) : (
              <>
                <Save className="h-4 w-4 mr-2" />
                Save Configuration
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AgentConfig;
