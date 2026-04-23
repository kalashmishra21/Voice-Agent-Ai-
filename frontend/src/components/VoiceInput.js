import React, { useState, useRef, useEffect } from 'react';
import './VoiceInput.css';

function VoiceInput({ onSubmit, disabled }) {
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const recognitionRef = useRef(null);

  useEffect(() => {
    // Check if browser supports Web Speech API
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      recognitionRef.current.lang = 'en-US';

      recognitionRef.current.onresult = (event) => {
        const text = event.results[0][0].transcript;
        setTranscript(text);
        setIsRecording(false);
        // Submit the text directly (no audio file needed!)
        onSubmit(text);
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsRecording(false);
        alert(`Voice recognition error: ${event.error}. Please try again or use text input.`);
      };

      recognitionRef.current.onend = () => {
        setIsRecording(false);
      };
    }
  }, [onSubmit]);

  const startRecording = () => {
    if (!recognitionRef.current) {
      alert('Voice recognition is not supported in your browser. Please use text input instead.');
      return;
    }

    try {
      setTranscript('');
      recognitionRef.current.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting recognition:', error);
      alert('Could not start voice recognition. Please try again.');
    }
  };

  const stopRecording = () => {
    if (recognitionRef.current && isRecording) {
      recognitionRef.current.stop();
      setIsRecording(false);
    }
  };

  return (
    <div className="voice-input">
      <button
        className={`voice-button ${isRecording ? 'recording' : ''}`}
        onClick={isRecording ? stopRecording : startRecording}
        disabled={disabled}
      >
        {isRecording ? (
          <>
            <span className="pulse"></span>
            🎙️ Listening...
          </>
        ) : (
          <>
            🎤 Start Voice Input
          </>
        )}
      </button>
      {isRecording && <p className="recording-hint">Speak now... (will auto-stop)</p>}
      {transcript && <p className="transcript-hint">Heard: "{transcript}"</p>}
    </div>
  );
}

export default VoiceInput;
