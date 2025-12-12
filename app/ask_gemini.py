"""Gemini chat wrapper for the mental health chatbot.

Uses Google's Generative Language API (Gemini) via HTTP with support for
conversation history and a system instruction. Keeps the same interface as
the OpenAI wrapper so it can be swapped with minimal changes.
"""

from __future__ import annotations

import os
from typing import List, Dict, Optional

import httpx
from dotenv import load_dotenv


# Load environment variables from app/.env explicitly, then fall back
_ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(_ENV_PATH)
load_dotenv()


class GeminiChat:
    """Wrapper for Gemini generateContent with conversation history."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize Gemini client.

        Args:
            api_key: Gemini API key (defaults to GEMINI_API_KEY or GOOGLE_API_KEY)
            model: Model name (defaults to GEMINI_MODEL or gemini-1.5-pro)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise RuntimeError("Gemini API key not found. Set GEMINI_API_KEY or GOOGLE_API_KEY in app/.env")

        self.model = model or os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        self.client = httpx.Client(timeout=httpx.Timeout(30.0))
        # Store history as OpenAI-like records {role: system|user|assistant, content: str}
        self.conversation_history: List[Dict[str, str]] = []

    def set_system_prompt(self, prompt: str):
        """Set or update the system prompt for the conversation."""
        # Remove existing system message if present
        self.conversation_history = [
            msg for msg in self.conversation_history if msg.get("role") != "system"
        ]
        # Add new system prompt at the beginning
        self.conversation_history.insert(0, {"role": "system", "content": prompt})

    def _gemini_contents(self) -> List[Dict]:
        """Convert internal history to Gemini contents array (excluding system)."""
        contents: List[Dict] = []
        for msg in self.conversation_history:
            role = msg.get("role")
            if role == "system":
                continue
            text = msg.get("content", "")
            # Map assistant->model, keep user as user
            gem_role = "model" if role == "assistant" else "user"
            contents.append({"role": gem_role, "parts": [{"text": text}]})
        return contents

    def _system_instruction(self) -> Optional[Dict]:
        for msg in self.conversation_history:
            if msg.get("role") == "system":
                return {"role": "system", "parts": [{"text": msg.get("content", "")}]} 
        return None

    def chat(self, user_message: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """Send a message and get a response from Gemini.

        Args:
            user_message: The user's message
            temperature: Sampling temperature (0-2)
            max_tokens: Max output tokens
        Returns:
            Assistant response text
        """
        # Append the new user message to history
        self.conversation_history.append({"role": "user", "content": user_message})

        payload: Dict = {
            "contents": self._gemini_contents(),
            "generation_config": {
                "temperature": float(temperature),
                "max_output_tokens": int(max_tokens),
            },
        }
        sys_inst = self._system_instruction()
        if sys_inst:
            payload["system_instruction"] = sys_inst

        resp = self.client.post(
            self.base_url,
            params={"key": self.api_key},
            json=payload,
            headers={"Content-Type": "application/json"},
        )
        resp.raise_for_status()
        data = resp.json()

        # Extract text from candidates
        text = ""
        try:
            candidates = data.get("candidates") or []
            if candidates:
                parts = (candidates[0].get("content", {}) or {}).get("parts", [])
                text = "".join([p.get("text", "") for p in parts])
        except Exception:
            text = ""

        if not text:
            # Fallback error message to avoid breaking the flow
            text = "Sorry, I couldn’t generate a response right now. Please try again."

        # Save assistant reply
        self.conversation_history.append({"role": "assistant", "content": text})
        return text

    def reset_conversation(self, keep_system_prompt: bool = True):
        """Clear conversation history, optionally keeping system prompt."""
        if keep_system_prompt and self.conversation_history:
            system_msgs = [m for m in self.conversation_history if m.get("role") == "system"]
            self.conversation_history = system_msgs
        else:
            self.conversation_history = []

    def get_history(self) -> List[Dict[str, str]]:
        """Get the full conversation history."""
        return self.conversation_history.copy()


if __name__ == "__main__":
    # Simple smoke test (requires GEMINI_API_KEY)
    chat = GeminiChat()
    chat.set_system_prompt("You are a supportive student mental health assistant. Be kind and concise.")
    print("Gemini Chat Demo")
    print("-" * 40)
    try:
        reply = chat.chat("I feel stressed about exams. Any tips?")
        print("Response:\n", reply)
    except Exception as e:
        print("Error:", e)

