# Gemini Chatbot

A simple, elegant chatbot web application powered by Google's Gemini API.

## Features

- 💬 Real-time chat interface
- 🎨 Modern, responsive design
- 🚀 Fast responses from Gemini AI
- 🔒 Secure API key handling
- ⌨️ Keyboard support (Enter to send)

## Project Structure

```
chatbot-app/
├── app.py                 # Flask backend
├── requirements.txt       # Python dependencies
├── .env.example          # Example environment variables
├── .gitignore            # Git ignore file
├── README.md             # This file
├── templates/
│   └── index.html        # Chat UI template
└── static/
    ├── style.css         # Styling
    └── script.js         # Frontend logic
```

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key (free tier available)

## Setup Instructions

### 1. Get a Google Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Get API Key"
3. Create a new API key in Google Cloud
4. Copy the API key

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Open `.env` and add your API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### 4. Run the Application

```bash
python app.py
```

The app will start at `http://127.0.0.1:5000`

## Usage

1. Open your browser and go to `http://localhost:5000`
2. Type your message in the input field
3. Press Enter or click the Send button
4. The chatbot will respond with AI-generated content

## File Descriptions

### Backend (Python)

- **app.py**: Flask application that:
  - Serves the HTML/CSS/JS frontend
  - Handles chat API requests
  - Communicates with Google Gemini API
  - Manages error handling and responses

### Frontend (HTML/CSS/JavaScript)

- **index.html**: Chat interface template with message display area and input form
- **style.css**: Modern gradient styling with animations and responsive design
- **script.js**: Handles user input, sends requests to backend, and updates the chat display

## Customization

### Change Model
In `app.py`, modify the model selection:
```python
model = genai.GenerativeModel('gemini-pro')  # or 'gemini-pro-vision' for images
```

### Adjust UI Colors
Edit the gradient colors in `static/style.css`:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Add Conversation History
To maintain conversation context, modify `app.py` to use `genai.ChatSession`:
```python
chat = model.start_chat(history=[])
response = chat.send_message(user_message)
```

## Troubleshooting

### API Key Error
- Ensure `.env` file exists and contains `GEMINI_API_KEY=your_key`
- Verify the API key is correct at [Google AI Studio](https://makersuite.google.com/app/apikey)

### Connection Refused
- Make sure Flask is running (`python app.py`)
- Check that port 5000 is not in use
- Try a different port by modifying `app.py`: `app.run(port=5001)`

### No Response from Bot
- Check browser console for errors (F12)
- Check Flask console for error messages
- Ensure internet connection is active
- Verify Gemini API quota is not exceeded

## Security Notes

- Never commit `.env` files to version control
- Keep your API key private
- Use environment variables for all sensitive data
- Consider adding rate limiting for production use

## Future Enhancements

- Add conversation history persistence
- Implement user authentication
- Add message search functionality
- Support for different AI models
- File upload capabilities
- Dark mode toggle

## License

This project is open source and available under the MIT License.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review [Google Gemini API Documentation](https://ai.google.dev/)
3. Check [Flask Documentation](https://flask.palletsprojects.com/)
