import React, { useState, useEffect, useCallback } from 'react';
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
  const [todosLoading, setTodosLoading] = useState(true);
  const [memoriesLoading, setMemoriesLoading] = useState(true);

  const fetchTodos = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/todos`);
      if (response.data.success) setTodos(response.data.todos);
    } catch (error) {
      console.error('Error fetching todos:', error);
    } finally {
      setTodosLoading(false);
    }
  }, []);

  const fetchMemories = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/memories`);
      if (response.data.success) setMemories(response.data.memories);
    } catch (error) {
      console.error('Error fetching memories:', error);
    } finally {
      setMemoriesLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTodos();
    fetchMemories();
  }, [fetchTodos, fetchMemories]);

  const playAudio = (base64Audio) => {
    const audio = new Audio(`data:audio/mp3;base64,${base64Audio}`);
    audio.play().catch(console.error);
  };

  // Single shared handler for both text and voice input
  const handleSubmit = async (text) => {
    if (!text || !text.trim()) return;
    setIsProcessing(true);

    const timestamp = new Date().toISOString();
    setChatHistory(prev => [...prev, { type: 'user', text, timestamp }]);

    try {
      const response = await axios.post(`${API_BASE_URL}/process-text`, { text });

      if (response.data.success) {
        const agentTimestamp = new Date().toISOString();
        setChatHistory(prev => [...prev, {
          type: 'agent',
          text: response.data.response,
          timestamp: agentTimestamp
        }]);

        await Promise.all([fetchTodos(), fetchMemories()]);

        // TTS — non-blocking, failure is silent
        axios.post(`${API_BASE_URL}/text-to-speech`, { text: response.data.response })
          .then(ttsRes => { if (ttsRes.data.success) playAudio(ttsRes.data.audio); })
          .catch(() => {});
      }
    } catch (error) {
      console.error('Error processing input:', error);
      setChatHistory(prev => [...prev, {
        type: 'error',
        text: error.response?.data?.error || 'Sorry, there was an error processing your request.',
        timestamp: new Date().toISOString()
      }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleClearChat = () => setChatHistory([]);

  const handleToggleTodo = async (todoId, completed) => {
    try {
      await axios.patch(`${API_BASE_URL}/todos/${todoId}/complete`, { completed });
      await fetchTodos();
    } catch (error) {
      console.error('Error toggling todo:', error);
    }
  };

  const handleDeleteTodo = async (todoId) => {
    try {
      await axios.delete(`${API_BASE_URL}/todos/${todoId}`);
      await fetchTodos();
    } catch (error) {
      console.error('Error deleting todo:', error);
    }
  };

  const pendingCount = todos.filter(t => !t.completed).length;
  const completedCount = todos.filter(t => t.completed).length;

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
              ✓ Todos {pendingCount > 0 && <span className="badge">{pendingCount}</span>}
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
                <ChatHistory history={chatHistory} onClear={handleClearChat} />

                <div className="input-section">
                  <TextInput onSubmit={handleSubmit} disabled={isProcessing} />
                  <div className="divider">OR</div>
                  <VoiceInput onSubmit={handleSubmit} disabled={isProcessing} />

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
              <TodoList
                todos={todos}
                loading={todosLoading}
                onRefresh={fetchTodos}
                onToggle={handleToggleTodo}
                onDelete={handleDeleteTodo}
              />
            )}

            {activeTab === 'memory' && (
              <MemoryPanel
                memories={memories}
                loading={memoriesLoading}
                onRefresh={fetchMemories}
              />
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
              <li>"Add urgent task: call the doctor"</li>
            </ul>
          </div>

          <div className="info-card">
            <h3>📊 Stats</h3>
            <div className="stats">
              <div className="stat">
                <span className="stat-value">{todos.length}</span>
                <span className="stat-label">Total</span>
              </div>
              <div className="stat stat-pending">
                <span className="stat-value">{pendingCount}</span>
                <span className="stat-label">Pending</span>
              </div>
              <div className="stat stat-done">
                <span className="stat-value">{completedCount}</span>
                <span className="stat-label">Done</span>
              </div>
              <div className="stat stat-memory">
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
