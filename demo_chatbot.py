"""Demo script for the Mental Health Chatbot with prompt tuning.

This script demonstrates:
1. Basic chatbot usage with OpenAI
2. Prompt tuning with custom examples
3. Conversational flow
"""

import os
from dotenv import load_dotenv
from models.nlp_model import MentalHealthChatbot

# Load environment variables
load_dotenv()

def main():
    print("=" * 70)
    print("Mental Health Chatbot - Interactive Demo")
    print("=" * 70)
    print()
    
    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not found in environment variables!")
        print("Please set it in your .env file or environment:")
        print("  $env:OPENAI_API_KEY='your-api-key-here'")
        return
    
    # Initialize chatbot
    print("Initializing chatbot...")
    bot = MentalHealthChatbot()
    print("✓ Chatbot initialized with default prompt tuning\n")
    
    # Optional: Add custom tuning examples
    print("Adding custom prompt tuning examples...")
    custom_examples = [
        {
            "user": "I'm stressed about exams",
            "assistant": "Exam stress is very common and shows you care about your performance. Break your study into manageable chunks and take regular breaks. Remember to stay hydrated and get enough sleep—your brain needs rest to retain information."
        },
        {
            "user": "I feel overwhelmed with work",
            "assistant": "Feeling overwhelmed is a sign you're juggling a lot right now. Try prioritizing your tasks and tackling them one at a time. It's also important to schedule short breaks to recharge—even 5 minutes can help."
        }
    ]
    bot.add_tuning_examples(custom_examples)
    print("✓ Custom examples added\n")
    
    # Demo conversation
    print("-" * 70)
    print("Starting demo conversation...")
    print("-" * 70)
    
    test_messages = [
        "Hi, I've been feeling really down lately",
        "I just don't have motivation to do anything",
        "Maybe I should try going for a walk?",
        "That actually sounds helpful. What else can I do?"
    ]
    
    for i, msg in enumerate(test_messages, 1):
        print(f"\n[Turn {i}]")
        print(f"User: {msg}")
        print()
        
        try:
            response = bot.respond(msg)
            print(f"Assistant: {response}")
        except Exception as e:
            print(f"❌ Error: {e}")
            break
    
    print("\n" + "-" * 70)
    print("Demo complete!")
    print("-" * 70)
    
    # Show conversation history
    print("\n📝 Full Conversation History:")
    print("-" * 70)
    history = bot.get_conversation_history()
    for msg in history:
        role = msg.get('role', 'unknown').upper()
        content = msg.get('content', '')
        if role == 'SYSTEM':
            print(f"\n[{role}] (truncated)")
            print(content[:200] + "..." if len(content) > 200 else content)
        else:
            print(f"\n[{role}]")
            print(content)
    
    print("\n" + "=" * 70)
    print("✓ Demo finished successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
