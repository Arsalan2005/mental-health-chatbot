# Mental Health Chatbot - Quick Start Guide

## Overview
A conversational mental health chatbot built with OpenAI's GPT models and prompt tuning for empathetic, supportive responses.

## Features
- **Prompt Tuning**: Uses carefully crafted system prompts with examples to guide empathetic responses
- **Conversation Memory**: Maintains context across multiple turns
- **Customizable**: Add your own tuning examples to improve specific scenarios
- **Mental Health Focus**: Designed specifically for supportive mental health conversations

## Setup

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Set Up OpenAI API Key
Create a `.env` file in the project root:
```
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

Or set it in your environment:
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

## Usage

### Run the Demo
```powershell
python demo_chatbot.py
```

### Use in Your Code
```python
from models.nlp_model import MentalHealthChatbot

# Initialize the chatbot
bot = MentalHealthChatbot()

# Add custom prompt tuning examples (optional)
bot.add_tuning_examples([
    {
        "user": "I'm feeling anxious",
        "assistant": "It's okay to feel anxious. Let's talk about it..."
    }
])

# Have a conversation
response = bot.respond("I'm feeling down today")
print(response)

# Continue the conversation (maintains context)
response = bot.respond("What can I do about it?")
print(response)

# Reset when starting a new conversation
bot.reset()
```

## Core Components

### `app/ask_openai.py`
- `OpenAIChat`: Wrapper for OpenAI chat completions
- Handles conversation history and system prompts
- Methods: `chat()`, `set_system_prompt()`, `reset_conversation()`

### `models/nlp_model.py`
- `MentalHealthChatbot`: Mental health-specific chatbot with prompt tuning
- Pre-configured with empathetic system prompts
- Methods: `respond()`, `add_tuning_examples()`, `reset()`

## Prompt Tuning

The chatbot uses prompt tuning to guide responses:
1. **System Prompt**: Defines the assistant's role and guidelines
2. **Few-Shot Examples**: Provides example interactions to guide behavior
3. **Custom Tuning**: Add domain-specific examples for your use case

## Important Notes

⚠️ **Disclaimer**: This chatbot is for supportive conversations only. It should NOT replace professional mental health care.

- The chatbot recognizes its limitations and recommends professional help when appropriate
- It does not diagnose or provide medical advice
- Crisis situations should always be handled by trained professionals

## API Costs

Using OpenAI's `gpt-4o-mini` model:
- Very cost-effective for development and testing
- Upgrade to `gpt-4` for production if needed
- Monitor usage at https://platform.openai.com/usage

## Next Steps

- Integrate with your web API (`api/routes/chat.py`)
- Add conversation logging to `backend/journal_entries.json`
- Connect to the Blazor frontend
- Add crisis detection module integration
- Implement rate limiting and user authentication
