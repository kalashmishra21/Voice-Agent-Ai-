import json
import os
import threading
from datetime import datetime

_lock = threading.Lock()

class TodoTools:
    def __init__(self, storage_file='todos.json'):
        self.storage_file = storage_file
        self.todos = self._load_todos()

    def _load_todos(self):
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def _save_todos(self):
        with _lock:
            with open(self.storage_file, 'w') as f:
                json.dump(self.todos, f, indent=2)

    def _next_id(self):
        return max((t['id'] for t in self.todos), default=0) + 1

    def add_todo(self, task: str, priority: str = 'medium') -> str:
        """Add a new todo item"""
        if priority not in ('low', 'medium', 'high'):
            priority = 'medium'
        todo = {
            'id': self._next_id(),
            'task': task.strip(),
            'priority': priority,
            'completed': False,
            'created_at': datetime.now().isoformat()
        }
        self.todos.append(todo)
        self._save_todos()
        return f"Added todo #{todo['id']}: \"{todo['task']}\" with {priority} priority."

    def list_todos(self, filter_completed=None) -> str:
        """List all todos or filter by completion status"""
        if not self.todos:
            return "You have no todos yet."

        filtered = self.todos
        if filter_completed is not None:
            filtered = [t for t in self.todos if t['completed'] == filter_completed]

        if not filtered:
            return "No matching todos found."

        lines = []
        for todo in filtered:
            status = "✓" if todo['completed'] else "○"
            lines.append(f"{status} [#{todo['id']}] {todo['task']} (Priority: {todo['priority']})")
        return "\n".join(lines)

    def update_todo(self, todo_id: int, task: str = None, priority: str = None, completed: bool = None) -> str:
        """Update an existing todo"""
        for todo in self.todos:
            if todo['id'] == todo_id:
                if task is not None:
                    todo['task'] = task.strip()
                if priority is not None and priority in ('low', 'medium', 'high'):
                    todo['priority'] = priority
                if completed is not None:
                    todo['completed'] = completed
                self._save_todos()
                return f"Updated todo #{todo_id}."
        return f"Todo #{todo_id} not found."

    def delete_todo(self, todo_id: int) -> str:
        """Delete a todo by ID"""
        for i, todo in enumerate(self.todos):
            if todo['id'] == todo_id:
                deleted = self.todos.pop(i)
                self._save_todos()
                return f"Deleted todo #{todo_id}: \"{deleted['task']}\"."
        return f"Todo #{todo_id} not found."

    def get_tool_definitions(self):
        """Return Gemini-compatible function declarations"""
        return [
            {
                "name": "add_todo",
                "description": "Add a new todo/task item to the user's list.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task": {
                            "type": "string",
                            "description": "The task description to add."
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high"],
                            "description": "Priority level. Defaults to medium."
                        }
                    },
                    "required": ["task"]
                }
            },
            {
                "name": "list_todos",
                "description": "List all todos. Optionally filter by completion status.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filter_completed": {
                            "type": "boolean",
                            "description": "true = show only completed, false = show only pending, omit = show all."
                        }
                    }
                }
            },
            {
                "name": "update_todo",
                "description": "Update an existing todo item (mark complete, change task text or priority).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "todo_id": {
                            "type": "integer",
                            "description": "The numeric ID of the todo to update."
                        },
                        "task": {
                            "type": "string",
                            "description": "New task description (optional)."
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high"],
                            "description": "New priority level (optional)."
                        },
                        "completed": {
                            "type": "boolean",
                            "description": "Set completion status (optional)."
                        }
                    },
                    "required": ["todo_id"]
                }
            },
            {
                "name": "delete_todo",
                "description": "Delete a todo item by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "todo_id": {
                            "type": "integer",
                            "description": "The numeric ID of the todo to delete."
                        }
                    },
                    "required": ["todo_id"]
                }
            }
        ]

    def execute_tool(self, tool_name: str, parameters: dict) -> str:
        """Execute a tool by name with given parameters"""
        dispatch = {
            "add_todo": self.add_todo,
            "list_todos": self.list_todos,
            "update_todo": self.update_todo,
            "delete_todo": self.delete_todo,
        }
        fn = dispatch.get(tool_name)
        if fn:
            return fn(**parameters)
        return f"Unknown tool: {tool_name}"
