"""Mental Health Chatbot NLP Model with intent-aware routing.

Adds configurable prompt loading from a JSON file so you can iterate
quickly without code changes. Set PROMPT_PATH to point to a different
prompt file (defaults to prompts/mental_health_prompt.json).

The model now performs lightweight intent detection before sending a
request to the LLM so that CBT requests, screenings, greetings, and
crisis language receive structured, rule-based responses that align with
the JSON configuration.
"""
from __future__ import annotations

from typing import List, Dict, Optional
import os
import json
import re

from app.ask_gemini import GeminiChat


DEFAULT_INTENT_KEYWORDS: Dict[str, List[str]] = {
    "crisis": ["suicidal", "end it", "self harm", "hurt myself", "ending my life"],
    "distress": [
        "overwhelmed",
        "can't do this",
        "cant do this",
        "worthless",
        "fail",
        "hopeless",
        "tired of this",
    ],
    "screening_phq": ["phq-9", "phq9", "phq 9", "phq questionnaire"],
    "screening_gad": ["gad-7", "gad7", "gad 7", "anxiety screener"],
    "cbt_request": ["cbt", "reframe", "negative thought", "thought pattern", "cognitive distortion"],
    "gratitude": ["thank", "thanks"],
    "greeting": ["hi", "hello", "hey", "good morning", "good evening"],
}


DEFAULT_ACTION_MAP: Dict[str, str] = {
    "crisis": "offer_urgent_support",
    "distress": "reflect_empathy",
    "screening_phq": "start_screening_phq",
    "screening_gad": "start_screening_gad",
    "cbt_request": "apply_cbt_protocol",
    "gratitude": "acknowledge_gratitude",
    "greeting": "greeting",
    "default": "reflect_empathy",
}


EMOTION_LEXICON: Dict[str, List[str]] = {
    "overwhelmed": ["overwhelmed", "swamped", "too much", "pressure"],
    "anxious": ["anxious", "anxiety", "worried", "nervous", "panic"],
    "sad": ["sad", "down", "depressed", "heavy", "low"],
    "stressed": ["stressed", "stress", "burned", "burnt", "tired"],
    "uncertain": ["unsure", "uncertain", "confused", "lost"],
}


class MentalHealthChatbot:
    DEFAULT_SYSTEM_PROMPT = """You are a compassionate mental health support assistant.
- Listen empathetically and validate feelings
- Provide supportive, non-judgmental responses
- Keep responses concise but warm (2-4 sentences)
- Never diagnose or replace professional care"""

    DEFAULT_PROMPT_PATH = os.getenv("PROMPT_PATH", os.path.join("prompts", "mental_health_prompt.json"))

    @staticmethod
    def _read_prompt_file(path: str) -> Dict[str, object]:
        try:
            if not os.path.exists(path):
                return {}
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    @staticmethod
    def _build_prompt_text(prompt_data: Dict[str, object]) -> Optional[str]:
        if not prompt_data:
            return None

        role = prompt_data.get("role", "")
        tone = prompt_data.get("tone", [])
        rules = prompt_data.get("rules", [])
        safety = prompt_data.get("safety", [])

        def bullets(header: str, items: List[str]) -> str:
            if not items:
                return ""
            return header + "\n" + "\n".join([f"- {x}" for x in items]) + "\n"

        prompt = (
            f"{role}\n\n"
            + bullets("Tone:", tone)
            + bullets("Guidelines:", rules)
            + bullets("Safety:", safety)
        ).strip()
        return prompt or None

    @staticmethod
    def _extract_intent_config(prompt_data: Dict[str, object]) -> tuple[Dict[str, List[str]], Dict[str, str]]:
        intents = prompt_data.get("intents") or {}
        actions = prompt_data.get("actions") or {}

        # Normalize keywords to lowercase for matching
        normalized_intents: Dict[str, List[str]] = {}
        for intent, keywords in intents.items():
            normalized_intents[intent] = [kw.lower() for kw in keywords]

        merged_intents = {**DEFAULT_INTENT_KEYWORDS, **normalized_intents}
        merged_actions = {**DEFAULT_ACTION_MAP, **actions}
        return merged_intents, merged_actions

    def __init__(self, api_key=None, model=None, custom_system_prompt=None, prompt_path: Optional[str] = None):
        # Use Gemini by default when GEMINI_API_KEY is provided
        self.chat = GeminiChat(api_key=api_key, model=model)

        prompt_path = prompt_path or self.DEFAULT_PROMPT_PATH
        self.prompt_data = self._read_prompt_file(prompt_path)
        file_prompt = self._build_prompt_text(self.prompt_data)
        self.system_prompt = custom_system_prompt or file_prompt or self.DEFAULT_SYSTEM_PROMPT
        self.chat.set_system_prompt(self.system_prompt)

        self.intents, self.action_map = self._extract_intent_config(self.prompt_data)

        responses = self.prompt_data.get("responses") if self.prompt_data else {}
        self.response_templates = responses if isinstance(responses, dict) else {}

        # Automatically add few-shot examples if present
        try:
            examples = self.prompt_data.get("examples", []) if self.prompt_data else []
            if examples:
                self.add_tuning_examples(examples)
        except Exception:
            pass

    def respond(self, user_message, temperature=0.7):
        lowered = user_message.lower().strip()
        intent = self._detect_intent(lowered)
        action = self.action_map.get(intent, self.action_map.get("default", "reflect_empathy"))
        return self._run_action(action, user_message, temperature)

    def add_tuning_examples(self, examples: List[Dict[str, str]]):
        tuning_text = "\n\nAdditional examples:\n"
        for ex in examples:
            tuning_text += f"User: {ex.get('user', '')}\nAssistant: {ex.get('assistant', '')}\n\n"
        self.system_prompt = self.system_prompt + tuning_text
        self.chat.set_system_prompt(self.system_prompt)

    def reset(self, keep_tuning=True):
        self.chat.reset_conversation(keep_system_prompt=keep_tuning)

    def get_conversation_history(self):
        return self.chat.get_history()

    def set_prompt_from_path(self, path: str) -> bool:
        prompt_data = self._read_prompt_file(path)
        prompt = self._build_prompt_text(prompt_data)
        if not prompt:
            return False

        self.prompt_data = prompt_data
        self.system_prompt = prompt
        self.chat.set_system_prompt(self.system_prompt)

        self.intents, self.action_map = self._extract_intent_config(self.prompt_data)
        responses = self.prompt_data.get("responses") if self.prompt_data else {}
        self.response_templates = responses if isinstance(responses, dict) else {}

        try:
            examples = self.prompt_data.get("examples", []) if self.prompt_data else []
            if examples:
                self.add_tuning_examples(examples)
        except Exception:
            pass
        return True

    # --- intent routing helpers -------------------------------------------------

    def _detect_intent(self, message_lower: str) -> str:
        # Prioritise high-risk intents
        priority = ["crisis", "distress", "screening_phq", "screening_gad", "cbt_request", "gratitude", "greeting"]
        for intent in priority:
            if self._matches_intent(intent, message_lower):
                return intent

        for intent in self.intents:
            if self._matches_intent(intent, message_lower):
                return intent

        return "default"

    def _matches_intent(self, intent: str, message_lower: str) -> bool:
        keywords = self.intents.get(intent, [])
        for keyword in keywords:
            if self._contains_keyword(message_lower, keyword):
                return True
        return False

    @staticmethod
    def _contains_keyword(message_lower: str, keyword: str) -> bool:
        if not keyword:
            return False
        keyword = keyword.lower()
        if " " in keyword:
            return keyword in message_lower
        return re.search(rf"\b{re.escape(keyword)}\b", message_lower) is not None

    def _run_action(self, action: str, message: str, temperature: float) -> str:
        if action == "greeting":
            return self._handle_greeting()
        if action == "acknowledge_gratitude":
            return self._handle_gratitude()
        if action == "apply_cbt_protocol":
            return self._handle_cbt(message)
        if action == "offer_urgent_support":
            return self._handle_crisis_support()
        if action == "start_screening_phq":
            return self._handle_screening("PHQ-9")
        if action == "start_screening_gad":
            return self._handle_screening("GAD-7")
        if action == "reflect_empathy":
            return self._handle_empathy(message)
        if action == "llm_support":
            return self.chat.chat(message, temperature=temperature, max_tokens=300)

        # Fallback to LLM for unknown actions
        return self.chat.chat(message, temperature=temperature, max_tokens=300)

    # --- action handlers --------------------------------------------------------

    def _handle_greeting(self) -> str:
        template = self.response_templates.get(
            "greeting",
            "Hi there! It's good to hear from you. What would feel most helpful to explore together right now?",
        )
        return template

    def _handle_gratitude(self) -> str:
        template = self.response_templates.get(
            "acknowledge_gratitude",
            "You're really welcome. I'm here with you—want to keep unpacking things or shift toward a next step?",
        )
        return template

    def _handle_cbt(self, message: str) -> str:
        template = self.response_templates.get(
            "apply_cbt_protocol",
            "Let's try a gentle CBT reframe together:\n"
            "1. Name the automatic thought.\n"
            "2. List evidence for and against it.\n"
            "3. Rewrite it in a more balanced way.\n"
            "4. Choose one small action that matches the balanced view.\n"
            "Would it help to jot the thought down first?",
        )
        return template

    def _handle_crisis_support(self) -> str:
        template = self.response_templates.get(
            "offer_urgent_support",
            "I hear how heavy this is. If you're in immediate danger, please contact local emergency services right away."
            " You can also reach the Kiran helpline at 1800-599-0019 (India) or 988 in the US."
            " Would it feel okay to loop in someone you trust nearby while we talk through a safety step?",
        )
        return template

    def _handle_screening(self, label: str) -> str:
        default = (
            f"We can walk through the {label}. It's an informational check-in, not a diagnosis."
            " Shall we go one question at a time? (Yes/No)"
        )
        template_key = "start_screening_phq" if label == "PHQ-9" else "start_screening_gad"
        template = self.response_templates.get(template_key, default)
        return template

    def _handle_empathy(self, message: str) -> str:
        feeling = self._infer_emotion(message)
        template = self.response_templates.get(
            "reflect_empathy",
            "It sounds like you're feeling {feeling}. Thanks for trusting me with that."
            " Would you like a coping idea, a gentle reframe, or just space to share more?",
        )
        return template.format(feeling=feeling)

    # --- helper utilities -------------------------------------------------------

    def _infer_emotion(self, message: str) -> str:
        lowered = message.lower()
        for label, keywords in EMOTION_LEXICON.items():
            if any(self._contains_keyword(lowered, kw) for kw in keywords):
                if label == "sad":
                    return "pretty low right now"
                if label == "anxious":
                    return "on edge and anxious"
                if label == "overwhelmed":
                    return "overwhelmed by everything piling up"
                if label == "stressed":
                    return "stretched thin"
                if label == "uncertain":
                    return "uncertain about what comes next"
        return "a lot all at once"


if __name__ == "__main__":
    print("Mental Health Chatbot Demo")
    bot = MentalHealthChatbot()
    test_messages = [
        "Hi, I've been feeling really down lately",
        "I just don't have motivation to do anything"
    ]
    for msg in test_messages:
        print(f"\nUser: {msg}")
        try:
            print(f"Bot: {bot.respond(msg)}")
        except Exception as e:
            print(f"Error: {e}")
            break
