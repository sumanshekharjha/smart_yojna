import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_health_check():
    """Test the root endpoint"""
    print_section("1. Health Check")
    
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_chat(user_id, message):
    """Test the chat endpoint"""
    print_section(f"2. Chat Test - '{message}'")
    
    payload = {
        "user_id": user_id,
        "message": message
    }
    
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    data = response.json()
    
    print(f"Status: {response.status_code}")
    print(f"\n📝 User: {message}")
    print(f"\n🤖 Bot Reply:\n{data['reply']}")
    print(f"\n🔐 Verification:\n{data['verification']}")
    
    return data

def test_blockchain_info():
    """Test blockchain info endpoint"""
    print_section("3. Blockchain Info")
    
    response = requests.get(f"{BASE_URL}/blockchain/info")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_user_history(user_id):
    """Test user history endpoint"""
    print_section(f"4. User History - {user_id}")
    
    response = requests.get(f"{BASE_URL}/blockchain/user/{user_id}")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_blockchain_verify():
    """Test blockchain verification"""
    print_section("5. Blockchain Integrity Check")
    
    response = requests.get(f"{BASE_URL}/blockchain/verify")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_stats():
    """Test stats endpoint"""
    print_section("6. System Statistics")
    
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def run_complete_test():
    """Run complete test suite"""
    print("\n" + "🚀" * 30)
    print("  GOVERNMENT SCHEMES CHATBOT - API TEST SUITE")
    print("🚀" * 30)
    
    try:
        # Test 1: Health check
        test_health_check()
        time.sleep(1)
        
        # Test 2: Multiple chat interactions
        user_id = "test_user_123"
        
        # English queries
        test_chat(user_id, "hello")
        time.sleep(1)
        
        test_chat(user_id, "schemes for women entrepreneurs")
        time.sleep(1)
        
        test_chat(user_id, "student scholarships")
        time.sleep(1)
        
        # Hindi query
        test_chat(user_id, "महिलाओं के लिए योजना")
        time.sleep(1)
        
        # Test 3: Blockchain info
        test_blockchain_info()
        time.sleep(1)
        
        # Test 4: User history
        test_user_history(user_id)
        time.sleep(1)
        
        # Test 5: Blockchain verification
        test_blockchain_verify()
        time.sleep(1)
        
        # Test 6: System stats
        test_stats()
        
        print_section("✅ ALL TESTS COMPLETED")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to server!")
        print("   Make sure the server is running: python Backend/server.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    run_complete_test()