import React, { useState } from 'react';
import './TextInput.css';

function TextInput({ onSubmit, disabled }) {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim()) {
      onSubmit(text);
      setText('');
    }
  };

  return (
    <form className="text-input" onSubmit={handleSubmit}>
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Type your message here..."
        disabled={disabled}
      />
      <button type="submit" disabled={disabled || !text.trim()}>
        Send 📤
      </button>
    </form>
  );
}

export default TextInput;
