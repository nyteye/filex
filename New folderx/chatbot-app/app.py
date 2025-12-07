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

# API usage tracking for graphs
api_usage_data = []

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
        tokens_used = (len(user_message) + len(bot_response)) // 4
        stats['total_tokens'] += tokens_used
        
        # Track API usage for graph
        usage_entry = {
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'tokens': tokens_used,
            'response_time': round(elapsed_time * 1000, 2),  # Convert to milliseconds
            'success': True
        }
        api_usage_data.append(usage_entry)
        
        # Keep only last 100 entries for performance
        if len(api_usage_data) > 100:
            api_usage_data.pop(0)
        
        print(f"[SUCCESS #{request_id}] Response sent successfully")
        print(f"[STATS] Total Requests: {stats['total_requests']}, Total Errors: {stats['total_errors']}")
        
        return jsonify({'response': bot_response})
    
    except Exception as e:
        stats['total_errors'] += 1
        error_msg = str(e)
        
        # Track failed API usage
        usage_entry = {
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'tokens': 0,
            'response_time': 0,
            'success': False
        }
        api_usage_data.append(usage_entry)
        
        # Keep only last 100 entries for performance
        if len(api_usage_data) > 100:
            api_usage_data.pop(0)
        
        print(f"[ERROR #{request_id}] Exception occurred: {error_msg}")
        print(f"[STATS] Total Requests: {stats['total_requests']}, Total Errors: {stats['total_errors']}")
        return jsonify({'error': f'An error occurred: {error_msg}'}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Return API statistics"""
    print("[INFO] Stats requested")
    return jsonify(stats)

@app.route('/api/usage-data', methods=['GET'])
def get_usage_data():
    """Return API usage data for graphs"""
    try:
        # Calculate average response time
        successful_requests = [entry for entry in api_usage_data if entry['success']]
        avg_response_time = 0
        if successful_requests:
            avg_response_time = sum(entry['response_time'] for entry in successful_requests) / len(successful_requests)
        
        # Calculate success rate
        success_rate = 100
        if api_usage_data:
            successful = sum(1 for entry in api_usage_data if entry['success'])
            success_rate = round((successful / len(api_usage_data)) * 100, 1)
        
        return jsonify({
            'usage_data': api_usage_data,
            'stats': {
                'total_requests': stats['total_requests'],
                'total_tokens': stats['total_tokens'],
                'total_errors': stats['total_errors'],
                'avg_response_time': round(avg_response_time, 2),
                'success_rate': success_rate
            }
        })
    except Exception as e:
        print(f"[ERROR] Failed to retrieve usage data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/usage-data', methods=['DELETE'])
def reset_usage_data():
    """Reset API usage data"""
    try:
        global api_usage_data
        api_usage_data = []
        stats['total_requests'] = 0
        stats['total_errors'] = 0
        stats['total_tokens'] = 0
        print("[SUCCESS] Usage data reset")
        return jsonify({'message': 'Usage data reset successfully'})
    except Exception as e:
        print(f"[ERROR] Failed to reset usage data: {str(e)}")
        return jsonify({'error': str(e)}), 500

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

@app.route('/api/execute-python', methods=['POST'])
def execute_python():
    """Execute Python code safely (for debugger mode)"""
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({'error': 'No code provided'}), 400
        
        code = data['code']
        
        # Security: Block dangerous operations
        dangerous_keywords = [
            'import os', 'import sys', 'import subprocess', 'import shutil',
            'open(', '__import__', 'eval(', 'exec(', 'compile(',
            'file(', 'input(', 'raw_input(', 'execfile('
        ]
        
        code_lower = code.lower()
        for keyword in dangerous_keywords:
            if keyword.lower() in code_lower:
                return jsonify({
                    'error': f'Security: Blocked potentially dangerous operation: {keyword}'
                }), 403
        
        # Execute code in a restricted environment
        import io
        import contextlib
        
        # Capture stdout
        output_buffer = io.StringIO()
        
        try:
            with contextlib.redirect_stdout(output_buffer):
                # Execute the code
                exec(code, {'__builtins__': {}})
            
            output = output_buffer.getvalue()
            return jsonify({
                'output': output if output else 'Code executed successfully (no output)',
                'success': True
            })
        except Exception as e:
            return jsonify({
                'error': str(e),
                'output': output_buffer.getvalue(),
                'success': False
            }), 200  # Return 200 but with error in response
            
    except Exception as e:
        print(f"[ERROR] Python execution error: {str(e)}")
        return jsonify({'error': f'Execution error: {str(e)}'}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Gemini Chatbot Server Starting...")
    print("=" * 50)
    print(f"Model: gemini-2.5-flash")
    print(f"Server: http://127.0.0.1:5000")
    print("=" * 50)
    # Run the Flask app in debug mode
    app.run(debug=True, host='127.0.0.1', port=5000)
