import React from 'react';
import './MemoryPanel.css';

function MemoryPanel({ memories, onRefresh }) {
  const formatDate = (isoString) => {
    const date = new Date(isoString);
    return date.toLocaleString();
  };

  return (
    <div className="memory-panel">
      <div className="memory-header">
        <h2>🧠 Agent Memory</h2>
        <button onClick={onRefresh} className="refresh-btn">🔄 Refresh</button>
      </div>
      
      {memories.length === 0 ? (
        <div className="empty-state">
          <p>No memories stored yet. Start chatting with the agent!</p>
        </div>
      ) : (
        <div className="memories">
          {memories.slice().reverse().map((memory) => (
            <div key={memory.id} className="memory-item">
              <div className="memory-importance">
                <span className={`importance-badge ${memory.importance}`}>
                  {memory.importance}
                </span>
              </div>
              <div className="memory-content">
                <div className="memory-user">
                  <strong>You:</strong> {memory.user_input}
                </div>
                <div className="memory-agent">
                  <strong>Agent:</strong> {memory.agent_response}
                </div>
                <div className="memory-time">
                  {formatDate(memory.timestamp)}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default MemoryPanel;
