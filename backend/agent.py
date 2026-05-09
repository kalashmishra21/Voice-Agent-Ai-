import google.generativeai as genai
import os
import time
from dotenv import load_dotenv
from tools import TodoTools
from memory import MemorySystem

load_dotenv()

SYSTEM_PROMPT = """You are a helpful voice-based AI assistant that manages a To-Do list and remembers important user interactions.

Your capabilities:
1. Manage todos: add, list, update, and delete tasks using the provided tools.
2. Remember important past conversations and user preferences.
3. Respond conversationally when no tool is needed.

Rules:
- Always use the correct tool when the user wants to manage their todo list.
- When listing todos, always call list_todos — never make up task names.
- Be friendly, concise, and helpful.
- After calling a tool, summarise the result naturally in one or two sentences.
- Never expose raw JSON or internal IDs unless the user asks.
"""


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

    # ------------------------------------------------------------------ #
    #  API key management                                                  #
    # ------------------------------------------------------------------ #

    def _configure_model(self):
        genai.configure(api_key=self.api_keys[self.current_key_index])

        # Build Gemini-native function declarations from tool definitions
        tool_defs = self.tools.get_tool_definitions()
        gemini_tools = [
            genai.protos.Tool(
                function_declarations=[
                    genai.protos.FunctionDeclaration(
                        name=t['name'],
                        description=t['description'],
                        parameters=genai.protos.Schema(
                            type=genai.protos.Type.OBJECT,
                            properties={
                                k: self._schema_prop(v)
                                for k, v in t['parameters'].get('properties', {}).items()
                            },
                            required=t['parameters'].get('required', [])
                        )
                    )
                    for t in tool_defs
                ]
            )
        ]

        self.model = genai.GenerativeModel(
            model_name='gemini-1.5-flash',
            tools=gemini_tools,
            system_instruction=SYSTEM_PROMPT
        )
        print(f"✓ Using API key #{self.current_key_index + 1}")

    def _schema_prop(self, prop: dict):
        """Convert a JSON-schema property dict to a Gemini Schema object"""
        type_map = {
            'string': genai.protos.Type.STRING,
            'integer': genai.protos.Type.INTEGER,
            'boolean': genai.protos.Type.BOOLEAN,
            'number': genai.protos.Type.NUMBER,
        }
        kwargs = {'type': type_map.get(prop.get('type', 'string'), genai.protos.Type.STRING)}
        if 'description' in prop:
            kwargs['description'] = prop['description']
        if 'enum' in prop:
            kwargs['enum'] = prop['enum']
        return genai.protos.Schema(**kwargs)

    def _rotate_key(self):
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        self._configure_model()
        print(f"🔄 Rotated to API key #{self.current_key_index + 1}")

    # ------------------------------------------------------------------ #
    #  Main entry point                                                    #
    # ------------------------------------------------------------------ #

    def process_input(self, user_input: str, retry_count: int = 0) -> str:
        """Process user input using Gemini native function calling"""
        try:
            context = self.memory.get_context_summary()
            prompt = f"{context}\n\nUser: {user_input}"

            chat = self.model.start_chat()
            response = chat.send_message(prompt)

            # Handle function calls in a loop (model may chain calls)
            max_rounds = 5
            rounds = 0
            while response.candidates and rounds < max_rounds:
                rounds += 1
                part = response.candidates[0].content.parts[0]

                if not hasattr(part, 'function_call') or not part.function_call.name:
                    break  # No more tool calls — we have the final text

                fn_call = part.function_call
                tool_name = fn_call.name
                # Convert MapComposite to plain dict
                params = {k: v for k, v in fn_call.args.items()}

                print(f"🔧 Calling tool: {tool_name}({params})")
                tool_result = self.tools.execute_tool(tool_name, params)
                print(f"   Result: {tool_result}")

                # Send tool result back to model
                response = chat.send_message(
                    genai.protos.Content(
                        parts=[genai.protos.Part(
                            function_response=genai.protos.FunctionResponse(
                                name=tool_name,
                                response={'result': tool_result}
                            )
                        )],
                        role='user'
                    )
                )

            # Extract final text response
            final_text = self._extract_text(response)
            self._store_if_important(user_input, final_text)
            return final_text

        except Exception as e:
            err = str(e)
            if ('429' in err or 'quota' in err.lower() or 'rate' in err.lower()) \
                    and retry_count < len(self.api_keys):
                print(f"⚠️  Rate limit — rotating key (attempt {retry_count + 1})")
                self._rotate_key()
                time.sleep(1)
                return self.process_input(user_input, retry_count + 1)
            raise

    # ------------------------------------------------------------------ #
    #  Helpers                                                             #
    # ------------------------------------------------------------------ #

    def _extract_text(self, response) -> str:
        """Pull plain text out of a Gemini response"""
        try:
            return response.text
        except Exception:
            pass
        try:
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'text') and part.text:
                    return part.text
        except Exception:
            pass
        return "I'm sorry, I couldn't generate a response. Please try again."

    def _store_if_important(self, user_input: str, response: str):
        important_keywords = ['remember', 'recall', 'told you', 'said', 'add',
                              'delete', 'important', 'note', 'remind']
        importance = 'high' if any(k in user_input.lower() for k in important_keywords) else 'medium'
        self.memory.add_memory(user_input, response, importance=importance)
