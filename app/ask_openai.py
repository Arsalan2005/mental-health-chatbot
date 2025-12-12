"""OpenAI chat wrapper for mental health chatbot.

Provides a clean interface to OpenAI's chat completion API with support
for conversational context and prompt tuning.
"""

import os
from typing import List, Dict, Optional

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class OpenAIChat:
    """Wrapper for OpenAI chat completions with conversation history."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name (defaults to gpt-4o-mini)
        """
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.conversation_history: List[Dict[str, str]] = []
    
    def set_system_prompt(self, prompt: str):
        """Set or update the system prompt for the conversation."""
        # Remove existing system message if present
        self.conversation_history = [
            msg for msg in self.conversation_history 
            if msg.get("role") != "system"
        ]
        # Add new system prompt at the beginning
        self.conversation_history.insert(0, {"role": "system", "content": prompt})
    
    def chat(self, user_message: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """Send a message and get a response.
        
        Args:
            user_message: The user's message
            temperature: Sampling temperature (0-2, lower is more focused)
            max_tokens: Maximum tokens in response
            
        Returns:
            The assistant's response text
        """
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": user_message})
        
        # Call OpenAI API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation_history,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Extract assistant response
        assistant_message = response.choices[0].message.content
        
        # Add to history
        self.conversation_history.append({"role": "assistant", "content": assistant_message})
        
        return assistant_message
    
    def reset_conversation(self, keep_system_prompt: bool = True):
        """Clear conversation history, optionally keeping system prompt."""
        if keep_system_prompt and self.conversation_history:
            system_msgs = [msg for msg in self.conversation_history if msg.get("role") == "system"]
            self.conversation_history = system_msgs
        else:
            self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get the full conversation history."""
        return self.conversation_history.copy()


if __name__ == "__main__":
    # Quick demo
    chat = OpenAIChat()
    chat.set_system_prompt("You are a supportive mental health assistant. Be empathetic and concise.")
    
    print("Mental Health Chatbot Demo")
    print("-" * 50)
    
    test_messages = [
        "I'm feeling really anxious about my job interview tomorrow.",
        "What if I mess up?",
    ]
    
    for msg in test_messages:
        print(f"\nUser: {msg}")
        try:
            response = chat.chat(msg)
            print(f"Bot: {response}")
        except Exception as e:
            print(f"Error: {e}")
            break
