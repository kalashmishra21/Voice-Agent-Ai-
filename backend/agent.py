import google.generativeai as genai
import os
from dotenv import load_dotenv
from tools import TodoTools
from memory import MemorySystem
import time

load_dotenv()

class VoiceAgent:
    def __init__(self):
        # Load API keys from .env file
        api_keys_str = os.getenv('GOOGLE_API_KEYS', '')
        self.api_keys = [key.strip() for key in api_keys_str.split(',') if key.strip()]
        
        if not self.api_keys:
            raise ValueError("No API keys found in .env file. Please set GOOGLE_API_KEYS")
        
        self.current_key_index = 0
        self.configure_api()
        
        self.tools = TodoTools()
        self.memory = MemorySystem()
        
        self.system_prompt = """You are a helpful voice-based AI assistant that manages a To-Do list and remembers important user interactions.

Your capabilities:
1. Manage todos: add, list, update, and delete tasks
2. Remember important past conversations and user preferences
3. Respond conversationally when appropriate
4. Use tools when the user wants to manage their todo list

When the user asks to:
- Add/create a task → use add_todo tool
- Show/list tasks → use list_todos tool
- Update/complete/mark a task → use update_todo tool
- Delete/remove a task → use delete_todo tool

For general conversation or questions about past interactions, respond naturally without using tools.

Always be friendly, concise, and helpful. Remember context from previous interactions."""
    
    def configure_api(self):
        """Configure API with current key"""
        current_key = self.api_keys[self.current_key_index]
        genai.configure(api_key=current_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        print(f"✓ Using API key #{self.current_key_index + 1}")
    
    def rotate_api_key(self):
        """Switch to next API key"""
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        self.configure_api()
        print(f"🔄 Rotated to API key #{self.current_key_index + 1}")
    
    def process_input(self, user_input, retry_count=0):
        """Process user input and decide whether to use tools or respond conversationally"""
        
        try:
            # Get context from memory
            context = self.memory.get_context_summary()
            
            # Prepare the prompt with context
            full_prompt = f"{self.system_prompt}\n\n{context}\n\nUser: {user_input}\n\nAnalyze if this requires a tool or just a conversational response."
            
            # First, determine intent
            response = self.model.generate_content(full_prompt)
            response_text = response.text
            
            # Check if we need to use tools
            tool_keywords = ['add', 'create', 'list', 'show', 'update', 'complete', 'delete', 'remove', 'todo', 'task']
            needs_tool = any(keyword in user_input.lower() for keyword in tool_keywords)
            
            if needs_tool:
                # Try to extract tool usage
                tool_result = self._execute_tool_from_input(user_input)
                if tool_result:
                    # Generate natural response with tool result
                    final_prompt = f"{self.system_prompt}\n\nUser asked: {user_input}\nTool result: {tool_result}\n\nProvide a natural, friendly response incorporating this result."
                    final_response = self.model.generate_content(final_prompt)
                    response_text = final_response.text
                else:
                    response_text = response_text
            
            # Store in memory if important
            self._store_if_important(user_input, response_text)
            
            return response_text
            
        except Exception as e:
            error_str = str(e)
            # Check if it's a rate limit error (429)
            if '429' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower():
                if retry_count < len(self.api_keys):
                    print(f"⚠️  Rate limit hit, rotating API key... (attempt {retry_count + 1})")
                    self.rotate_api_key()
                    time.sleep(1)  # Brief pause before retry
                    return self.process_input(user_input, retry_count + 1)
                else:
                    return "I'm experiencing high demand right now. Please try again in a moment."
            else:
                # For other errors, raise them
                raise e
    
    def _execute_tool_from_input(self, user_input):
        """Parse user input and execute appropriate tool"""
        user_lower = user_input.lower()
        
        # Add todo
        if any(word in user_lower for word in ['add', 'create', 'new']):
            # Extract task description
            task = user_input
            for word in ['add', 'create', 'new', 'todo', 'task', 'a', 'the']:
                task = task.replace(word, '').strip()
            
            priority = 'medium'
            if 'high priority' in user_lower or 'urgent' in user_lower:
                priority = 'high'
            elif 'low priority' in user_lower:
                priority = 'low'
            
            return self.tools.add_todo(task, priority)
        
        # List todos
        elif any(word in user_lower for word in ['list', 'show', 'what', 'display']):
            filter_completed = None
            if 'completed' in user_lower or 'done' in user_lower:
                filter_completed = True
            elif 'pending' in user_lower or 'incomplete' in user_lower:
                filter_completed = False
            return self.tools.list_todos(filter_completed)
        
        # Update todo
        elif any(word in user_lower for word in ['update', 'complete', 'mark', 'finish']):
            # Try to extract ID
            words = user_input.split()
            todo_id = None
            for word in words:
                if word.isdigit():
                    todo_id = int(word)
                    break
            
            if todo_id:
                completed = 'complete' in user_lower or 'done' in user_lower or 'finish' in user_lower
                return self.tools.update_todo(todo_id, completed=completed)
        
        # Delete todo
        elif any(word in user_lower for word in ['delete', 'remove']):
            words = user_input.split()
            for word in words:
                if word.isdigit():
                    todo_id = int(word)
                    return self.tools.delete_todo(todo_id)
        
        return None
    
    def _store_if_important(self, user_input, response):
        """Determine if interaction is important enough to store"""
        # Store all todo-related interactions and questions about memory
        important_keywords = ['remember', 'recall', 'told you', 'said', 'add', 'delete', 'important']
        
        if any(keyword in user_input.lower() for keyword in important_keywords):
            self.memory.add_memory(user_input, response, importance='high')
        else:
            self.memory.add_memory(user_input, response, importance='medium')
