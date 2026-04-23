import json
from datetime import datetime

class MemorySystem:
    def __init__(self, storage_file='memory.json'):
        self.storage_file = storage_file
        self.memories = self._load_memories()
    
    def _load_memories(self):
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def _save_memories(self):
        with open(self.storage_file, 'w') as f:
            json.dump(self.memories, f, indent=2)
    
    def add_memory(self, user_input, agent_response, importance='medium'):
        """Store an important interaction"""
        memory = {
            'id': len(self.memories) + 1,
            'user_input': user_input,
            'agent_response': agent_response,
            'importance': importance,
            'timestamp': datetime.now().isoformat()
        }
        self.memories.append(memory)
        self._save_memories()
    
    def get_recent_memories(self, count=5):
        """Get the most recent memories"""
        return self.memories[-count:] if self.memories else []
    
    def search_memories(self, keyword):
        """Search memories by keyword"""
        results = []
        for memory in self.memories:
            if keyword.lower() in memory['user_input'].lower() or keyword.lower() in memory['agent_response'].lower():
                results.append(memory)
        return results
    
    def get_context_summary(self):
        """Get a summary of recent context for the agent"""
        recent = self.get_recent_memories(3)
        if not recent:
            return "No previous context available."
        
        summary = "Recent conversation context:\n"
        for mem in recent:
            summary += f"- User: {mem['user_input'][:50]}...\n"
        return summary
