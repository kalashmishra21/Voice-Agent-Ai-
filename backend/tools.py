import json
from datetime import datetime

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
        with open(self.storage_file, 'w') as f:
            json.dump(self.todos, f, indent=2)
    
    def add_todo(self, task, priority='medium'):
        """Add a new todo item"""
        todo = {
            'id': len(self.todos) + 1,
            'task': task,
            'priority': priority,
            'completed': False,
            'created_at': datetime.now().isoformat()
        }
        self.todos.append(todo)
        self._save_todos()
        return f"Added todo: {task} with priority {priority}"
    
    def list_todos(self, filter_completed=None):
        """List all todos or filter by completion status"""
        if not self.todos:
            return "No todos found"
        
        filtered = self.todos
        if filter_completed is not None:
            filtered = [t for t in self.todos if t['completed'] == filter_completed]
        
        if not filtered:
            return "No matching todos found"
        
        result = []
        for todo in filtered:
            status = "✓" if todo['completed'] else "○"
            result.append(f"{status} [{todo['id']}] {todo['task']} (Priority: {todo['priority']})")
        
        return "\n".join(result)
    
    def update_todo(self, todo_id, task=None, priority=None, completed=None):
        """Update an existing todo"""
        for todo in self.todos:
            if todo['id'] == todo_id:
                if task:
                    todo['task'] = task
                if priority:
                    todo['priority'] = priority
                if completed is not None:
                    todo['completed'] = completed
                self._save_todos()
                return f"Updated todo {todo_id}"
        return f"Todo {todo_id} not found"
    
    def delete_todo(self, todo_id):
        """Delete a todo by ID"""
        for i, todo in enumerate(self.todos):
            if todo['id'] == todo_id:
                deleted = self.todos.pop(i)
                self._save_todos()
                return f"Deleted todo: {deleted['task']}"
        return f"Todo {todo_id} not found"
    
    def get_tool_definitions(self):
        """Return tool definitions for the AI agent"""
        return [
            {
                "name": "add_todo",
                "description": "Add a new todo item to the list",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task": {
                            "type": "string",
                            "description": "The task description"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high"],
                            "description": "Priority level of the task"
                        }
                    },
                    "required": ["task"]
                }
            },
            {
                "name": "list_todos",
                "description": "List all todos or filter by completion status",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filter_completed": {
                            "type": "boolean",
                            "description": "Filter by completion status (true for completed, false for pending, null for all)"
                        }
                    }
                }
            },
            {
                "name": "update_todo",
                "description": "Update an existing todo item",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "todo_id": {
                            "type": "integer",
                            "description": "The ID of the todo to update"
                        },
                        "task": {
                            "type": "string",
                            "description": "New task description"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high"],
                            "description": "New priority level"
                        },
                        "completed": {
                            "type": "boolean",
                            "description": "Completion status"
                        }
                    },
                    "required": ["todo_id"]
                }
            },
            {
                "name": "delete_todo",
                "description": "Delete a todo item by ID",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "todo_id": {
                            "type": "integer",
                            "description": "The ID of the todo to delete"
                        }
                    },
                    "required": ["todo_id"]
                }
            }
        ]
    
    def execute_tool(self, tool_name, parameters):
        """Execute a tool by name with given parameters"""
        if tool_name == "add_todo":
            return self.add_todo(**parameters)
        elif tool_name == "list_todos":
            return self.list_todos(**parameters)
        elif tool_name == "update_todo":
            return self.update_todo(**parameters)
        elif tool_name == "delete_todo":
            return self.delete_todo(**parameters)
        else:
            return f"Unknown tool: {tool_name}"
