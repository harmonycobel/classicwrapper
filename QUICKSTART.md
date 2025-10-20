# Quick Start Guide

Get up and running with Claude Assistant in under 2 minutes!

## ⚠️ IMPORTANT: Terms of Service

**Before starting, you MUST:**
1. Read the complete Terms of Service ([TERMS_OF_SERVICE.md](TERMS_OF_SERVICE.md))
2. Accept the terms on first run
3. Understand you are responsible for ALL API costs
4. Be 18+ years old or age of majority

The software will automatically show the ToS on first run and require acceptance.

---

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` - Claude API client
- `colorama` - Colored terminal output
- `pyyaml` - Configuration management
- `python-dotenv` - Environment variables

## Step 2: Set Your API Key

**Option A: Environment Variable (Quick)**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

**Option B: .env File (Recommended)**
```bash
cp .env.example .env
nano .env  # or use your favorite editor
# Add your API key: ANTHROPIC_API_KEY=your-api-key-here
```

Get your API key from: https://console.anthropic.com/settings/keys

## Step 3: Accept Terms of Service

On first run, you'll see:
```
╔════════════════════════════════════════════════════════════════╗
║       FIRST TIME SETUP - TERMS OF SERVICE REQUIRED             ║
╚════════════════════════════════════════════════════════════════╝

[Terms of Service Summary Displayed]
[Complete Terms of Service Displayed]

Have you read and do you accept the complete Terms of Service?
Type 'accept' or 'yes' to accept, or 'no' to decline:
Your response: accept

✅ Terms of Service accepted. Thank you!
```

## Step 4: Choose Your Version

### Simple Version - Perfect for Beginners

```bash
# First run shows ToS
python claude_assistant.py
```

Features:
- Easy-to-use chat interface
- Basic commands (/help, /clear, /history, /save)
- Great for learning the basics

### Advanced Version - Full Power

```bash
python cli.py
```

Features:
- Colored output
- 7 built-in profiles (coder, creative, teacher, etc.)
- Image analysis
- Multiple conversation sessions
- Template library
- Export to JSON/Markdown/HTML
- Token tracking
- And much more!

## Step 4: Start Chatting!

**Simple Commands:**
```
You: Hello, Claude!
Claude: Hello! How can I help you today?

You: /help
[Shows available commands]

You: /save
💾 Conversation saved to conversation_20241020_123456.txt
```

**Advanced Commands:**
```
You: /profile coder
✅ Switched to profile: coder

You: /image screenshot.png What's in this image?
Claude: [Analyzes the image...]

You: /template code_review code="def hello(): print('hi')"
Claude: [Reviews your code...]

You: /export markdown
💾 Exported to conversation_20241020_123456.md

You: /stats
📊 Token Usage Statistics:
   Total Requests: 5
   Total Tokens: 1,234
   Estimated Cost: $0.0037
```

## Quick Examples

### Example 1: Basic Chat
```bash
python claude_assistant.py
> You: What is Python?
> Claude: [Explains Python...]
> You: /save
> You: /quit
```

### Example 2: Use a Profile
```bash
python cli.py --profile coder
> You: Write a function to reverse a string
> Claude: [Provides code with explanation...]
```

### Example 3: Analyze an Image
```bash
python cli.py
> You: /image photo.jpg Describe this image in detail
> Claude: [Describes the image...]
```

### Example 4: Use Templates
```bash
python cli.py
> You: /template brainstorm topic="AI startup ideas"
> Claude: [Lists 10+ creative ideas...]
```

### Example 5: Multiple Sessions
```bash
python cli.py
> You: /new work_project
✨ New session created: work_project

> You: Help me design an API
> Claude: [Helps with API design...]

> You: /new personal
> You: Suggest weekend activities
> Claude: [Suggests activities...]

> You: /session work_project
🔄 Switched to session: work_project
[Back to API discussion...]
```

## Programmatic Usage

Use in your Python scripts:

```python
from claude_assistant_advanced import AdvancedClaudeAssistant

# Initialize
assistant = AdvancedClaudeAssistant()

# Simple chat
response = assistant.chat("Explain async/await in Python")
print(response)

# Analyze an image
response = assistant.analyze_image("chart.png", "What does this chart show?")

# Use different profile
from config import ConfigManager
config = ConfigManager()
profile = config.get_profile("coder")

assistant = AdvancedClaudeAssistant(
    model=profile.model,
    temperature=profile.temperature
)
assistant.set_system_prompt(profile.system_prompt)

# Get token stats
stats = assistant.get_token_stats()
print(f"Total cost: ${stats['estimated_cost']:.4f}")
```

## Common Use Cases

### 1. Coding Assistant
```bash
python cli.py --profile coder
> /template code_review code="your code here"
> /template debug issue="error message" code="your code"
```

### 2. Writing Assistant
```bash
python cli.py --profile creative
> /template essay topic="AI ethics" length="500 words" tone="academic"
> /template email_draft topic="meeting request" tone="professional" recipient="team"
```

### 3. Learning Assistant
```bash
python cli.py --profile teacher
> Explain quantum computing
> /template explain_eli5 concept="blockchain"
```

### 4. Research Assistant
```bash
python cli.py --profile researcher
> Compare different machine learning frameworks
> /template pros_cons topic="remote work"
```

## Pro Tips

1. **Use profiles** - Switch profiles for different tasks
   ```bash
   /profile coder     # For programming
   /profile creative  # For writing
   /profile teacher   # For learning
   ```

2. **Manage sessions** - Keep different topics separate
   ```bash
   /new project_a
   /new project_b
   /sessions  # List all sessions
   ```

3. **Save important chats**
   ```bash
   /export markdown important_discussion.md
   /export html presentation.html
   ```

4. **Monitor costs**
   ```bash
   /stats  # Check token usage and estimated cost
   ```

5. **Use templates** - Save time with reusable prompts
   ```bash
   /templates  # See all available templates
   /template <name> key=value
   ```

## Troubleshooting

**Problem: "API key must be provided"**
```bash
export ANTHROPIC_API_KEY='your-key-here'
# Or check your .env file
```

**Problem: "Module not found"**
```bash
pip install -r requirements.txt
```

**Problem: Colors not working**
```bash
python cli.py --no-color
# Or: pip install colorama
```

**Problem: Permission denied**
```bash
chmod +x cli.py
chmod +x claude_assistant.py
```

## Next Steps

- 📖 Read [README.md](README.md) for basic features
- 🚀 Read [ADVANCED_README.md](ADVANCED_README.md) for all features
- 🧪 Run `python examples_advanced.py` to see demonstrations
- 🛠️ Customize profiles in `.claude/profiles.json`
- 📝 Add your own templates in `.claude/templates.json`

## Getting Help

**In the CLI:**
```bash
/help  # Shows all available commands
```

**List profiles:**
```bash
/profiles
```

**List templates:**
```bash
/templates
```

**Show current settings:**
```bash
/settings
```

## Have Fun!

You're all set! Start chatting with Claude and explore all the features.

```bash
python cli.py
```

Enjoy your new AI assistant! 🤖
