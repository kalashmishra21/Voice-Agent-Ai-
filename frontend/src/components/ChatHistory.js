import React, { useEffect, useRef } from 'react';
import './ChatHistory.css';

function formatTime(isoString) {
  if (!isoString) return '';
  const d = new Date(isoString);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function ChatHistory({ history, onClear }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [history]);

  return (
    <div className="chat-history-wrapper">
      {history.length > 0 && (
        <div className="chat-toolbar">
          <button className="clear-btn" onClick={onClear} title="Clear chat">
            🗑️ Clear chat
          </button>
        </div>
      )}

      <div className="chat-history">
        {history.length === 0 ? (
          <div className="welcome-message">
            <h2>👋 Welcome to Voice AI Agent!</h2>
            <p>Start by typing a message or using voice input below.</p>
            <p>I can help you manage your todos and remember important conversations.</p>
          </div>
        ) : (
          history.map((message, index) => (
            <div key={index} className={`message ${message.type}`}>
              <div className="message-avatar">
                {message.type === 'user' ? '👤' : message.type === 'agent' ? '🤖' : '⚠️'}
              </div>
              <div className="message-bubble">
                <div className="message-content">{message.text}</div>
                {message.timestamp && (
                  <div className="message-time">{formatTime(message.timestamp)}</div>
                )}
              </div>
            </div>
          ))
        )}
        <div ref={endRef} />
      </div>
    </div>
  );
}

export default ChatHistory;
