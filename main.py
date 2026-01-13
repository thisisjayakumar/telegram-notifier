import pandas as pd
import requests
import json
import os
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Configuration from environment variables
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')
GOOGLE_SHEET_URL = os.environ.get('GOOGLE_SHEET_URL')  # Optional
TRACKING_FILE = "sent_records.json"

def load_sent_records():
    """Load the list of already sent record IDs"""
    if os.path.exists(TRACKING_FILE):
        with open(TRACKING_FILE, 'r') as f:
            return json.load(f)
    return []

def save_sent_records(records):
    """Save the list of sent record IDs"""
    with open(TRACKING_FILE, 'w') as f:
        json.dump(records, f)

def send_telegram_message(bot_token, chat_id, message):
    """Send a message to Telegram"""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }
    response = requests.post(url, data=data)
    return response.json()

def send_telegram_photo(bot_token, chat_id, photo_url, caption):
    """Send a photo to Telegram"""
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
    data = {
        "chat_id": chat_id,
        "photo": photo_url,
        "caption": caption,
        "parse_mode": "HTML"
    }
    response = requests.post(url, data=data)
    return response.json()

def format_message(row):
    """Format the row data into a nice message"""
    message = f"""
📋 <b>New Form Response</b>
━━━━━━━━━━━━━━━━━━━━
👤 <b>Name:</b> {row.get('Name', 'N/A')}
📧 <b>Email:</b> {row.get('Email Address', 'N/A')}
📱 <b>Phone:</b> {row.get('Phone Number', 'N/A')}
🏠 <b>Address:</b> {row.get('Address', 'N/A')}
🆔 <b>Voter ID:</b> {row.get('Voter ID Number', 'N/A')}
━━━━━━━━━━━━━━━━━━━━
⏰ <i>Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>
"""
    return message.strip()

def create_record_id(row):
    """Create a unique ID for each record"""
    email = str(row.get('Email Address', ''))
    voter_id = str(row.get('Voter ID Number', ''))
    return f"{email}_{voter_id}"

def read_from_google_sheets():
    """Read data from Google Sheets"""
    try:
        # Use credentials from environment variable
        creds_dict = json.loads(os.environ.get('GOOGLE_CREDENTIALS', '{}'))
        scope = ['https://spreadsheets.google.com/feeds',
                 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
        client = gspread.authorize(creds)
        
        # Open the sheet
        sheet = client.open_by_url(GOOGLE_SHEET_URL).sheet1
        data = sheet.get_all_records()
        return pd.DataFrame(data)
    except Exception as e:
        print(f"Error reading Google Sheets: {e}")
        return None

def process_and_send():
    """Main function to process and send to Telegram"""
    try:
        # Read data from Google Sheets
        df = read_from_google_sheets()
        
        if df is None or df.empty:
            print("No data to process")
            return
        
        # Load already sent records
        sent_records = load_sent_records()
        
        # Track new records sent
        new_records = []
        count = 0
        
        # Process each row
        for index, row in df.iterrows():
            record_id = create_record_id(row)
            
            # Skip if already sent
            if record_id in sent_records:
                continue
            
            # Format and send message
            message = format_message(row)
            
            # Check if there's a photo link
            photo_link = row.get('Photo Passport Size', '')
            
            if pd.notna(photo_link) and str(photo_link).strip():
                # Send photo with caption
                result = send_telegram_photo(
                    TELEGRAM_BOT_TOKEN, 
                    TELEGRAM_CHAT_ID, 
                    str(photo_link).strip(),
                    message
                )
            else:
                # Send just the message
                result = send_telegram_message(
                    TELEGRAM_BOT_TOKEN, 
                    TELEGRAM_CHAT_ID, 
                    message
                )
            
            if result.get('ok'):
                new_records.append(record_id)
                count += 1
                print(f"✓ Sent record {index + 1}: {row.get('Name', 'Unknown')}")
            else:
                print(f"✗ Failed to send record {index + 1}: {result.get('description', 'Unknown error')}")
        
        # Update sent records
        if new_records:
            sent_records.extend(new_records)
            save_sent_records(sent_records)
        
        print(f"\n✅ Process complete! Sent {count} new records.")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    process_and_send()