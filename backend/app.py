from flask import Flask, request, jsonify
from flask_cors import CORS
from gtts import gTTS
import base64
from io import BytesIO
from agent import VoiceAgent

app = Flask(__name__)
CORS(app)

agent = VoiceAgent()


# ------------------------------------------------------------------ #
#  Health                                                              #
# ------------------------------------------------------------------ #

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


# ------------------------------------------------------------------ #
#  Text processing                                                     #
# ------------------------------------------------------------------ #

@app.route('/api/process-text', methods=['POST'])
def process_text():
    """Process text input and return agent response"""
    data = request.get_json(silent=True) or {}
    user_input = (data.get('text') or '').strip()

    if not user_input:
        return jsonify({'error': 'No text provided'}), 400

    # Basic length guard against prompt injection / abuse
    if len(user_input) > 2000:
        return jsonify({'error': 'Input too long (max 2000 characters)'}), 400

    try:
        response = agent.process_input(user_input)
        return jsonify({'response': response, 'success': True})
    except Exception as e:
        app.logger.error(f"process_text error: {e}")
        return jsonify({'error': 'Failed to process request. Please try again.'}), 500


# ------------------------------------------------------------------ #
#  Text-to-speech                                                      #
# ------------------------------------------------------------------ #

@app.route('/api/text-to-speech', methods=['POST'])
def text_to_speech():
    """Convert text to speech and return base64 MP3"""
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        tts = gTTS(text=text, lang='en')
        buf = BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        audio_b64 = base64.b64encode(buf.read()).decode('utf-8')
        return jsonify({'audio': audio_b64, 'success': True})
    except Exception as e:
        app.logger.error(f"TTS error: {e}")
        return jsonify({'error': 'Text-to-speech failed. Please try again.'}), 500


# ------------------------------------------------------------------ #
#  Todos                                                               #
# ------------------------------------------------------------------ #

@app.route('/api/todos', methods=['GET'])
def get_todos():
    try:
        return jsonify({'todos': agent.tools.todos, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/todos/<int:todo_id>/complete', methods=['PATCH'])
def toggle_todo(todo_id):
    """Toggle completion status of a todo directly (from UI checkbox)"""
    try:
        data = request.get_json(silent=True) or {}
        completed = data.get('completed')
        if completed is None:
            return jsonify({'error': 'completed field required'}), 400
        result = agent.tools.update_todo(todo_id, completed=bool(completed))
        return jsonify({'message': result, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """Delete a todo directly (from UI delete button)"""
    try:
        result = agent.tools.delete_todo(todo_id)
        return jsonify({'message': result, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------------------------------------------------------ #
#  Memories                                                            #
# ------------------------------------------------------------------ #

@app.route('/api/memories', methods=['GET'])
def get_memories():
    try:
        memories = agent.memory.get_recent_memories(10)
        return jsonify({'memories': memories, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
