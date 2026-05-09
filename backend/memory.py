import json
import threading
from datetime import datetime

_lock = threading.Lock()
MAX_MEMORIES = 100  # prune when exceeded, keep most recent 80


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
        with _lock:
            with open(self.storage_file, 'w') as f:
                json.dump(self.memories, f, indent=2)

    def _prune_if_needed(self):
        """Keep memory file from growing forever"""
        if len(self.memories) > MAX_MEMORIES:
            # Keep high-importance ones + most recent
            high = [m for m in self.memories if m.get('importance') == 'high']
            others = [m for m in self.memories if m.get('importance') != 'high']
            # Keep all high importance (up to 40) + most recent others
            kept_high = high[-40:]
            kept_others = others[-(80 - len(kept_high)):]
            self.memories = sorted(
                kept_high + kept_others,
                key=lambda m: m.get('timestamp', '')
            )

    def add_memory(self, user_input: str, agent_response: str, importance: str = 'medium'):
        """Store an interaction"""
        memory = {
            'id': max((m['id'] for m in self.memories), default=0) + 1,
            'user_input': user_input,
            'agent_response': agent_response,
            'importance': importance,
            'timestamp': datetime.now().isoformat()
        }
        self.memories.append(memory)
        self._prune_if_needed()
        self._save_memories()

    def get_recent_memories(self, count: int = 10):
        """Get the most recent memories"""
        return self.memories[-count:] if self.memories else []

    def search_memories(self, keyword: str):
        """Search memories by keyword"""
        kw = keyword.lower()
        return [
            m for m in self.memories
            if kw in m['user_input'].lower() or kw in m['agent_response'].lower()
        ]

    def get_context_summary(self) -> str:
        """Build a context block for the agent prompt"""
        recent = self.get_recent_memories(5)
        if not recent:
            return "No previous conversation context."

        lines = ["Recent conversation context:"]
        for mem in recent:
            lines.append(f"  User: {mem['user_input']}")
            lines.append(f"  Agent: {mem['agent_response'][:120]}{'...' if len(mem['agent_response']) > 120 else ''}")
        return "\n".join(lines)
