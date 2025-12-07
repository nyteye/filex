const chatForm = document.getElementById('chatForm');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');
const tokenCount = document.getElementById('tokenCount');
const newChatBtn = document.getElementById('newChatBtn');
const jsonBtn = document.getElementById('jsonBtn');
const jsonModal = document.getElementById('jsonModal');
const modalCloseBtn = document.getElementById('modalCloseBtn');
const jsonCode = document.getElementById('jsonCode');
const copyJsonBtn = document.getElementById('copyJsonBtn');
const downloadJsonBtn = document.getElementById('downloadJsonBtn');

let totalTokens = 0;

// Auto-resize textarea
userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 200) + 'px';
});

// Handle form submission
chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const message = userInput.value.trim();
    if (!message) return;
    
    // Clear welcome message if this is the first message
    const welcomeMessage = document.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    // Add user message to chat
    addMessage(message, 'user');
    userInput.value = '';
    userInput.style.height = 'auto';
    
    // Update token count (rough estimation: ~4 characters per token)
    totalTokens += Math.ceil(message.length / 4);
    updateTokenCount();
    
    // Disable send button while waiting for response
    sendBtn.disabled = true;
    
    // Show typing indicator
    const typingId = showTypingIndicator();
    
    try {
        // Send message to backend
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });
        
        if (!response.ok) {
            throw new Error('Failed to get response from server');
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        // Add bot response to chat
        if (data.response) {
            addMessage(data.response, 'bot');
            
            // Update token count with response (rough estimation)
            totalTokens += Math.ceil(data.response.length / 4);
            updateTokenCount();
        } else {
            addMessage('Sorry, I could not process your request.', 'bot');
        }
    } catch (error) {
        console.error('Error:', error);
        removeTypingIndicator(typingId);
        addMessage('Sorry, there was an error communicating with the server.', 'bot');
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
});

function addMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = text;
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.id = 'typing-indicator';
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    
    for (let i = 0; i < 3; i++) {
        const dot = document.createElement('div');
        dot.className = 'typing-dot';
        typingDiv.appendChild(dot);
    }
    
    messageDiv.appendChild(typingDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv.id;
}

function removeTypingIndicator(typingId) {
    const typingElement = document.getElementById(typingId);
    if (typingElement) {
        typingElement.remove();
    }
}

function updateTokenCount() {
    tokenCount.textContent = totalTokens;
}

function startNewChat() {
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h1>Gemini Chat</h1>
            <p>Start a conversation with AI</p>
        </div>
    `;
    totalTokens = 0;
    updateTokenCount();
    userInput.value = '';
    userInput.style.height = 'auto';
    userInput.focus();
}

// New chat button
newChatBtn.addEventListener('click', startNewChat);

// JSON Viewer Events
jsonBtn.addEventListener('click', loadAndDisplayJSON);
modalCloseBtn.addEventListener('click', () => {
    jsonModal.classList.remove('show');
});

// Close modal when clicking outside
jsonModal.addEventListener('click', (e) => {
    if (e.target === jsonModal) {
        jsonModal.classList.remove('show');
    }
});

copyJsonBtn.addEventListener('click', async () => {
    const text = jsonCode.textContent;
    try {
        await navigator.clipboard.writeText(text);
        alert('JSON copied to clipboard!');
    } catch (err) {
        alert('Failed to copy JSON');
    }
});

downloadJsonBtn.addEventListener('click', async () => {
    try {
        const response = await fetch('/api/chat-history');
        const data = await response.json();
        
        // Create blob and download
        const jsonString = JSON.stringify(data, null, 2);
        const blob = new Blob([jsonString], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `data-${new Date().toISOString().slice(0, 10)}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Error:', error);
        alert('Error downloading JSON');
    }
});

async function loadAndDisplayJSON() {
    jsonModal.classList.add('show');
    jsonCode.textContent = 'Loading JSON data...';
    
    try {
        const response = await fetch('/api/chat-history');
        const data = await response.json();
        
        // Format JSON with pretty printing
        const formattedJSON = JSON.stringify(data, null, 2);
        jsonCode.textContent = formattedJSON;
    } catch (error) {
        console.error('Error:', error);
        jsonCode.textContent = 'Error loading JSON data:\n' + error.message;
    }
}

// Focus on input when page loads
userInput.focus();
