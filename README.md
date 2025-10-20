# Classic Claude AI Personal Assistant Wrapper

A clean, simple, and elegant Python wrapper for creating a personal assistant powered by Claude AI. This classic implementation provides an interactive command-line interface for natural conversations with Claude.

## Features

- Interactive chat interface with streaming responses
- Conversation history management
- Save conversations to files
- Simple command system
- Clean, readable code
- Easy to customize and extend

## Prerequisites

- Python 3.7 or higher
- An Anthropic API key ([Get one here](https://console.anthropic.com/settings/keys))

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd classicwrapper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your API key:

**Option 1: Environment variable**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

**Option 2: .env file**
```bash
cp .env.example .env
# Edit .env and add your API key
```

## Usage

### Interactive Mode

Run the assistant in interactive mode:

```bash
python claude_assistant.py
```

You'll see a welcome screen and can start chatting immediately.

### Available Commands

While chatting, you can use these commands:

- `/help` - Show help message and available commands
- `/clear` - Clear conversation history (start fresh)
- `/history` - Display the full conversation history
- `/save` - Save the current conversation to a file
- `/quit` or `/exit` - Exit the assistant

### Example Session

```
You: Hello! What can you help me with?

Claude: Hello! I'm Claude, an AI assistant created by Anthropic. I can help you with a wide variety of tasks...

You: Can you explain what a binary search tree is?

Claude: Certainly! A binary search tree (BST) is a fundamental data structure...

You: /save
💾 Conversation saved to conversation_20241020_141530.txt

You: /quit
👋 Goodbye!
```

## Programmatic Usage

You can also use the `ClaudeAssistant` class in your own Python scripts:

```python
from claude_assistant import ClaudeAssistant

# Initialize the assistant
assistant = ClaudeAssistant(api_key="your-api-key")

# Customize the system prompt (optional)
assistant.set_system_prompt("You are a helpful coding assistant.")

# Chat with Claude
response = assistant.chat("Hello, Claude!", stream=False)
print(response)

# Continue the conversation
response = assistant.chat("What's the capital of France?", stream=False)
print(response)

# Save the conversation
assistant.save_conversation("my_conversation.txt")
```

## Customization

### Change the Model

You can specify a different Claude model when initializing:

```python
assistant = ClaudeAssistant(model="claude-3-opus-20240229")
```

Available models:
- `claude-3-5-sonnet-20241022` (default, best balance)
- `claude-3-opus-20240229` (most capable)
- `claude-3-haiku-20240307` (fastest)

### Custom System Prompt

Customize Claude's behavior with a system prompt:

```python
assistant = ClaudeAssistant()
assistant.set_system_prompt("""
You are a Python programming expert specializing in data science.
You provide clear, concise code examples and explanations.
""")
```

## File Structure

```
classicwrapper/
├── claude_assistant.py   # Main assistant implementation
├── requirements.txt      # Python dependencies
├── .env.example         # Example environment configuration
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## API Key Security

- Never commit your `.env` file or API keys to version control
- The `.gitignore` file is configured to exclude `.env` files
- Keep your API key secure and don't share it publicly

## Contributing

Feel free to fork this repository and customize it for your needs. Some ideas for extensions:

- Add support for file uploads and image analysis
- Implement conversation management (multiple saved conversations)
- Add voice input/output
- Create a GUI interface
- Add support for function calling/tools

## License

This project is open source and available for personal and educational use.

## Acknowledgments

Built with the [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
