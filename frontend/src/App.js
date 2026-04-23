import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './App.css';
import VoiceInput from './components/VoiceInput';
import TextInput from './components/TextInput';
import TodoList from './components/TodoList';
import MemoryPanel from './components/MemoryPanel';
import ChatHistory from './components/ChatHistory';

const API_BASE_URL = 'http://localhost:5000/api';

function App() {
  const [todos, setTodos] = useState([]);
  const [memories, setMemories] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [activeTab, setActiveTab] = useState('chat');

  useEffect(() => {
    fetchTodos();
    fetchMemories();
  }, []);

  const fetchTodos = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/todos`);
      if (response.data.success) {
        setTodos(response.data.todos);
      }
    } catch (error) {
      console.error('Error fetching todos:', error);
    }
  };

  const fetchMemories = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/memories`);
      if (response.data.success) {
        setMemories(response.data.memories);
      }
    } catch (error) {
      console.error('Error fetching memories:', error);
    }
  };

  const handleTextSubmit = async (text) => {
    if (!text.trim()) return;

    setIsProcessing(true);
    
    // Add user message to chat
    setChatHistory(prev => [...prev, { type: 'user', text }]);

    try {
      const response = await axios.post(`${API_BASE_URL}/process-text`, { text });
      
      if (response.data.success) {
        // Add agent response to chat
        setChatHistory(prev => [...prev, { type: 'agent', text: response.data.response }]);
        
        // Refresh todos and memories
        await fetchTodos();
        await fetchMemories();
        
        // Convert response to speech
        const ttsResponse = await axios.post(`${API_BASE_URL}/text-to-speech`, {
          text: response.data.response
        });
        
        if (ttsResponse.data.success) {
          playAudio(ttsResponse.data.audio);
        }
      }
    } catch (error) {
      console.error('Error processing text:', error);
      setChatHistory(prev => [...prev, { 
        type: 'error', 
        text: 'Sorry, there was an error processing your request.' 
      }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleVoiceSubmit = async (text) => {
    // Voice input now sends text directly (using Web Speech API)
    if (!text || !text.trim()) return;
    
    setIsProcessing(true);
    
    // Add user message to chat
    setChatHistory(prev => [...prev, { type: 'user', text }]);

    try {
      const response = await axios.post(`${API_BASE_URL}/process-text`, { text });
      
      if (response.data.success) {
        // Add agent response to chat
        setChatHistory(prev => [...prev, { type: 'agent', text: response.data.response }]);
        
        // Refresh todos and memories
        await fetchTodos();
        await fetchMemories();
        
        // Convert response to speech
        const ttsResponse = await axios.post(`${API_BASE_URL}/text-to-speech`, {
          text: response.data.response
        });
        
        if (ttsResponse.data.success) {
          playAudio(ttsResponse.data.audio);
        }
      }
    } catch (error) {
      console.error('Error processing voice text:', error);
      setChatHistory(prev => [...prev, { 
        type: 'error', 
        text: 'Sorry, there was an error processing your request.' 
      }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const playAudio = (base64Audio) => {
    const audio = new Audio(`data:audio/mp3;base64,${base64Audio}`);
    audio.play();
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🎤 Voice AI Agent</h1>
        <p>Manage your todos with voice commands and AI memory</p>
      </header>

      <div className="container">
        <div className="main-panel">
          <div className="tabs">
            <button 
              className={activeTab === 'chat' ? 'active' : ''} 
              onClick={() => setActiveTab('chat')}
            >
              💬 Chat
            </button>
            <button 
              className={activeTab === 'todos' ? 'active' : ''} 
              onClick={() => setActiveTab('todos')}
            >
              ✓ Todos
            </button>
            <button 
              className={activeTab === 'memory' ? 'active' : ''} 
              onClick={() => setActiveTab('memory')}
            >
              🧠 Memory
            </button>
          </div>

          <div className="tab-content">
            {activeTab === 'chat' && (
              <div className="chat-container">
                <ChatHistory history={chatHistory} />
                
                <div className="input-section">
                  <TextInput onSubmit={handleTextSubmit} disabled={isProcessing} />
                  <div className="divider">OR</div>
                  <VoiceInput onSubmit={handleVoiceSubmit} disabled={isProcessing} />
                  
                  {isProcessing && (
                    <div className="processing-indicator">
                      <div className="spinner"></div>
                      <span>Processing...</span>
                    </div>
                  )}
                </div>
              </div>
            )}

            {activeTab === 'todos' && (
              <TodoList todos={todos} onRefresh={fetchTodos} />
            )}

            {activeTab === 'memory' && (
              <MemoryPanel memories={memories} onRefresh={fetchMemories} />
            )}
          </div>
        </div>

        <div className="info-panel">
          <div className="info-card">
            <h3>💡 Try saying:</h3>
            <ul>
              <li>"Add a task to buy groceries"</li>
              <li>"Show me all my todos"</li>
              <li>"Mark task 1 as complete"</li>
              <li>"Delete task 2"</li>
              <li>"What did I tell you earlier?"</li>
            </ul>
          </div>

          <div className="info-card">
            <h3>📊 Stats</h3>
            <div className="stats">
              <div className="stat">
                <span className="stat-value">{todos.length}</span>
                <span className="stat-label">Total Todos</span>
              </div>
              <div className="stat">
                <span className="stat-value">{todos.filter(t => t.completed).length}</span>
                <span className="stat-label">Completed</span>
              </div>
              <div className="stat">
                <span className="stat-value">{memories.length}</span>
                <span className="stat-label">Memories</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
