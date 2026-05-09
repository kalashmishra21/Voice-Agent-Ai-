import React from 'react';
import './MemoryPanel.css';

function SkeletonItem() {
  return (
    <div className="memory-skeleton">
      <div className="skeleton-box skeleton-badge" />
      <div className="skeleton-lines">
        <div className="skeleton-box skeleton-line-long" />
        <div className="skeleton-box skeleton-line-short" />
        <div className="skeleton-box skeleton-line-xs" />
      </div>
    </div>
  );
}

function MemoryPanel({ memories, loading, onRefresh }) {
  const formatDate = (isoString) => {
    if (!isoString) return '';
    return new Date(isoString).toLocaleString();
  };

  return (
    <div className="memory-panel">
      <div className="memory-header">
        <h2>🧠 Agent Memory</h2>
        <button onClick={onRefresh} className="refresh-btn" aria-label="Refresh memories">
          🔄 Refresh
        </button>
      </div>

      {loading ? (
        <div className="memories">
          {[1, 2, 3].map(i => <SkeletonItem key={i} />)}
        </div>
      ) : memories.length === 0 ? (
        <div className="empty-state">
          <p>No memories stored yet. Start chatting with the agent!</p>
        </div>
      ) : (
        <div className="memories">
          {memories.slice().reverse().map((memory) => (
            <div key={memory.id} className={`memory-item importance-${memory.importance}`}>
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
                <div className="memory-time">{formatDate(memory.timestamp)}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default MemoryPanel;
