import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Dashboard from './components/Dashboard';
import AgentConfig from './components/AgentConfig';
import CallHistory from './components/CallHistory';
import Navigation from './components/Navigation';

function App() {
  const [currentView, setCurrentView] = useState('dashboard');

  return (
    <div className="min-h-screen bg-gray-50">
      <Toaster position="top-right" />
      
      <div className="flex">
        {/* Sidebar Navigation */}
        <Navigation currentView={currentView} setCurrentView={setCurrentView} />
        
        {/* Main Content */}
        <div className="flex-1 ml-64">
          <div className="p-8">
            {currentView === 'dashboard' && <Dashboard />}
            {currentView === 'config' && <AgentConfig />}
            {currentView === 'history' && <CallHistory />}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
