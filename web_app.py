"""
Web-based Ollama Chat Application
A modern Claude-like web interface for local LLM models
"""

import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
import uuid
import io

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Store conversations in memory (in production, use a database)
conversations = {}
current_conversation_id = None


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", api_key: Optional[str] = None):
        """Initialize Ollama client"""
        self.base_url = base_url
        self.api_key = api_key or os.getenv("OLLAMA_API_KEY", "")
        self.model = os.getenv("MODEL_NAME", "llama3.2:3b")
        
    def send_message(self, message: str, conversation_history: List[Dict] = None) -> str:
        """Send a message to the Ollama model"""
        endpoint = f"{self.base_url}/api/generate"
        
        # Prepare the prompt with conversation context
        context = self._build_context(conversation_history or [])
        
        payload = {
            "model": self.model,
            "prompt": context + f"\nUser: {message}\nAssistant: ",
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
            }
        }
        
        # Add API key to headers if provided
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            response = requests.post(endpoint, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except requests.exceptions.Timeout:
            return "⚠️ Response timeout - the model might be taking longer than usual. Please try again."
        except requests.exceptions.ConnectionError:
            return "❌ Cannot connect to Ollama. Please ensure Ollama is running (ollama serve)."
        except requests.exceptions.RequestException as e:
            return f"❌ Error: {str(e)}"
    
    def _build_context(self, conversation_history: List[Dict], max_messages: int = 10) -> str:
        """Build context from conversation history"""
        recent_history = conversation_history[-max_messages*2:] if len(conversation_history) > max_messages*2 else conversation_history
        
        context = "You are a helpful AI assistant. Provide clear, concise, and friendly responses.\n\n"
        for msg in recent_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            context += f"{role}: {msg['content']}\n"
        
        return context


# Initialize Ollama client
client = OllamaClient()


@app.route('/')
def index():
    """Serve the main chat interface"""
    return render_template('index.html', model_name=client.model)


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.json
    message = data.get('message', '')
    conversation_id = data.get('conversation_id', str(uuid.uuid4()))
    
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    # Get or create conversation
    if conversation_id not in conversations:
        conversations[conversation_id] = []
    
    # Add user message to history
    conversations[conversation_id].append({
        'role': 'user',
        'content': message,
        'timestamp': datetime.now().isoformat()
    })
    
    # Get AI response
    response = client.send_message(message, conversations[conversation_id][:-1])
    
    # Add AI response to history
    conversations[conversation_id].append({
        'role': 'assistant',
        'content': response,
        'timestamp': datetime.now().isoformat()
    })
    
    return jsonify({
        'response': response,
        'conversation_id': conversation_id,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/new_conversation', methods=['POST'])
def new_conversation():
    """Start a new conversation"""
    conversation_id = str(uuid.uuid4())
    conversations[conversation_id] = []
    return jsonify({'conversation_id': conversation_id})


@app.route('/api/clear', methods=['POST'])
def clear_conversation():
    """Clear current conversation"""
    data = request.json
    conversation_id = data.get('conversation_id')
    
    if conversation_id in conversations:
        conversations[conversation_id] = []
    
    return jsonify({'success': True})


@app.route('/api/export', methods=['POST'])
def export_conversation():
    """Export conversation as JSON"""
    data = request.json
    conversation_id = data.get('conversation_id')
    
    if conversation_id not in conversations:
        return jsonify({'error': 'Conversation not found'}), 404
    
    export_data = {
        'model': client.model,
        'timestamp': datetime.now().isoformat(),
        'messages': conversations[conversation_id]
    }
    
    # Create JSON file in memory
    json_str = json.dumps(export_data, indent=2, ensure_ascii=False)
    mem = io.BytesIO()
    mem.write(json_str.encode('utf-8'))
    mem.seek(0)
    
    return send_file(
        mem,
        as_attachment=True,
        download_name=f'chat_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json',
        mimetype='application/json'
    )


@app.route('/api/status', methods=['GET'])
def status():
    """Check Ollama connection status"""
    try:
        response = requests.get(f"{client.base_url}/api/tags", timeout=2)
        if response.status_code == 200:
            return jsonify({'status': 'connected', 'model': client.model})
    except:
        pass
    
    return jsonify({'status': 'disconnected'}), 503


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print(f"Starting chat server with model: {client.model}")
    print("Access the chat interface at: http://localhost:5000")
    app.run(debug=True, port=5000)
