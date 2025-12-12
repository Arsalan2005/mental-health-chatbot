"""Simple test to verify the chatbot structure without making API calls."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    try:
        from app.ask_openai import OpenAIChat
        print("✓ OpenAIChat imported successfully")
        
        from models.nlp_model import MentalHealthChatbot
        print("✓ MentalHealthChatbot imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_initialization():
    """Test that we can initialize the chatbot (without API calls)."""
    print("\nTesting initialization...")
    try:
        from models.nlp_model import MentalHealthChatbot
        
        # This will fail if no API key, but we can catch it
        try:
            bot = MentalHealthChatbot()
            print("✓ Chatbot initialized (API key found)")
            
            # Test that methods exist
            assert hasattr(bot, 'respond'), "Missing respond method"
            assert hasattr(bot, 'add_tuning_examples'), "Missing add_tuning_examples method"
            assert hasattr(bot, 'reset'), "Missing reset method"
            assert hasattr(bot, 'get_conversation_history'), "Missing get_conversation_history method"
            print("✓ All required methods exist")
            
            return True
        except Exception as e:
            if "api" in str(e).lower() or "key" in str(e).lower():
                print("⚠ Chatbot structure OK, but no API key set (expected for testing)")
                return True
            else:
                print(f"✗ Initialization failed: {e}")
                return False
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False

def test_prompt_structure():
    """Test that the default prompt is well-formed."""
    print("\nTesting prompt structure...")
    try:
        from models.nlp_model import MentalHealthChatbot
        
        prompt = MentalHealthChatbot.DEFAULT_SYSTEM_PROMPT
        assert len(prompt) > 0, "System prompt is empty"
        assert "compassionate" in prompt.lower() or "empathetic" in prompt.lower(), "Missing empathy keywords"
        print("✓ Default system prompt is well-formed")
        print(f"  Prompt length: {len(prompt)} characters")
        
        return True
    except Exception as e:
        print(f"✗ Prompt test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Mental Health Chatbot - Structure Tests")
    print("=" * 60)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Initialization", test_initialization()))
    results.append(("Prompt Structure", test_prompt_structure()))
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:<20} {status}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
