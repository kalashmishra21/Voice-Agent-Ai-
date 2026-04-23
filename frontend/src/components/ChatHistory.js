import React, { useEffect, useRef } from 'react';
import './ChatHistory.css';

function ChatHistory({ history }) {
  const endOfMessagesRef = useRef(null);

  useEffect(() => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [history]);

  return (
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
            <div className="message-content">
              {message.text}
            </div>
          </div>
        ))
      )}
      <div ref={endOfMessagesRef} />
    </div>
  );
}

export default ChatHistory;
