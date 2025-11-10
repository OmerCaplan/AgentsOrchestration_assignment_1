"""
Ollama Chat Application
A simple desktop chat interface for local LLM models using Ollama
"""

import os
import json
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
import threading
import queue

# Load environment variables
load_dotenv()


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", api_key: Optional[str] = None):
        """
        Initialize Ollama client
        
        Args:
            base_url: Base URL for Ollama API
            api_key: API key from environment (for future use/compatibility)
        """
        self.base_url = base_url
        self.api_key = api_key or os.getenv("OLLAMA_API_KEY", "")
        self.model = os.getenv("MODEL_NAME", "tinyllama")
        self.conversation_history = []
        
    def send_message(self, message: str, stream: bool = False) -> str:
        """
        Send a message to the Ollama model
        
        Args:
            message: User message
            stream: Whether to stream the response
            
        Returns:
            Model response
        """
        endpoint = f"{self.base_url}/api/generate"
        
        # Add message to history
        self.conversation_history.append({"role": "user", "content": message})
        
        # Prepare the prompt with conversation context
        context = self._build_context()
        
        payload = {
            "model": self.model,
            "prompt": context + f"\nUser: {message}\nAssistant: ",
            "stream": stream
        }
        
        # Add API key to headers if provided
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            response = requests.post(endpoint, json=payload, headers=headers)
            response.raise_for_status()
            
            result = response.json()
            assistant_response = result.get("response", "")
            
            # Add assistant response to history
            self.conversation_history.append({"role": "assistant", "content": assistant_response})
            
            return assistant_response
            
        except requests.exceptions.RequestException as e:
            error_msg = f"Error communicating with Ollama: {str(e)}"
            return error_msg
    
    def _build_context(self, max_messages: int = 10) -> str:
        """Build context from conversation history"""
        # Keep only the last max_messages exchanges
        recent_history = self.conversation_history[-max_messages*2:] if len(self.conversation_history) > max_messages*2 else self.conversation_history[:-1]
        
        context = "You are a helpful AI assistant. Here is the conversation so far:\n\n"
        for msg in recent_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            context += f"{role}: {msg['content']}\n"
        
        return context
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history
    
    def save_conversation(self, filepath: str):
        """Save conversation to a JSON file"""
        with open(filepath, 'w') as f:
            json.dump({
                "model": self.model,
                "timestamp": datetime.now().isoformat(),
                "messages": self.conversation_history
            }, f, indent=2)
    
    def load_conversation(self, filepath: str):
        """Load conversation from a JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
            self.conversation_history = data.get("messages", [])
            return data


class ChatApplication:
    """Main Chat Application GUI"""
    
    def __init__(self, root: tk.Tk):
        """Initialize the chat application"""
        self.root = root
        self.root.title("Ollama Chat Assistant")
        self.root.geometry("800x600")
        
        # Initialize Ollama client
        self.client = OllamaClient()
        
        # Message queue for threading
        self.message_queue = queue.Queue()
        
        # Setup UI
        self._setup_ui()
        
        # Start checking message queue
        self.root.after(100, self._check_message_queue)
        
        # Display welcome message
        self._display_message("assistant", "Hello! I'm your AI assistant powered by Ollama. How can I help you today?")
        
    def _setup_ui(self):
        """Setup the user interface"""
        # Configure style
        style = ttk.Style()
        style.theme_use('default')
        
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(1, weight=1)
        
        # Header with title and buttons
        header_frame = ttk.Frame(main_container)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        title_label = ttk.Label(header_frame, text="Chat with AI", font=('Arial', 16, 'bold'))
        title_label.pack(side=tk.LEFT)
        
        # Action buttons
        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side=tk.RIGHT)
        
        self.clear_btn = ttk.Button(button_frame, text="Clear Chat", command=self._clear_chat)
        self.clear_btn.pack(side=tk.LEFT, padx=2)
        
        self.save_btn = ttk.Button(button_frame, text="Save Chat", command=self._save_chat)
        self.save_btn.pack(side=tk.LEFT, padx=2)
        
        self.load_btn = ttk.Button(button_frame, text="Load Chat", command=self._load_chat)
        self.load_btn.pack(side=tk.LEFT, padx=2)
        
        # Chat display area
        self.chat_frame = ttk.Frame(main_container, relief=tk.SUNKEN, borderwidth=1)
        self.chat_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        self.chat_frame.columnconfigure(0, weight=1)
        self.chat_frame.rowconfigure(0, weight=1)
        
        # Chat text widget with scrollbar
        self.chat_display = scrolledtext.ScrolledText(
            self.chat_frame,
            wrap=tk.WORD,
            width=70,
            height=20,
            font=('Arial', 11),
            state=tk.DISABLED,
            background='#f0f0f0'
        )
        self.chat_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure tags for message styling
        self.chat_display.tag_config("user", foreground="#0066cc", font=('Arial', 11, 'bold'))
        self.chat_display.tag_config("assistant", foreground="#009900", font=('Arial', 11, 'bold'))
        self.chat_display.tag_config("error", foreground="#cc0000", font=('Arial', 11, 'italic'))
        self.chat_display.tag_config("timestamp", foreground="#666666", font=('Arial', 9))
        
        # Input area
        input_frame = ttk.Frame(main_container)
        input_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        input_frame.columnconfigure(0, weight=1)
        
        # Input text field
        self.input_field = ttk.Entry(input_frame, font=('Arial', 11))
        self.input_field.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        self.input_field.bind("<Return>", lambda e: self._send_message())
        self.input_field.focus()
        
        # Send button
        self.send_btn = ttk.Button(input_frame, text="Send", command=self._send_message)
        self.send_btn.grid(row=0, column=1)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_container, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
    def _display_message(self, sender: str, message: str, timestamp: Optional[str] = None):
        """Display a message in the chat window"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Add timestamp if not provided
        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Add newline if not at the beginning
        if self.chat_display.get("1.0", tk.END).strip():
            self.chat_display.insert(tk.END, "\n\n")
        
        # Insert timestamp
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        
        # Insert sender and message
        if sender == "user":
            self.chat_display.insert(tk.END, "You: ", "user")
        elif sender == "assistant":
            self.chat_display.insert(tk.END, "AI: ", "assistant")
        else:
            self.chat_display.insert(tk.END, "System: ", "error")
        
        self.chat_display.insert(tk.END, message)
        
        # Auto-scroll to bottom
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def _send_message(self):
        """Send message to Ollama"""
        message = self.input_field.get().strip()
        
        if not message:
            return
        
        # Clear input field
        self.input_field.delete(0, tk.END)
        
        # Display user message
        self._display_message("user", message)
        
        # Update status
        self.status_var.set("AI is thinking...")
        self.send_btn.config(state=tk.DISABLED)
        self.input_field.config(state=tk.DISABLED)
        
        # Send message in a separate thread
        thread = threading.Thread(target=self._process_message, args=(message,))
        thread.daemon = True
        thread.start()
    
    def _process_message(self, message: str):
        """Process message in a separate thread"""
        try:
            response = self.client.send_message(message)
            self.message_queue.put(("assistant", response))
        except Exception as e:
            self.message_queue.put(("error", f"Error: {str(e)}"))
    
    def _check_message_queue(self):
        """Check for new messages in the queue"""
        try:
            while True:
                sender, message = self.message_queue.get_nowait()
                self._display_message(sender, message)
                
                # Re-enable input
                self.status_var.set("Ready")
                self.send_btn.config(state=tk.NORMAL)
                self.input_field.config(state=tk.NORMAL)
                self.input_field.focus()
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self._check_message_queue)
    
    def _clear_chat(self):
        """Clear the chat display and history"""
        if messagebox.askyesno("Clear Chat", "Are you sure you want to clear the chat history?"):
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete("1.0", tk.END)
            self.chat_display.config(state=tk.DISABLED)
            self.client.clear_history()
            self._display_message("assistant", "Chat cleared. How can I help you?")
    
    def _save_chat(self):
        """Save chat history to file"""
        from tkinter import filedialog
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if filepath:
            try:
                self.client.save_conversation(filepath)
                messagebox.showinfo("Success", f"Chat saved to {os.path.basename(filepath)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save chat: {str(e)}")
    
    def _load_chat(self):
        """Load chat history from file"""
        from tkinter import filedialog
        
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                data = self.client.load_conversation(filepath)
                
                # Clear current display
                self.chat_display.config(state=tk.NORMAL)
                self.chat_display.delete("1.0", tk.END)
                self.chat_display.config(state=tk.DISABLED)
                
                # Display loaded messages
                for msg in data.get("messages", []):
                    role = "user" if msg["role"] == "user" else "assistant"
                    self._display_message(role, msg["content"])
                
                messagebox.showinfo("Success", f"Chat loaded from {os.path.basename(filepath)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load chat: {str(e)}")


def main():
    """Main entry point"""
    root = tk.Tk()
    app = ChatApplication(root)
    root.mainloop()


if __name__ == "__main__":
    main()
