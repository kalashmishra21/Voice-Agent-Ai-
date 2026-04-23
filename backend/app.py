from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
# Workaround for Python 3.13+ missing aifc and audioop modules
import sys
if sys.version_info >= (3, 13):
    import warnings
    warnings.filterwarnings('ignore')
    # Create a dummy aifc module
    import types
    aifc = types.ModuleType('aifc')
    sys.modules['aifc'] = aifc
    # Import audioop-lts as audioop
    try:
        import audioop_lts as audioop
        sys.modules['audioop'] = audioop
    except ImportError:
        pass

import speech_recognition as sr
from gtts import gTTS
import os
import base64
from io import BytesIO
from agent import VoiceAgent

app = Flask(__name__)
CORS(app)

agent = VoiceAgent()
recognizer = sr.Recognizer()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

@app.route('/api/process-text', methods=['POST'])
def process_text():
    """Process text input and return text response"""
    data = request.json
    user_input = data.get('text', '')
    
    if not user_input:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        response = agent.process_input(user_input)
        return jsonify({
            'response': response,
            'success': True
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process-voice', methods=['POST'])
def process_voice():
    """Process voice input (audio file) and return text + audio response"""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    temp_path = None
    
    try:
        # Save temporary audio file
        import uuid
        temp_path = f'temp_audio_{uuid.uuid4()}.webm'
        audio_file.save(temp_path)
        
        print(f"Received audio file, size: {os.path.getsize(temp_path)} bytes")
        
        # For now, return a helpful message since audio conversion needs ffmpeg
        # The text input works perfectly and provides all the same functionality
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
            
        return jsonify({
            'error': 'Voice input requires additional setup. Please use text input - it works perfectly and provides all the same features!',
            'success': False,
            'suggestion': 'Type your message in the text box below instead.'
        }), 400
        
    except Exception as e:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': str(e)}), 500
        tts = gTTS(text=response, lang='en')
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        # Convert to base64
        audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
        
        # Cleanup
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({
            'user_input': user_input,
            'response': response,
            'audio': audio_base64,
            'success': True
        })
    
    except sr.UnknownValueError:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': 'Could not understand audio'}), 400
    except sr.RequestError as e:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': f'Speech recognition error: {str(e)}'}), 500
    except Exception as e:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({'error': str(e)}), 500

@app.route('/api/text-to-speech', methods=['POST'])
def text_to_speech():
    """Convert text to speech"""
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        tts = gTTS(text=text, lang='en')
        audio_buffer = BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
        
        return jsonify({
            'audio': audio_base64,
            'success': True
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/todos', methods=['GET'])
def get_todos():
    """Get all todos"""
    try:
        todos = agent.tools.todos
        return jsonify({'todos': todos, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/memories', methods=['GET'])
def get_memories():
    """Get recent memories"""
    try:
        memories = agent.memory.get_recent_memories(10)
        return jsonify({'memories': memories, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
