#!/usr/bin/env python3
"""
Advanced usage examples for Claude Assistant
Demonstrates tools, vision, sessions, and more
"""

from claude_assistant_advanced import AdvancedClaudeAssistant
from config import ConfigManager, AssistantProfile
import json
from datetime import datetime


def example_vision():
    """Example: Using vision to analyze images"""
    print("=" * 70)
    print("Example: Vision Capabilities")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Note: You would need actual image files for this to work
    print("\nTo use vision, provide image paths:")
    print("  response = assistant.chat(")
    print("      user_message='What is in this image?',")
    print("      images=['path/to/image.jpg']")
    print("  )")
    print()


def example_custom_tools():
    """Example: Adding custom tools that Claude can call"""
    print("=" * 70)
    print("Example: Custom Tools/Functions")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Define a calculator tool
    def calculator(operation: str, x: float, y: float) -> dict:
        """Perform basic calculations"""
        operations = {
            "add": x + y,
            "subtract": x - y,
            "multiply": x * y,
            "divide": x / y if y != 0 else "Error: Division by zero"
        }
        result = operations.get(operation, "Invalid operation")
        return {"result": result}

    # Add the tool
    assistant.add_tool(
        name="calculator",
        description="Perform basic arithmetic operations",
        input_schema={
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "The operation to perform"
                },
                "x": {"type": "number", "description": "First number"},
                "y": {"type": "number", "description": "Second number"}
            },
            "required": ["operation", "x", "y"]
        },
        handler=calculator
    )

    print("\n✅ Added calculator tool")
    print("Claude can now call this tool when needed!")
    print()


def example_multi_session():
    """Example: Managing multiple conversation sessions"""
    print("=" * 70)
    print("Example: Multiple Conversation Sessions")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Create different sessions for different topics
    print("\nCreating sessions for different projects...")

    assistant.new_session("python_project")
    print(f"Current session: {assistant.conversation_manager.current_session}")

    assistant.chat("Help me design a REST API", stream=False)

    # Switch to another session
    assistant.new_session("writing_project")
    print(f"Current session: {assistant.conversation_manager.current_session}")

    assistant.chat("Help me brainstorm blog post ideas", stream=False)

    # List all sessions
    print(f"\nAll sessions: {assistant.list_sessions()}")

    # Switch back to first session
    assistant.switch_session("python_project")
    print(f"Back to: {assistant.conversation_manager.current_session}")
    print()


def example_export_formats():
    """Example: Exporting conversations in different formats"""
    print("=" * 70)
    print("Example: Export Conversation Formats")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Have a brief conversation
    assistant.chat("What is Python?", stream=False)
    assistant.chat("What can I build with it?", stream=False)

    # Export in different formats
    print("\nExporting conversation...")

    json_file = assistant.export_conversation(format="json", filename="demo_export.json")
    md_file = assistant.export_conversation(format="markdown", filename="demo_export.md")
    html_file = assistant.export_conversation(format="html", filename="demo_export.html")

    print(f"\n✅ Exported to:")
    print(f"   - JSON: {json_file}")
    print(f"   - Markdown: {md_file}")
    print(f"   - HTML: {html_file}")
    print()


def example_token_tracking():
    """Example: Token usage tracking and cost estimation"""
    print("=" * 70)
    print("Example: Token Tracking & Cost Estimation")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant(enable_token_tracking=True)

    print("\nHaving a conversation with token tracking enabled...\n")

    # Have several exchanges
    assistant.chat("Explain quantum computing in one sentence", stream=False, show_tokens=True)
    assistant.chat("Now explain it in more detail", stream=False, show_tokens=True)

    # Get overall stats
    stats = assistant.get_token_stats()

    print("\n📊 Overall Statistics:")
    print(f"   Total Requests: {stats['requests']}")
    print(f"   Input Tokens:   {stats['total_input_tokens']:,}")
    print(f"   Output Tokens:  {stats['total_output_tokens']:,}")
    print(f"   Total Tokens:   {stats['total_tokens']:,}")
    print(f"   Estimated Cost: ${stats['estimated_cost']:.4f}")
    print()


def example_configuration_profiles():
    """Example: Using configuration profiles"""
    print("=" * 70)
    print("Example: Configuration Profiles")
    print("=" * 70)

    config = ConfigManager()

    # List available profiles
    print("\n📋 Available Profiles:")
    for name, description in config.list_profiles().items():
        print(f"   - {name}: {description}")

    # Use different profiles
    print("\n🔧 Using 'creative' profile for writing...")
    creative_profile = config.get_profile("creative")
    creative_assistant = AdvancedClaudeAssistant(
        model=creative_profile.model,
        temperature=creative_profile.temperature
    )
    creative_assistant.set_system_prompt(creative_profile.system_prompt)

    creative_assistant.chat("Write a creative opening line for a sci-fi story", stream=False)

    print("\n🔧 Using 'technical' profile for coding...")
    tech_profile = config.get_profile("technical")
    tech_assistant = AdvancedClaudeAssistant(
        model=tech_profile.model,
        temperature=tech_profile.temperature
    )
    tech_assistant.set_system_prompt(tech_profile.system_prompt)

    tech_assistant.chat("Explain binary search algorithm", stream=False)
    print()


def example_prompt_templates():
    """Example: Using prompt templates"""
    print("=" * 70)
    print("Example: Prompt Templates")
    print("=" * 70)

    config = ConfigManager()
    assistant = AdvancedClaudeAssistant()

    # List available templates
    print("\n📝 Available Templates:")
    for name in config.list_templates().keys():
        print(f"   - {name}")

    # Use a template
    print("\n📧 Using 'email_draft' template...")
    email_prompt = config.use_template(
        "email_draft",
        topic="quarterly team meeting",
        tone="professional and friendly",
        recipient="the engineering team"
    )

    if email_prompt:
        print(f"\nGenerated prompt:\n{email_prompt}\n")
        assistant.chat(email_prompt, stream=False)

    print("\n💡 Using 'brainstorm' template...")
    brainstorm_prompt = config.use_template(
        "brainstorm",
        topic="mobile app features for a fitness tracker"
    )

    if brainstorm_prompt:
        assistant.chat(brainstorm_prompt, stream=False)

    print()


def example_callbacks():
    """Example: Using callbacks for custom behavior"""
    print("=" * 70)
    print("Example: Message Callbacks")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Define callbacks
    def on_message_start():
        print("\n[Starting to generate response...]\n")

    def on_message_end(response):
        word_count = len(response.split())
        print(f"\n[Response complete: {word_count} words]")

    # Attach callbacks
    assistant.on_message_start = on_message_start
    assistant.on_message_end = on_message_end

    print("\nCallbacks will trigger before and after messages:\n")
    assistant.chat("Explain machine learning briefly", stream=False)
    print()


def example_custom_profile():
    """Example: Creating a custom profile"""
    print("=" * 70)
    print("Example: Custom Profile Creation")
    print("=" * 70)

    config = ConfigManager()

    # Create a custom profile
    custom_profile = AssistantProfile(
        name="my_assistant",
        model="claude-3-5-sonnet-20241022",
        max_tokens=2048,
        temperature=0.7,
        system_prompt="You are my personal assistant. You know I prefer concise answers with practical examples.",
        description="My customized personal assistant"
    )

    # Save the profile
    config.add_profile(custom_profile)
    print(f"\n✅ Created custom profile: {custom_profile.name}")

    # Use the custom profile
    assistant = AdvancedClaudeAssistant(
        model=custom_profile.model,
        max_tokens=custom_profile.max_tokens,
        temperature=custom_profile.temperature
    )
    assistant.set_system_prompt(custom_profile.system_prompt)

    print("\nUsing custom profile...")
    assistant.chat("Explain Docker", stream=False)
    print()


def example_conversation_search():
    """Example: Searching through conversation history"""
    print("=" * 70)
    print("Example: Conversation History Search")
    print("=" * 70)

    assistant = AdvancedClaudeAssistant()

    # Build up some conversation history
    topics = [
        "What is Python?",
        "What is JavaScript?",
        "What is Rust?",
        "Compare Python and JavaScript"
    ]

    print("\nBuilding conversation history...")
    for topic in topics:
        assistant.chat(topic, stream=False)

    # Get and search history
    history = assistant.conversation_manager.get_current_history()

    print(f"\nTotal messages: {len(history)}")

    # Search for messages containing specific terms
    search_term = "Python"
    matches = [
        msg for msg in history
        if search_term.lower() in str(msg.get("content", "")).lower()
    ]

    print(f"Messages mentioning '{search_term}': {len(matches)}")
    print()


def main():
    """Run all examples"""
    print("\n🤖 Advanced Claude Assistant - Examples\n")

    examples = [
        ("Vision Capabilities", example_vision),
        ("Custom Tools", example_custom_tools),
        ("Multiple Sessions", example_multi_session),
        ("Export Formats", example_export_formats),
        ("Token Tracking", example_token_tracking),
        ("Configuration Profiles", example_configuration_profiles),
        ("Prompt Templates", example_prompt_templates),
        ("Message Callbacks", example_callbacks),
        ("Custom Profiles", example_custom_profile),
        ("History Search", example_conversation_search),
    ]

    print("Available examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")

    print("\nRun examples:")
    print("  python examples_advanced.py <number>")
    print("  python examples_advanced.py all")
    print()

    import sys
    if len(sys.argv) > 1:
        arg = sys.argv[1]

        if arg.lower() == "all":
            for name, func in examples:
                try:
                    func()
                except Exception as e:
                    print(f"\n❌ Error in {name}: {e}\n")
        elif arg.isdigit():
            idx = int(arg) - 1
            if 0 <= idx < len(examples):
                name, func = examples[idx]
                try:
                    func()
                except Exception as e:
                    print(f"\n❌ Error: {e}\n")
            else:
                print("Invalid example number")
        else:
            print("Usage: python examples_advanced.py <number|all>")
    else:
        print("Select an example to run!")


if __name__ == "__main__":
    main()
