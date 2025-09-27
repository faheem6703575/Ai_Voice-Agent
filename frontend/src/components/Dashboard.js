import React, { useState } from 'react';
import { Phone, User, Package, Play, AlertCircle, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const Dashboard = () => {
  const [callData, setCallData] = useState({
    driver_name: '',
    phone_number: '',
    load_number: ''
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleInputChange = (e) => {
    setCallData({
      ...callData,
      [e.target.name]: e.target.value
    });
  };

  const handleTriggerCall = async (e) => {
    e.preventDefault();
    
    if (!callData.driver_name || !callData.phone_number || !callData.load_number) {
      toast.error('Please fill in all fields');
      return;
    }

    setIsLoading(true);
    
    try {
      const response = await axios.post('/api/calls/trigger', callData);
      
      if (response.data.success) {
        toast.success(`Call initiated to ${callData.driver_name}`);
        setCallData({ driver_name: '', phone_number: '', load_number: '' });
      } else {
        toast.error('Failed to initiate call');
      }
    } catch (error) {
      console.error('Error triggering call:', error);
      toast.error(error.response?.data?.detail || 'Failed to initiate call');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">AI Voice Agent Dashboard</h1>
        <p className="text-gray-600">Configure and trigger calls to drivers for logistics updates</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <CheckCircle className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Successful Calls</p>
              <p className="text-2xl font-bold text-gray-900">24</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <AlertCircle className="h-6 w-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Emergency Calls</p>
              <p className="text-2xl font-bold text-gray-900">3</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Phone className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Calls</p>
              <p className="text-2xl font-bold text-gray-900">27</p>
            </div>
          </div>
        </div>
      </div>

      {/* Call Trigger Form */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">Trigger New Call</h2>
        
        <form onSubmit={handleTriggerCall} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label htmlFor="driver_name" className="block text-sm font-medium text-gray-700 mb-2">
                <User className="inline h-4 w-4 mr-2" />
                Driver Name
              </label>
              <input
                type="text"
                id="driver_name"
                name="driver_name"
                value={callData.driver_name}
                onChange={handleInputChange}
                placeholder="e.g., Mike Johnson"
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>

            <div>
              <label htmlFor="phone_number" className="block text-sm font-medium text-gray-700 mb-2">
                <Phone className="inline h-4 w-4 mr-2" />
                Phone Number
              </label>
              <input
                type="tel"
                id="phone_number"
                name="phone_number"
                value={callData.phone_number}
                onChange={handleInputChange}
                placeholder="e.g., +1234567890"
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </div>

          <div>
            <label htmlFor="load_number" className="block text-sm font-medium text-gray-700 mb-2">
              <Package className="inline h-4 w-4 mr-2" />
              Load Number
            </label>
            <input
              type="text"
              id="load_number"
              name="load_number"
              value={callData.load_number}
              onChange={handleInputChange}
              placeholder="e.g., #7891-B"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full md:w-auto flex items-center justify-center px-6 py-3 bg-primary-600 text-white font-medium rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {isLoading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Initiating Call...
              </>
            ) : (
              <>
                <Play className="h-4 w-4 mr-2" />
                Start Test Call
              </>
            )}
          </button>
        </form>
      </div>

      {/* Scenarios Information */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-3">Scenario 1: Driver Check-in</h3>
          <p className="text-blue-800 text-sm mb-3">
            The agent will ask for status updates and dynamically adapt based on responses.
          </p>
          <ul className="text-blue-700 text-sm space-y-1">
            <li>• Current location</li>
            <li>• Estimated arrival time</li>
            <li>• Delivery status</li>
            <li>• Any delays or issues</li>
          </ul>
        </div>

        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-red-900 mb-3">Scenario 2: Emergency Protocol</h3>
          <p className="text-red-800 text-sm mb-3">
            If an emergency is detected, the agent will gather critical information and escalate.
          </p>
          <ul className="text-red-700 text-sm space-y-1">
            <li>• Emergency type identification</li>
            <li>• Exact location gathering</li>
            <li>• Quick information collection</li>
            <li>• Automatic escalation flagging</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
