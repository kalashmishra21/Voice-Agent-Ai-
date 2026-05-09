import google.generativeai as genai
import os
import time
import json
from dotenv import load_dotenv
from tools import TodoTools
from memory import MemorySystem

load_dotenv()

SYSTEM_PROMPT = """You are a helpful AI assistant that manages a To-Do list and remembers conversations.

When the user wants to manage todos, respond with a JSON action block like this:
{"action": "add_todo", "task": "buy groceries", "priority": "medium"}
{"action": "list_todos"}
{"action": "list_todos", "filter_completed": false}
{"action": "update_todo", "todo_id": 1, "completed": true}
{"action": "delete_todo", "todo_id": 2}

For normal conversation, just reply naturally without any JSON.

Rules:
- Use add_todo when user wants to add/create a task
- Use list_todos when user wants to see tasks
- Use update_todo when user wants to complete/mark/update a task
- Use delete_todo when user wants to delete/remove a task
- For everything else, just chat normally
- Be friendly and concise
- After a tool action, confirm what was done in one sentence"""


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
            model_name='gemini-2.0-flash',
            system_instruction=SYSTEM_PROMPT
        )
        print(f"✓ Using API key #{self.current_key_index + 1}")

    def _rotate_key(self):
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        self._configure_model()
        print(f"🔄 Rotated to API key #{self.current_key_index + 1}")

    def process_input(self, user_input: str, retry_count: int = 0) -> str:
        try:
            context = self.memory.get_context_summary()
            prompt = f"{context}\n\nUser: {user_input}"

            response = self.model.generate_content(prompt)
            response_text = response.text.strip()

            # Check if model returned a JSON action
            tool_result = self._try_execute_action(response_text)

            if tool_result:
                # Get a natural language response about the tool result
                followup = self.model.generate_content(
                    f"Tool result: {tool_result}\nUser asked: {user_input}\n"
                    f"Give a short friendly confirmation in one sentence."
                )
                final = followup.text.strip()
            else:
                final = response_text

            self._store_if_important(user_input, final)
            return final

        except Exception as e:
            err = str(e)
            if ('429' in err or 'quota' in err.lower() or 'rate' in err.lower()):
                if retry_count < len(self.api_keys):
                    print(f"⚠️  Rate limit — rotating key (attempt {retry_count + 1})")
                    self._rotate_key()
                    time.sleep(2)
                    return self.process_input(user_input, retry_count + 1)
                else:
                    return "I'm experiencing high demand right now. Please try again in a moment."
            raise

    def _try_execute_action(self, text: str):
        """Try to parse and execute a JSON action from model response"""
        try:
            # Find JSON block in response
            start = text.find('{')
            end = text.rfind('}') + 1
            if start == -1 or end == 0:
                return None

            json_str = text[start:end]
            action = json.loads(json_str)
            action_name = action.get('action')

            if action_name == 'add_todo':
                return self.tools.add_todo(
                    task=action.get('task', ''),
                    priority=action.get('priority', 'medium')
                )
            elif action_name == 'list_todos':
                return self.tools.list_todos(
                    filter_completed=action.get('filter_completed')
                )
            elif action_name == 'update_todo':
                return self.tools.update_todo(
                    todo_id=int(action.get('todo_id')),
                    task=action.get('task'),
                    priority=action.get('priority'),
                    completed=action.get('completed')
                )
            elif action_name == 'delete_todo':
                return self.tools.delete_todo(
                    todo_id=int(action.get('todo_id'))
                )
        except Exception as e:
            print(f"Action parse error: {e}")
        return None

    def _store_if_important(self, user_input: str, response: str):
        important_keywords = ['remember', 'recall', 'told you', 'said', 'add',
                              'delete', 'important', 'note', 'remind']
        importance = 'high' if any(k in user_input.lower() for k in important_keywords) else 'medium'
        self.memory.add_memory(user_input, response, importance=importance)
