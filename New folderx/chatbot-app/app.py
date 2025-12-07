from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import os
from dotenv import load_dotenv
import time
import json
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please add it to your .env file.")

genai.configure(api_key=GEMINI_API_KEY)

# Initialize the model
model = genai.GenerativeModel('gemini-2.5-flash')

# Data file path
DATA_FILE = 'data.json'

# Statistics tracking
stats = {
    'total_requests': 0,
    'total_errors': 0,
    'total_tokens': 0
}

def load_chat_data():
    """Load existing chat data from JSON file"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return {'conversations': []}
    return {'conversations': []}

def save_chat_data(data):
    """Save chat data to JSON file"""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"[ERROR] Failed to save chat data: {str(e)}")
        return False

def add_chat_exchange(user_message, bot_response):
    """Add a chat exchange to the data.json file"""
    try:
        data = load_chat_data()
        
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'user': user_message,
            'assistant': bot_response,
            'tokens': (len(user_message) + len(bot_response)) // 4
        }
        
        data['conversations'].append(exchange)
        
        if save_chat_data(data):
            print(f"[SUCCESS] Chat exchange saved to {DATA_FILE}")
            return True
        return False
    except Exception as e:
        print(f"[ERROR] Failed to add chat exchange: {str(e)}")
        return False

@app.route('/')
def index():
    """Render the main chat interface"""
    print("[INFO] User accessed main chat interface")
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages and return AI responses"""
    stats['total_requests'] += 1
    request_id = stats['total_requests']
    
    try:
        data = request.get_json()
        print(f"\n[REQUEST #{request_id}] Received JSON data")
        
        if not data or 'message' not in data:
            print(f"[ERROR #{request_id}] No message provided in request")
            return jsonify({'error': 'No message provided'}), 400
        
        user_message = data['message'].strip()
        print(f"[REQUEST #{request_id}] User message: {user_message[:100]}...")
        
        if not user_message:
            print(f"[ERROR #{request_id}] Empty message received")
            return jsonify({'error': 'Empty message'}), 400
        
        # Record start time
        start_time = time.time()
        print(f"[REQUEST #{request_id}] Calling Gemini API...")
        
        # Get response from Gemini API
        response = model.generate_content(user_message)
        
        # Record end time
        elapsed_time = time.time() - start_time
        print(f"[REQUEST #{request_id}] API response received in {elapsed_time:.2f}s")
        
        # Extract the text from the response
        bot_response = response.text if response.text else "Sorry, I couldn't generate a response."
        print(f"[REQUEST #{request_id}] Response length: {len(bot_response)} characters")
        
        # Save chat exchange to data.json
        add_chat_exchange(user_message, bot_response)
        
        # Update statistics
        stats['total_tokens'] += (len(user_message) + len(bot_response)) // 4
        
        print(f"[SUCCESS #{request_id}] Response sent successfully")
        print(f"[STATS] Total Requests: {stats['total_requests']}, Total Errors: {stats['total_errors']}")
        
        return jsonify({'response': bot_response})
    
    except Exception as e:
        stats['total_errors'] += 1
        error_msg = str(e)
        print(f"[ERROR #{request_id}] Exception occurred: {error_msg}")
        print(f"[STATS] Total Requests: {stats['total_requests']}, Total Errors: {stats['total_errors']}")
        return jsonify({'error': f'An error occurred: {error_msg}'}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Return API statistics"""
    print("[INFO] Stats requested")
    return jsonify(stats)

@app.route('/api/chat-history', methods=['GET'])
def get_chat_history():
    """Return all chat conversations"""
    try:
        data = load_chat_data()
        total_chats = len(data.get('conversations', []))
        print(f"[INFO] Chat history requested - Total conversations: {total_chats}")
        return jsonify({
            'total_conversations': total_chats,
            'conversations': data.get('conversations', [])
        })
    except Exception as e:
        print(f"[ERROR] Failed to retrieve chat history: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat-history', methods=['DELETE'])
def clear_chat_history():
    """Clear all chat conversations"""
    try:
        empty_data = {'conversations': []}
        if save_chat_data(empty_data):
            print("[SUCCESS] Chat history cleared")
            return jsonify({'message': 'Chat history cleared successfully'})
        else:
            return jsonify({'error': 'Failed to clear chat history'}), 500
    except Exception as e:
        print(f"[ERROR] Failed to clear chat history: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat-history/<int:index>', methods=['GET'])
def get_single_conversation(index):
    """Return a specific conversation by index"""
    try:
        data = load_chat_data()
        conversations = data.get('conversations', [])
        
        if 0 <= index < len(conversations):
            return jsonify(conversations[index])
        else:
            return jsonify({'error': 'Conversation not found'}), 404
    except Exception as e:
        print(f"[ERROR] Failed to retrieve conversation: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Gemini Chatbot Server Starting...")
    print("=" * 50)
    print(f"Model: gemini-2.5-flash")
    print(f"Server: http://127.0.0.1:5000")
    print("=" * 50)
    # Run the Flask app in debug mode
    app.run(debug=True, host='127.0.0.1', port=5000)
