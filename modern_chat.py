"""
Modern Ollama Chat Application
A beautiful Claude-like interface for local LLM models using Ollama
"""

import os
import json
import customtkinter as ctk
from tkinter import filedialog, messagebox, font
import tkinter as tk
from datetime import datetime
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
import threading
import queue
from PIL import Image, ImageTk
import re

# Load environment variables
load_dotenv()

# Configure appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", api_key: Optional[str] = None):
        """Initialize Ollama client"""
        self.base_url = base_url
        self.api_key = api_key or os.getenv("OLLAMA_API_KEY", "")
        self.model = os.getenv("MODEL_NAME", "llama3.2:3b")
        self.conversation_history = []
        
    def send_message(self, message: str, stream: bool = False) -> str:
        """Send a message to the Ollama model"""
        endpoint = f"{self.base_url}/api/generate"
        
        # Add message to history
        self.conversation_history.append({"role": "user", "content": message})
        
        # Prepare the prompt with conversation context
        context = self._build_context()
        
        payload = {
            "model": self.model,
            "prompt": context + f"\nUser: {message}\nAssistant: ",
            "stream": stream,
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
            assistant_response = result.get("response", "")
            
            # Add assistant response to history
            self.conversation_history.append({"role": "assistant", "content": assistant_response})
            
            return assistant_response
            
        except requests.exceptions.Timeout:
            return "⚠️ Response timeout - the model might be taking longer than usual. Please try again."
        except requests.exceptions.ConnectionError:
            return "❌ Cannot connect to Ollama. Please ensure Ollama is running (ollama serve)."
        except requests.exceptions.RequestException as e:
            return f"❌ Error: {str(e)}"
    
    def _build_context(self, max_messages: int = 10) -> str:
        """Build context from conversation history"""
        recent_history = self.conversation_history[-max_messages*2:] if len(self.conversation_history) > max_messages*2 else self.conversation_history[:-1]
        
        context = "You are a helpful AI assistant. Provide clear, concise, and friendly responses.\n\n"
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
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "model": self.model,
                "timestamp": datetime.now().isoformat(),
                "messages": self.conversation_history
            }, f, indent=2, ensure_ascii=False)
    
    def load_conversation(self, filepath: str):
        """Load conversation from a JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.conversation_history = data.get("messages", [])
            return data


class MessageBubble(ctk.CTkFrame):
    """Custom message bubble widget"""
    
    def __init__(self, parent, message: str, is_user: bool, timestamp: str):
        super().__init__(parent, fg_color="transparent")
        
        # Configure grid
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0)
        
        # Avatar and message positioning based on sender
        if is_user:
            # User message - right aligned
            # Empty space on left
            ctk.CTkLabel(self, text="").grid(row=0, column=0, sticky="ew")
            
            # Message container
            msg_frame = ctk.CTkFrame(self, fg_color="#1e5c8e", corner_radius=15)
            msg_frame.grid(row=0, column=1, padx=(50, 10), pady=5, sticky="e")
            
            # Avatar
            avatar_frame = ctk.CTkFrame(self, fg_color="#0084ff", width=35, height=35, corner_radius=18)
            avatar_frame.grid(row=0, column=2, padx=(0, 10), pady=5, sticky="e")
            avatar_frame.grid_propagate(False)
            
            avatar_label = ctk.CTkLabel(
                avatar_frame, 
                text="U", 
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="white"
            )
            avatar_label.place(relx=0.5, rely=0.5, anchor="center")
            
            text_color = "white"
        else:
            # AI message - left aligned
            # Avatar
            avatar_frame = ctk.CTkFrame(self, fg_color="#8b5cf6", width=35, height=35, corner_radius=18)
            avatar_frame.grid(row=0, column=0, padx=(10, 0), pady=5, sticky="w")
            avatar_frame.grid_propagate(False)
            
            avatar_label = ctk.CTkLabel(
                avatar_frame, 
                text="AI", 
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="white"
            )
            avatar_label.place(relx=0.5, rely=0.5, anchor="center")
            
            # Message container
            msg_frame = ctk.CTkFrame(self, fg_color=("gray85", "gray20"), corner_radius=15)
            msg_frame.grid(row=0, column=1, padx=(10, 50), pady=5, sticky="w")
            
            # Empty space on right
            ctk.CTkLabel(self, text="").grid(row=0, column=2, sticky="ew")
            
            text_color = ("gray10", "gray90")
        
        # Message content
        msg_content = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            text_color=text_color,
            wraplength=500,
            justify="left",
            anchor="w"
        )
        msg_content.pack(padx=15, pady=10)
        
        # Timestamp
        time_label = ctk.CTkLabel(
            self,
            text=timestamp,
            font=ctk.CTkFont(size=10),
            text_color=("gray50", "gray50")
        )
        if is_user:
            time_label.grid(row=1, column=1, padx=(0, 10), sticky="e")
        else:
            time_label.grid(row=1, column=1, padx=(50, 0), sticky="w")


class ModernChatApp:
    """Modern Chat Application with Claude-like UI"""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("AI Chat Assistant")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # Set icon (optional)
        # self.root.iconbitmap("icon.ico")
        
        # Initialize Ollama client
        self.client = OllamaClient()
        
        # Message queue for threading
        self.message_queue = queue.Queue()
        
        # Track if we're waiting for response
        self.waiting_for_response = False
        
        # Setup UI
        self._setup_ui()
        
        # Start checking message queue
        self.root.after(100, self._check_message_queue)
        
        # Bind keyboard shortcuts
        self.root.bind('<Control-n>', lambda e: self._new_chat())
        self.root.bind('<Control-o>', lambda e: self._load_chat())
        self.root.bind('<Control-s>', lambda e: self._save_chat())
        
        # Display welcome message
        self._add_message_bubble(
            "Hello! I'm your AI assistant powered by Ollama. How can I help you today? 🚀",
            False
        )
        
        # Focus on input
        self.input_field.focus()
        
    def _setup_ui(self):
        """Setup the user interface"""
        
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=0)  # Sidebar
        self.root.grid_columnconfigure(1, weight=1)  # Main content
        
        # Create sidebar
        self._create_sidebar()
        
        # Create main chat area
        self._create_chat_area()
        
    def _create_sidebar(self):
        """Create the sidebar with controls"""
        sidebar = ctk.CTkFrame(self.root, width=200, corner_radius=0, fg_color=("gray95", "gray10"))
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        # Logo/Title
        title_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        title_frame.pack(pady=20, padx=20, fill="x")
        
        app_title = ctk.CTkLabel(
            title_frame,
            text="🤖 AI Chat",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        app_title.pack()
        
        model_label = ctk.CTkLabel(
            title_frame,
            text=f"Model: {self.client.model}",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60")
        )
        model_label.pack(pady=(5, 0))
        
        # New Chat button
        new_chat_btn = ctk.CTkButton(
            sidebar,
            text="✨ New Chat",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            corner_radius=10,
            command=self._new_chat,
            fg_color="#0084ff",
            hover_color="#0066cc"
        )
        new_chat_btn.pack(pady=10, padx=20, fill="x")
        
        # Separator
        separator = ctk.CTkFrame(sidebar, height=2, fg_color=("gray80", "gray30"))
        separator.pack(fill="x", padx=20, pady=10)
        
        # Action buttons frame
        actions_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        actions_frame.pack(pady=10, padx=20, fill="x")
        
        # Save Chat button
        save_btn = ctk.CTkButton(
            actions_frame,
            text="💾 Save Chat",
            font=ctk.CTkFont(size=13),
            height=35,
            corner_radius=8,
            command=self._save_chat,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray35")
        )
        save_btn.pack(pady=5, fill="x")
        
        # Load Chat button
        load_btn = ctk.CTkButton(
            actions_frame,
            text="📁 Load Chat",
            font=ctk.CTkFont(size=13),
            height=35,
            corner_radius=8,
            command=self._load_chat,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray35")
        )
        load_btn.pack(pady=5, fill="x")
        
        # Clear Chat button
        clear_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️ Clear History",
            font=ctk.CTkFont(size=13),
            height=35,
            corner_radius=8,
            command=self._clear_chat,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray35")
        )
        clear_btn.pack(pady=5, fill="x")
        
        # Settings section at bottom
        settings_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        settings_frame.pack(side="bottom", pady=20, padx=20, fill="x")
        
        # Theme toggle
        self.theme_var = ctk.StringVar(value="dark")
        theme_switch = ctk.CTkSwitch(
            settings_frame,
            text="Dark Mode",
            font=ctk.CTkFont(size=12),
            command=self._toggle_theme,
            variable=self.theme_var,
            onvalue="dark",
            offvalue="light"
        )
        theme_switch.pack(pady=5)
        
        # Status indicator
        self.status_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        self.status_frame.pack(pady=10, fill="x")
        
        self.status_indicator = ctk.CTkLabel(
            self.status_frame,
            text="● Connected",
            font=ctk.CTkFont(size=11),
            text_color="green"
        )
        self.status_indicator.pack()
        
    def _create_chat_area(self):
        """Create the main chat area"""
        # Main container
        main_container = ctk.CTkFrame(self.root, fg_color=("gray98", "gray14"))
        main_container.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Chat messages area with scrollbar
        chat_container = ctk.CTkFrame(main_container, fg_color="transparent")
        chat_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=(20, 10))
        chat_container.grid_rowconfigure(0, weight=1)
        chat_container.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame for messages
        self.chat_scroll = ctk.CTkScrollableFrame(
            chat_container,
            fg_color="transparent",
            scrollbar_button_color=("gray70", "gray30"),
            scrollbar_button_hover_color=("gray60", "gray40")
        )
        self.chat_scroll.grid(row=0, column=0, sticky="nsew")
        self.chat_scroll.grid_columnconfigure(0, weight=1)
        
        # Input area
        input_container = ctk.CTkFrame(main_container, fg_color="transparent", height=100)
        input_container.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        input_container.grid_columnconfigure(0, weight=1)
        input_container.grid_propagate(False)
        
        # Input frame with border
        input_frame = ctk.CTkFrame(
            input_container,
            fg_color=("white", "gray20"),
            border_color=("gray70", "gray30"),
            border_width=1,
            corner_radius=15
        )
        input_frame.grid(row=0, column=0, sticky="ew", pady=10)
        input_frame.grid_columnconfigure(0, weight=1)
        
        # Multi-line input field
        self.input_field = ctk.CTkTextbox(
            input_frame,
            height=60,
            font=ctk.CTkFont(size=14),
            fg_color="transparent",
            wrap="word"
        )
        self.input_field.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        
        # Send button
        self.send_btn = ctk.CTkButton(
            input_frame,
            text="Send",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=80,
            height=35,
            corner_radius=10,
            command=self._send_message,
            fg_color="#0084ff",
            hover_color="#0066cc"
        )
        self.send_btn.grid(row=0, column=1, padx=(0, 10), pady=10)
        
        # Bind Enter key to send (Shift+Enter for new line)
        self.input_field.bind("<Return>", self._handle_enter)
        
        # Character counter
        self.char_counter = ctk.CTkLabel(
            input_container,
            text="0 / 2000",
            font=ctk.CTkFont(size=10),
            text_color=("gray50", "gray60")
        )
        self.char_counter.grid(row=1, column=0, sticky="w", padx=5)
        
        # Bind input change event
        self.input_field.bind("<KeyRelease>", self._update_char_counter)
        
    def _handle_enter(self, event):
        """Handle Enter key press"""
        if not event.state & 0x1:  # Check if Shift is not pressed
            self._send_message()
            return "break"  # Prevent default behavior
        
    def _update_char_counter(self, event=None):
        """Update character counter"""
        text = self.input_field.get("1.0", "end-1c")
        count = len(text)
        self.char_counter.configure(text=f"{count} / 2000")
        if count > 2000:
            self.char_counter.configure(text_color="red")
        else:
            self.char_counter.configure(text_color=("gray50", "gray60"))
    
    def _add_message_bubble(self, message: str, is_user: bool):
        """Add a message bubble to the chat"""
        timestamp = datetime.now().strftime("%I:%M %p")
        bubble = MessageBubble(self.chat_scroll, message, is_user, timestamp)
        bubble.grid(sticky="ew", padx=10, pady=5)
        bubble.grid_columnconfigure(1, weight=1)
        
        # Auto-scroll to bottom
        self.root.after(100, lambda: self.chat_scroll._parent_canvas.yview_moveto(1.0))
    
    def _send_message(self):
        """Send message to Ollama"""
        message = self.input_field.get("1.0", "end-1c").strip()
        
        if not message or len(message) > 2000:
            return
        
        if self.waiting_for_response:
            return
        
        # Clear input field
        self.input_field.delete("1.0", "end")
        self._update_char_counter()
        
        # Display user message
        self._add_message_bubble(message, True)
        
        # Update status
        self.waiting_for_response = True
        self.status_indicator.configure(text="● Thinking...", text_color="orange")
        self.send_btn.configure(state="disabled", text="...")
        
        # Add thinking indicator
        self.thinking_bubble = MessageBubble(
            self.chat_scroll,
            "Thinking... 🤔",
            False,
            datetime.now().strftime("%I:%M %p")
        )
        self.thinking_bubble.grid(sticky="ew", padx=10, pady=5)
        self.thinking_bubble.grid_columnconfigure(1, weight=1)
        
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
                
                # Remove thinking bubble
                if hasattr(self, 'thinking_bubble'):
                    self.thinking_bubble.destroy()
                
                # Add response bubble
                self._add_message_bubble(message, sender == "user")
                
                # Re-enable input
                self.waiting_for_response = False
                self.status_indicator.configure(text="● Connected", text_color="green")
                self.send_btn.configure(state="normal", text="Send")
                self.input_field.focus()
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self._check_message_queue)
    
    def _new_chat(self):
        """Start a new chat"""
        if self.waiting_for_response:
            return
            
        if len(self.client.conversation_history) > 0:
            result = messagebox.askyesno(
                "New Chat",
                "Start a new conversation? Current chat will be cleared.",
                icon='question'
            )
            if not result:
                return
        
        # Clear conversation
        self.client.clear_history()
        
        # Clear chat display
        for widget in self.chat_scroll.winfo_children():
            widget.destroy()
        
        # Show welcome message
        self._add_message_bubble(
            "New conversation started! How can I help you? 🚀",
            False
        )
    
    def _clear_chat(self):
        """Clear the chat display and history"""
        if self.waiting_for_response:
            return
            
        if messagebox.askyesno("Clear History", "Clear all conversation history?"):
            self.client.clear_history()
            for widget in self.chat_scroll.winfo_children():
                widget.destroy()
            self._add_message_bubble("Chat history cleared. How can I help you?", False)
    
    def _save_chat(self):
        """Save chat history to file"""
        if self.waiting_for_response:
            return
            
        if len(self.client.conversation_history) == 0:
            messagebox.showinfo("No Content", "No conversation to save.")
            return
            
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if filepath:
            try:
                self.client.save_conversation(filepath)
                messagebox.showinfo("Success", f"Chat saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save chat: {str(e)}")
    
    def _load_chat(self):
        """Load chat history from file"""
        if self.waiting_for_response:
            return
            
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                data = self.client.load_conversation(filepath)
                
                # Clear current display
                for widget in self.chat_scroll.winfo_children():
                    widget.destroy()
                
                # Display loaded messages
                for msg in data.get("messages", []):
                    self._add_message_bubble(
                        msg["content"],
                        msg["role"] == "user"
                    )
                
                messagebox.showinfo("Success", "Chat loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load chat: {str(e)}")
    
    def _toggle_theme(self):
        """Toggle between light and dark theme"""
        if self.theme_var.get() == "dark":
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
    
    def run(self):
        """Start the application"""
        self.root.mainloop()


def main():
    """Main entry point"""
    app = ModernChatApp()
    app.run()


if __name__ == "__main__":
    main()
