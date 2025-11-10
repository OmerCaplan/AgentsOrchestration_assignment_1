# Ollama Chat Application

A modern, elegant chat application for interacting with local LLM models through Ollama. Now with **three UI options**: Basic Tkinter, Modern CustomTkinter, and Web Interface!

## 🎨 UI Options

### Option 1: Modern CustomTkinter (Desktop) - RECOMMENDED
Beautiful dark-themed desktop app with Claude-like interface
```powershell
python modern_chat.py
```

### Option 2: Web Interface (Browser) - MOST MODERN
Professional web-based chat with real-time updates
```powershell
python web_app.py
# Open browser to http://localhost:5000
```

### Option 3: Basic Tkinter (Desktop) - SIMPLE
Original simple interface for basic functionality
```powershell
python main.py
```

## 📸 Screenshots

### Main Chat Interface
![Main Interface](screenshots/main_interface.png)
*The clean and intuitive chat interface with message history*

### Features in Action
![Chat Example](screenshots/chat_example.png)
*Example conversation showing user and AI interactions*

### File Operations
![Save/Load Dialog](screenshots/save_load.png)
*Save and load conversation functionality*

## 🚀 Features

- **Simple Chat Interface**: Clean, user-friendly GUI built with Tkinter
- **Conversation History**: Maintains context throughout the conversation
- **Save/Load Conversations**: Export and import chat sessions as JSON files
- **Clear Chat**: Reset conversation with a single click
- **Real-time Status Updates**: Visual feedback during AI processing
- **Threaded Responses**: Non-blocking UI while waiting for AI responses
- **Environment Configuration**: Secure API key management via .env file

## 📋 Requirements

- Python 3.8 or higher
- Windows 10 or higher
- Ollama installed and running locally
- UV package manager

## 🛠️ Installation

### Step 1: Install Ollama

```powershell
# For Windows:
# Download the installer from: https://ollama.com/download/windows
# Run the OllamaSetup.exe installer
# Ollama will start automatically after installation
```

### Step 2: Pull a Model

Open Command Prompt or PowerShell and run:
```powershell
# Pull the tinyllama model (recommended for this app)
ollama pull tinyllama

# Or choose another model:
# ollama pull llama3.2:1b
# ollama pull gemma:2b
```

### Step 3: Install UV Package Manager

Open PowerShell as Administrator and run:
```powershell
# Using the official installer:
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or using pip if you prefer:
pip install uv
```

### Step 4: Clone/Download the Project

```powershell
# Navigate to where you want to save the project
cd C:\Users\YourUsername\Documents

# If you have the files, navigate to the project directory:
cd ollama-chat-app
```

### Step 5: Create Virtual Environment with UV

```powershell
# Create a new virtual environment
uv venv

# Activate the virtual environment
# On Windows (PowerShell):
.venv\Scripts\activate

# On Windows (Command Prompt):
.venv\Scripts\activate.bat
```

### Step 6: Install Dependencies

```powershell
# Install all required packages
uv pip install -r requirements.txt

# Or install with development dependencies:
uv pip install -e ".[dev]"
```

### Step 7: Configure Environment Variables

```powershell
# Copy the example .env file
copy .env.example .env

# Edit .env file with notepad or your preferred editor
notepad .env

# Note: API key is optional for local Ollama usage
```

Your `.env` file should look like:
```env
OLLAMA_API_KEY=your_api_key_here  # Optional for local use
MODEL_NAME=tinyllama              # Change to your preferred model
```

### Step 8: Verify Ollama is Running

```powershell
# Check if Ollama is running (in PowerShell)
Invoke-RestMethod -Uri http://localhost:11434/api/tags

# Or using curl if you have it installed:
curl http://localhost:11434/api/tags

# You should see a JSON response with available models
```

## 🎮 Usage

### Running the Application

```powershell
# Make sure you're in the project directory with venv activated
# Activate virtual environment first:
.venv\Scripts\activate

# Then run the application:
python main.py
```

### Using the Chat Interface

1. **Start Chatting**: Type your message in the input field and press Enter or click Send
2. **Clear Chat**: Click "Clear Chat" to reset the conversation
3. **Save Conversation**: Click "Save Chat" to export the conversation as JSON
4. **Load Conversation**: Click "Load Chat" to import a previously saved conversation

### Keyboard Shortcuts

- `Enter`: Send message
- `Alt+F4` (Windows): Quit application
- `Ctrl+S`: Save conversation (when implemented)
- `Ctrl+O`: Load conversation (when implemented)

## 🧪 Running Tests

### Run All Tests

```powershell
# Run the test suite
python test_main.py

# Or use pytest for more detailed output
pytest test_main.py -v

# Run with coverage report
pytest test_main.py --cov=main --cov-report=html
```

### Expected Test Results

```
======================================================================
TEST SUMMARY
======================================================================
Tests run: 16
Failures: 0
Errors: 0
Success rate: 100.0%
```

### Test Coverage

The test suite covers:
- ✅ OllamaClient initialization and configuration
- ✅ Message sending and receiving
- ✅ Conversation history management
- ✅ Save/load functionality
- ✅ Error handling
- ✅ GUI component initialization
- ✅ User interaction simulation
- ✅ Threading and async operations

## 📁 Project Structure

```
ollama-chat-app/
│
├── main.py                 # Main application file
├── test_main.py           # Unit tests
├── requirements.txt       # Python dependencies
├── pyproject.toml        # Project configuration
├── .env.example          # Environment variable template
├── .env                  # Your local configuration (not in git)
├── README.md            # This file
├── PDR.md              # Product Requirements Document
└── screenshots/        # Application screenshots
    ├── main_interface.png
    └── chat_example.png
```

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OLLAMA_API_KEY` | API key for Ollama (future use) | None | No |
| `MODEL_NAME` | Name of the Ollama model to use | tinyllama | Yes |

### Supported Models

You can use any model available in your local Ollama installation:

- `tinyllama` - Smallest, fastest (1.1B parameters)
- `llama3.2:1b` - Very lightweight (1.3GB)
- `gemma:2b` - Small and efficient (1.7GB)
- `mistral` - More capable, larger model
- `llama2` - Full-featured model

## 🐛 Troubleshooting

### Common Issues and Solutions

#### 1. "Connection refused" error
```powershell
# Make sure Ollama is running:
# Check if Ollama service is running
ollama serve

# Or restart Ollama from the system tray icon
```

#### 2. "Model not found" error
```powershell
# Pull the model first:
ollama pull tinyllama
```

#### 3. PowerShell Script Execution Policy Error
```powershell
# If you get execution policy errors, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or run the activation directly:
& .venv\Scripts\Activate.ps1
```

#### 4. Tkinter not found
```powershell
# Tkinter should come with Python on Windows, but if missing:
# Reinstall Python from python.org with tkinter included
# Make sure to check "tcl/tk and IDLE" during installation
```

#### 5. UV installation fails
```powershell
# Alternative installation using pip:
pip install uv

# Or download the installer directly from:
# https://github.com/astral-sh/uv/releases
```

#### 6. Import errors
```powershell
# Ensure virtual environment is activated:
.venv\Scripts\activate  # PowerShell
# or
.venv\Scripts\activate.bat  # Command Prompt

# Reinstall dependencies:
uv pip install -r requirements.txt
```

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📜 License

This project is created for educational purposes as part of an LLMs and Multi-Agent Systems course.

## 🎯 Future Enhancements

- [ ] Add support for streaming responses
- [ ] Implement chat themes and customization
- [ ] Add markdown rendering in chat
- [ ] Support for multiple conversation tabs
- [ ] Integration with more LLM providers
- [ ] Voice input/output support
- [ ] Export conversations to different formats (PDF, Markdown)

## 💬 Interaction with AI for Application Creation

### Initial Requirements Discussion

**Prompt 1**: 
```
Hi, I have homework in the course LLMs and multi-agent. Can you help me?
```

**Prompt 2**:
```
I need to develop a program chat (like Claude ai) as a GUI or a desktop app.
This is the first assignment, so this needs to be simple. 
I will download an Ollama environment locally on my computer, and the GUI will work with this environment. 
We can choose any model we want to use, but we will start with the simplest one in Ollama. 
I want to write in Python, and for the front end, you can choose any language you want. 
Must Have: 
1. Using venv (Python Virtual Environment) 
2. Creating requirements.txt 
3. We must connect to the local model with an API key and not with a web application 
4. README documentation that includes: - Screenshots of the interface - Detailed installation instructions - Unit test with the expected outcome 
5. PDR (Product Requirements Document) 

Before we start, ask any questions that you have and any clarification you need. 
I am using MacBook :)
Thank you
```

**Prompt 3** (Clarifications):
```
Regarding the questions:
1. The API key will be provided in a .env file and will be the LLM API key that we want to use in order to send queries to LLMs using ollama.
2. Lets do tkinter
3. I don't have a preference
4. Allow everything you mentioned, except settings.
5. All of the above
6. You should create a standard one

More requirements:
1. Use uv as env manager.
2. Add this conversation to the README file under a section called "Interaction with AI for the application creation"
3. Tell me what do I need to install and how to run the app.
```

**Prompt 4**:
```
I'm using Windows, not Mac, change accordingly
```

### AI Assistant's Approach

The AI assistant proceeded to:
1. Ask clarifying questions about requirements and preferences
2. Create the main application file with Tkinter GUI
3. Implement the OllamaClient class for API communication
4. Add save/load functionality for conversations
5. Create comprehensive unit tests
6. Write complete documentation with Windows-specific instructions
7. Set up proper project structure with UV package manager
8. Later added Modern CustomTkinter and Web Interface options

### Key Design Decisions

1. **Tkinter for GUI**: Chosen for its simplicity and built-in availability in Python
2. **Threading**: Implemented to prevent UI freezing during API calls
3. **JSON format**: Used for conversation persistence
4. **Modular design**: Separated client logic from GUI for better testability
5. **Environment variables**: Used for secure configuration management
6. **Multiple UI Options**: Added Modern CustomTkinter and Flask web interface for better user experience

### Implementation Highlights

The assistant created a fully functional chat application with:
- Clean separation of concerns (MVC-like pattern)
- Comprehensive error handling
- Full test coverage
- Professional documentation
- User-friendly interface
- Three different UI options to suit different preferences

## 📞 Support

For issues or questions about this implementation, please contact us at caplanomer@gmail.com