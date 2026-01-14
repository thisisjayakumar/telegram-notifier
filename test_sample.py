import requests

# Replace these with your actual values
TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = ""

def send_test_message():
    """Send a simple test message to Telegram"""
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    message = """
🤖 <b>Test Message</b>

✅ Bot is working!
✅ Connection successful!

This is a test message from your Python script.
    """
    
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    print("Sending test message...")
    print(f"Bot Token: {TELEGRAM_BOT_TOKEN[:10]}...")
    print(f"Chat ID: {TELEGRAM_CHAT_ID}")
    
    try:
        response = requests.post(url, data=data)
        result = response.json()
        
        if result.get('ok'):
            print("\n✅ SUCCESS! Message sent successfully!")
            print(f"Message ID: {result['result']['message_id']}")
            print("Check your Telegram now!")
        else:
            print("\n❌ FAILED! Error occurred:")
            print(f"Error Code: {result.get('error_code')}")
            print(f"Description: {result.get('description')}")
            
            # Common error solutions
            if result.get('error_code') == 400:
                print("\n💡 Tip: Check if your Chat ID is correct")
            elif result.get('error_code') == 401:
                print("\n💡 Tip: Your Bot Token might be incorrect")
            elif result.get('error_code') == 403:
                print("\n💡 Tip: Your friend needs to start a chat with the bot first!")
                print("   Ask them to search for your bot and click 'Start'")
        
        return result
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\n💡 Make sure you have 'requests' installed:")
        print("   pip install requests")
        return None

def test_with_photo():
    """Test sending a photo with caption"""
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    
    # Using a sample image URL
    photo_url = "https://picsum.photos/400/300"
    
    caption = """
📸 <b>Test Photo</b>

This is a test photo message.
Your form photos will appear like this!
    """
    
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "photo": photo_url,
        "caption": caption,
        "parse_mode": "HTML"
    }
    
    print("\n\nSending test photo...")
    
    try:
        response = requests.post(url, data=data)
        result = response.json()
        
        if result.get('ok'):
            print("✅ Photo sent successfully!")
        else:
            print(f"❌ Photo failed: {result.get('description')}")
            
        return result
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return None

if __name__ == "__main__":
    print("=" * 50)
    print("TELEGRAM BOT TEST")
    print("=" * 50)
    
    # Test 1: Simple message
    result1 = send_test_message()
    
    # Test 2: Photo (optional)
    if result1 and result1.get('ok'):
        user_input = input("\n\nDo you want to test sending a photo? (y/n): ")
        if user_input.lower() == 'y':
            test_with_photo()
    
    print("\n" + "=" * 50)
    print("TEST COMPLETE")
    print("=" * 50)