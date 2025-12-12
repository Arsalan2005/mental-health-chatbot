"""Simple test script for the FastAPI microservice endpoints."""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint."""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


def test_chat():
    """Test chat endpoint."""
    print("Testing chat endpoint...")
    
    # First message (creates new session)
    data = {
        "text": "I'm feeling anxious about my presentation tomorrow"
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=data)
    result = response.json()
    
    print(f"Status: {response.status_code}")
    print(f"Response: {result['response']}")
    print(f"Session ID: {result['session_id']}\n")
    
    session_id = result['session_id']
    
    # Second message (continues conversation)
    data = {
        "text": "What can I do to calm down?",
        "session_id": session_id
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=data)
    result = response.json()
    
    print(f"Follow-up response: {result['response']}\n")
    
    return session_id


def test_history(session_id):
    """Test getting conversation history."""
    print("Testing conversation history...")
    response = requests.get(f"{BASE_URL}/api/chat/history/{session_id}")
    history = response.json()
    
    print(f"Status: {response.status_code}")
    print(f"Messages in history: {len(history['messages'])}")
    for msg in history['messages']:
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')[:100]  # Truncate for display
        print(f"  [{role}]: {content}...")
    print()


def test_reset(session_id):
    """Test session reset."""
    print("Testing session reset...")
    data = {"session_id": session_id}
    response = requests.post(f"{BASE_URL}/api/chat/reset", json=data)
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


def test_delete(session_id):
    """Test session deletion."""
    print("Testing session deletion...")
    response = requests.delete(f"{BASE_URL}/api/chat/session/{session_id}")
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


if __name__ == "__main__":
    print("=" * 70)
    print("FastAPI Microservice Test Suite")
    print("=" * 70)
    print("\nMake sure the service is running on http://localhost:8000\n")
    
    try:
        # Run tests
        test_health()
        session_id = test_chat()
        test_history(session_id)
        test_reset(session_id)
        test_delete(session_id)
        
        print("=" * 70)
        print("✓ All tests completed successfully!")
        print("=" * 70)
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the service.")
        print("Please start the service first:")
        print("  python api/main.py")
    except Exception as e:
        print(f"❌ Error: {e}")
