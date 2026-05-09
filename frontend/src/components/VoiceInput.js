import React, { useState, useRef, useEffect } from 'react';
import './VoiceInput.css';

function VoiceInput({ onSubmit, disabled }) {
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState('');
  const recognitionRef = useRef(null);
  const supported = 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window;

  useEffect(() => {
    if (!supported) return;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
      const text = event.results[0][0].transcript;
      setTranscript(text);
      setIsRecording(false);
      setError('');
      onSubmit(text);
    };

    recognition.onerror = (event) => {
      setIsRecording(false);
      const messages = {
        'not-allowed': 'Microphone access denied. Please allow microphone permissions.',
        'no-speech': 'No speech detected. Please try again.',
        'network': 'Network error. Check your connection.',
      };
      setError(messages[event.error] || `Voice error: ${event.error}. Try again or use text input.`);
    };

    recognition.onend = () => setIsRecording(false);

    recognitionRef.current = recognition;
  }, [onSubmit, supported]);

  const startRecording = () => {
    if (!recognitionRef.current) return;
    setTranscript('');
    setError('');
    try {
      recognitionRef.current.start();
      setIsRecording(true);
    } catch (e) {
      setError('Could not start voice recognition. Please try again.');
    }
  };

  const stopRecording = () => {
    if (recognitionRef.current && isRecording) {
      recognitionRef.current.stop();
      setIsRecording(false);
    }
  };

  if (!supported) {
    return (
      <div className="voice-input">
        <p className="voice-unsupported">
          🚫 Voice input is not supported in this browser. Please use Chrome or Edge.
        </p>
      </div>
    );
  }

  return (
    <div className="voice-input">
      <button
        className={`voice-button ${isRecording ? 'recording' : ''}`}
        onClick={isRecording ? stopRecording : startRecording}
        disabled={disabled}
        aria-label={isRecording ? 'Stop recording' : 'Start voice input'}
      >
        {isRecording ? (
          <><span className="pulse"></span>🎙️ Listening… (click to stop)</>
        ) : (
          <>🎤 Start Voice Input</>
        )}
      </button>

      {isRecording && (
        <p className="recording-hint">Speak now — will auto-stop when you pause.</p>
      )}
      {transcript && !isRecording && (
        <p className="transcript-hint">✅ Heard: "{transcript}"</p>
      )}
      {error && (
        <p className="voice-error" role="alert">{error}</p>
      )}
    </div>
  );
}

export default VoiceInput;
