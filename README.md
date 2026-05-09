# 🎤 Voice AI Agent

A full-stack, voice-enabled AI assistant that manages your to-do list and remembers important conversations — built with **Python Flask**, **Google Gemini 1.5 Flash**, and **React**.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://reactjs.org)
[![Gemini](https://img.shields.io/badge/Gemini-1.5%20Flash-orange?logo=google)](https://aistudio.google.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## ✨ Features

| Category | Details |
|---|---|
| 🎤 Voice Input | Browser-native Web Speech API — no extra setup |
| 🔊 Voice Output | Google TTS converts every agent reply to audio |
| ✅ Todo Management | Full CRUD — add, list, complete, delete via voice or text |
| 🧠 Memory System | Stores important interactions with importance levels; auto-prunes at 100 entries |
| 🤖 Smart Agent | Gemini native **function calling** — no brittle keyword matching |
| 🔄 API Key Rotation | Automatically rotates across multiple Gemini keys on rate-limit |
| 💬 Chat Interface | Timestamped messages, clear-chat button, smooth animations |
| 📊 Live Stats | Real-time pending / completed / memory counters |
| 🖱️ Interactive Todos | Click to complete or delete directly from the UI |
| 🔒 Thread-safe Storage | File locking prevents JSON corruption under concurrent requests |

---

## 📁 Project Structure

```
Voice-Agent-Ai/
├── backend/
│   ├── app.py              # Flask REST API (all endpoints)
│   ├── agent.py            # Gemini agent with native function calling
│   ├── tools.py            # Todo CRUD with thread-safe JSON storage
│   ├── memory.py           # Memory storage, search, pruning
│   ├── main.py             # Server entry point
│   ├── test_system.py      # Full test suite
│   ├── requirements.txt    # Python dependencies
│   ├── .env.example        # Environment variable template
│   └── .env                # Your API keys (never commit this)
├── frontend/
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── components/
│       │   ├── ChatHistory.js / .css   # Chat display with timestamps
│       │   ├── VoiceInput.js / .css    # Voice recording + inline errors
│       │   ├── TextInput.js / .css     # Text input form
│       │   ├── TodoList.js / .css      # Interactive todo list + skeletons
│       │   └── MemoryPanel.js / .css   # Memory viewer + skeletons
│       ├── App.js           # Root component
│       ├── App.css          # Layout & theme
│       ├── index.js         # React entry point
│       └── index.css        # Global styles + scrollbar
├── setup.bat               # One-click Windows setup
├── run.bat                 # One-click Windows start
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- Python **3.8+**
- Node.js **14+**
- A [Google Gemini API key](https://aistudio.google.com/app/apikey) (free tier works)

---

### Windows (one-click)

```bat
:: 1. Run setup (creates venv, installs deps)
setup.bat

:: 2. Add your API key
notepad backend\.env

:: 3. Start both servers
run.bat
```

---

### Manual Setup

#### Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set GOOGLE_API_KEYS=your_key_here

# Start server
python main.py
```

#### Frontend

```bash
cd frontend
npm install
npm start
```

Open **http://localhost:3000** in your browser.

---

## 🎮 Usage Examples

| Voice / Text Command | What happens |
|---|---|
| "Add a task to buy groceries" | Creates a medium-priority todo |
| "Add urgent task: call the doctor" | Creates a high-priority todo |
| "Show me all my todos" | Lists every todo |
| "Show pending tasks" | Lists only incomplete todos |
| "Mark task 3 as complete" | Marks todo #3 done |
| "Delete task 2" | Removes todo #2 |
| "Remember that I prefer dark mode" | Stores a high-importance memory |
| "What did I tell you earlier?" | Agent recalls recent context |

You can also **click the checkbox** on any todo to toggle it, or hover and click 🗑️ to delete it directly.

---

## 📡 API Reference

### Health
```
GET  /api/health
```

### Chat
```
POST /api/process-text
Body: { "text": "your message" }
Response: { "response": "...", "success": true }
```

### Text-to-Speech
```
POST /api/text-to-speech
Body: { "text": "text to speak" }
Response: { "audio": "<base64 mp3>", "success": true }
```

### Todos
```
GET    /api/todos
PATCH  /api/todos/<id>/complete   Body: { "completed": true }
DELETE /api/todos/<id>
```

### Memories
```
GET /api/memories
```

---

## 🧪 Running Tests

```bash
# Terminal 1 — start the backend
cd backend
venv\Scripts\activate
python main.py

# Terminal 2 — run the test suite
cd backend
python test_system.py
```

Tests cover: health check, todo CRUD, ID uniqueness, toggle/delete via REST, memory storage, text processing validation, TTS, and input guards.

---

## 🛠️ Tech Stack

### Backend
| Library | Purpose |
|---|---|
| Flask 3 | REST API framework |
| google-generativeai 0.8 | Gemini 1.5 Flash with native function calling |
| gTTS | Text-to-speech synthesis |
| python-dotenv | Environment variable management |

### Frontend
| Library | Purpose |
|---|---|
| React 18 | UI framework |
| Axios | HTTP client |
| Web Speech API | Browser-native voice input |
| CSS3 | Gradients, animations, skeleton loaders |

---

## ⚙️ Configuration

`backend/.env`:

```env
# Comma-separated — rotates automatically on rate limit
GOOGLE_API_KEYS=key1,key2,key3
```

Get a free key at [Google AI Studio](https://aistudio.google.com/app/apikey).

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `No API keys found` | Check `backend/.env` has `GOOGLE_API_KEYS=...` |
| Port 5000 in use | Change port in `backend/app.py` and `run.bat` |
| Port 3000 in use | React will prompt to use another port automatically |
| Microphone not working | Allow microphone in browser permissions |
| Voice not recognised | Use Chrome or Edge (Web Speech API required) |
| `Module not found` | Activate venv and re-run `pip install -r requirements.txt` |

---

## 🚢 Deployment

### Backend (production)
```bash
pip install gunicorn
gunicorn -w 4 app:app
```
> For production, replace JSON file storage with PostgreSQL or SQLite.

### Frontend
```bash
cd frontend
npm run build
# Deploy the /build folder to Vercel, Netlify, or any static host
```

---

## 📝 License

MIT — free to use, modify, and distribute.

---

## 👤 Author

**Kalash Mishra**  
📧 kalashji21@gmail.com  
🔗 [github.com/kalashmishra21](https://github.com/kalashmishra21)

---

*Built with ❤️ using Google Gemini, Flask, and React*
