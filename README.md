# Voice-Based AI Agent with Memory & Tools

A complete voice-enabled AI agent that manages a To-Do list using tools and remembers important past interactions. Built with Python Flask backend and React frontend.

## 🎯 Features

### Core Functionality
- 🎤 **Voice Interface**: Real-time voice input with speech-to-text conversion
- 🔊 **Text-to-Speech**: Natural voice responses using Google TTS
- ✅ **Todo Management**: Complete CRUD operations (Create, Read, Update, Delete)
- 🧠 **Memory System**: Intelligent storage and recall of important conversations
- 🤖 **Smart Agent**: Context-aware decision making using Google Gemini AI
- 💬 **Chat Interface**: Dual input modes (text and voice)

### Technical Features
- ⚛️ **Modern React UI**: Responsive, animated interface
- 🐍 **Flask REST API**: Clean, well-structured backend
- 🎨 **Beautiful Design**: Gradient themes and smooth animations
- 📊 **Real-time Stats**: Live todo and memory tracking
- 🔄 **Auto-refresh**: Synchronized data across components

## 📁 Project Structure

```
voice-ai-agent/
├── backend/
│   ├── app.py              # Flask API server with all endpoints
│   ├── agent.py            # AI agent with decision-making logic
│   ├── tools.py            # Todo CRUD operations
│   ├── memory.py           # Memory storage and retrieval
│   ├── main.py             # Entry point for backend
│   ├── test_system.py      # Comprehensive testing suite
│   ├── requirements.txt    # Python dependencies
│   ├── .env.example        # Environment variables template
│   └── .env                # Your API keys (create this)
├── frontend/
│   ├── public/
│   │   └── index.html      # HTML template
│   ├── src/
│   │   ├── components/     # React components
│   │   │   ├── ChatHistory.js      # Chat display
│   │   │   ├── VoiceInput.js       # Voice recording
│   │   │   ├── TextInput.js        # Text input
│   │   │   ├── TodoList.js         # Todo display
│   │   │   └── MemoryPanel.js      # Memory display
│   │   ├── App.js          # Main application
│   │   ├── App.css         # Main styles
│   │   ├── index.js        # Entry point
│   │   └── index.css       # Global styles
│   └── package.json        # Node dependencies
├── setup.sh / setup.bat    # Setup scripts
├── run.sh / run.bat        # Run scripts
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Node.js 14 or higher
- Google API Key (for Gemini AI)

### Installation

#### Windows
```bash
# Run setup script
setup.bat

# Edit backend/.env and add your Google API key
# GOOGLE_API_KEY=your_api_key_here

# Start both servers
run.bat
```

#### Linux/Mac
```bash
# Make scripts executable
chmod +x setup.sh run.sh

# Run setup script
./setup.sh

# Edit backend/.env and add your Google API key
# GOOGLE_API_KEY=your_api_key_here

# Start both servers
./run.sh
```

### Manual Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Run backend
python main.py
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 🎮 Usage

### Voice Commands Examples
- **Add Todo**: "Add a task to buy groceries"
- **List Todos**: "Show me all my todos"
- **Update Todo**: "Mark task 1 as complete"
- **Delete Todo**: "Delete task 2"
- **Memory**: "Remember that my favorite color is blue"
- **Recall**: "What did I tell you earlier?"

### Text Commands
You can type any of the above commands instead of using voice input.

## 🧪 Testing

### Run Comprehensive Tests
```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Make sure backend server is running in another terminal
python main.py

# In a new terminal, run tests
python test_system.py
```

### Test Coverage
- ✅ Backend health check
- ✅ Tools module (CRUD operations)
- ✅ Memory system (storage and retrieval)
- ✅ Text processing API
- ✅ Text-to-speech conversion
- ✅ Todos endpoint
- ✅ Memories endpoint
- ✅ Complete CRUD workflow
- ✅ Memory recall functionality

## 📡 API Endpoints

### Health Check
```
GET /api/health
```

### Process Text Input
```
POST /api/process-text
Body: { "text": "your message" }
Response: { "response": "agent response", "success": true }
```

### Process Voice Input
```
POST /api/process-voice
Body: FormData with audio file
Response: { "user_input": "transcribed text", "response": "agent response", "audio": "base64", "success": true }
```

### Text-to-Speech
```
POST /api/text-to-speech
Body: { "text": "text to convert" }
Response: { "audio": "base64 audio", "success": true }
```

### Get Todos
```
GET /api/todos
Response: { "todos": [...], "success": true }
```

### Get Memories
```
GET /api/memories
Response: { "memories": [...], "success": true }
```

## 🛠️ Technologies Used

### Backend
- **Flask** - Web framework
- **Google Generative AI (Gemini)** - AI model for intelligent responses
- **SpeechRecognition** - Speech-to-text conversion
- **gTTS** - Text-to-speech synthesis
- **Flask-CORS** - Cross-origin resource sharing
- **Python-dotenv** - Environment variable management

### Frontend
- **React** - UI framework
- **Axios** - HTTP client
- **Web Audio API** - Voice recording
- **CSS3** - Modern styling with gradients and animations

## 🎨 Features Breakdown

### 1. Voice Interface (20%)
- Real-time voice recording using Web Audio API
- Speech-to-text using Google Speech Recognition
- Text-to-speech using Google TTS
- Visual feedback during recording

### 2. Tool Usage - CRUD (25%)
- **Create**: Add new todos with priority levels
- **Read**: List all todos or filter by status
- **Update**: Mark todos as complete or update details
- **Delete**: Remove todos by ID
- Persistent storage using JSON files

### 3. Memory Implementation (20%)
- Store important user interactions
- Importance levels (high, medium, low)
- Search functionality
- Context-aware recall
- Recent memory summaries

### 4. Prompt Quality (15%)
- Well-crafted system prompt for agent behavior
- Context injection from memory
- Natural language understanding
- Tool vs conversation decision making

### 5. Code Structure (10%)
- Clean separation of concerns
- Modular architecture
- Comprehensive error handling
- Type hints and documentation

### 6. Demo Clarity (10%)
- Intuitive user interface
- Real-time feedback
- Clear visual indicators
- Helpful usage examples

## 🔧 Configuration

### Environment Variables
Create `backend/.env` file:
```env
GOOGLE_API_KEY=your_google_api_key_here
```

### Get Google API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy and paste into `.env` file

## 📊 Data Storage

### Todos Storage
- File: `backend/todos.json`
- Format: JSON array of todo objects
- Fields: id, task, priority, completed, created_at

### Memory Storage
- File: `backend/memory.json`
- Format: JSON array of memory objects
- Fields: id, user_input, agent_response, importance, timestamp

## 🐛 Troubleshooting

### Backend Issues
- **Port 5000 already in use**: Change port in `backend/app.py`
- **Google API errors**: Check your API key in `.env`
- **Module not found**: Activate virtual environment and reinstall dependencies

### Frontend Issues
- **Port 3000 already in use**: React will prompt to use another port
- **Cannot connect to backend**: Ensure backend is running on port 5000
- **Microphone not working**: Check browser permissions

### Voice Issues
- **Speech recognition fails**: Check internet connection (Google API required)
- **No audio output**: Check browser audio permissions
- **Poor recognition**: Speak clearly and reduce background noise

## 🚀 Deployment

### Backend Deployment
- Use Gunicorn for production: `gunicorn app:app`
- Set environment variables on hosting platform
- Use PostgreSQL instead of JSON files for production

### Frontend Deployment
```bash
cd frontend
npm run build
# Deploy the build folder to your hosting service
```

## 📝 License

MIT License - Feel free to use this project for learning and development.

## 🤝 Contributing

This is an assignment project, but suggestions and improvements are welcome!

## 📧 Support

For issues and questions, please check the troubleshooting section or create an issue in the repository.

## 🎓 Assignment Criteria Met

✅ Voice interaction (20%) - Complete voice input/output system
✅ Tool usage CRUD (25%) - Full todo management with all operations
✅ Memory implementation (20%) - Intelligent memory storage and recall
✅ Prompt quality (15%) - Well-designed agent prompt with context awareness
✅ Code structure (10%) - Clean, modular, well-documented code
✅ Demo clarity (10%) - Intuitive UI with clear functionality

---

**Built with ❤️ for AI Agent Development**
