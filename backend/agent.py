import google.generativeai as genai
import os
import time
import json
from dotenv import load_dotenv
from tools import TodoTools
from memory import MemorySystem

load_dotenv()

SYSTEM_PROMPT = """You are a helpful AI assistant that manages a To-Do list.

IMPORTANT: For todo actions, respond with ONLY a JSON object. For conversation, respond normally.

Todo JSON formats:
- Add task: {"action":"add_todo","task":"task name","priority":"medium"}
- List all: {"action":"list_todos"}
- List pending: {"action":"list_todos","filter_completed":false}
- Complete task: {"action":"update_todo","todo_id":1,"completed":true}
- Delete task: {"action":"delete_todo","todo_id":2}

Priority can be: low, medium, high
For greetings, questions, memory recall — just reply in plain text. Keep replies short."""


class VoiceAgent:
    def __init__(self):
        api_keys_str = os.getenv('GOOGLE_API_KEYS', '')
        self.api_keys = [k.strip() for k in api_keys_str.split(',') if k.strip()]
        if not self.api_keys:
            raise ValueError("No API keys found. Set GOOGLE_API_KEYS in backend/.env")
        self.current_key_index = 0
        self.tools = TodoTools()
        self.memory = MemorySystem()
        self._configure_model()

    def _configure_model(self):
        genai.configure(api_key=self.api_keys[self.current_key_index])
        self.model = genai.GenerativeModel(
            model_name='gemini-2.5-flash-lite',
            system_instruction=SYSTEM_PROMPT
        )
        print(f"✓ Using API key #{self.current_key_index + 1}")

    def _rotate_key(self):
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        self._configure_model()
        print(f"🔄 Rotated to API key #{self.current_key_index + 1}")

    def process_input(self, user_input: str, retry_count: int = 0) -> str:
        try:
            # Build minimal prompt — less tokens = less quota used
            recent = self.memory.get_recent_memories(2)
            context = ""
            if recent:
                context = "Recent: " + " | ".join(
                    f"User said: {m['user_input'][:40]}" for m in recent
                ) + "\n"

            prompt = f"{context}User: {user_input}"
            response = self.model.generate_content(prompt)
            text = response.text.strip()

            # Try to parse as a tool action
            action = self._parse_action(text)
            if action:
                result = self._execute_action(action)
                # Build reply directly without a second API call
                final = self._action_to_message(action, result)
            else:
                final = text

            self._store_if_important(user_input, final)
            return final

        except Exception as e:
            err = str(e)
            if '429' in err or 'quota' in err.lower() or 'rate' in err.lower():
                if retry_count < len(self.api_keys) - 1:
                    print(f"⚠️  Rate limit — rotating key (attempt {retry_count + 1})")
                    self._rotate_key()
                    time.sleep(2)
                    return self.process_input(user_input, retry_count + 1)
                return "⏳ Rate limit reached. Please wait a minute and try again."
            print(f"Agent error: {err}")
            raise

    def _parse_action(self, text: str):
        """Extract JSON action from model response"""
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start == -1 or end == 0:
                return None
            action = json.loads(text[start:end])
            if 'action' in action:
                return action
        except Exception:
            pass
        return None

    def _execute_action(self, action: dict) -> str:
        name = action.get('action')
        try:
            if name == 'add_todo':
                return self.tools.add_todo(
                    task=action.get('task', ''),
                    priority=action.get('priority', 'medium')
                )
            elif name == 'list_todos':
                return self.tools.list_todos(
                    filter_completed=action.get('filter_completed')
                )
            elif name == 'update_todo':
                return self.tools.update_todo(
                    todo_id=int(action['todo_id']),
                    task=action.get('task'),
                    priority=action.get('priority'),
                    completed=action.get('completed')
                )
            elif name == 'delete_todo':
                return self.tools.delete_todo(todo_id=int(action['todo_id']))
        except Exception as e:
            return f"Error: {e}"
        return "Unknown action."

    def _action_to_message(self, action: dict, result: str) -> str:
        """Convert tool result to a friendly message — no extra API call needed"""
        name = action.get('action', '')
        if name == 'add_todo':
            return f"✅ Added: \"{action.get('task')}\" ({action.get('priority','medium')} priority)"
        elif name == 'list_todos':
            if 'No todos' in result or 'No matching' in result:
                return "📋 You have no todos yet!"
            return f"📋 Here are your todos:\n{result}"
        elif name == 'update_todo':
            completed = action.get('completed')
            if completed is True:
                return f"✅ Marked todo #{action.get('todo_id')} as complete!"
            elif completed is False:
                return f"🔄 Marked todo #{action.get('todo_id')} as pending."
            return f"✏️ Updated todo #{action.get('todo_id')}."
        elif name == 'delete_todo':
            return f"🗑️ Deleted todo #{action.get('todo_id')}."
        return result

    def _store_if_important(self, user_input: str, response: str):
        keywords = ['remember', 'recall', 'told you', 'add', 'delete', 'important', 'remind']
        importance = 'high' if any(k in user_input.lower() for k in keywords) else 'medium'
        self.memory.add_memory(user_input, response, importance=importance)
