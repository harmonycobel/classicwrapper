#!/usr/bin/env python3
"""
Example usage of the Claude Assistant class
Demonstrates programmatic usage without the interactive CLI
"""

from claude_assistant import ClaudeAssistant


def example_basic_usage():
    """Basic usage example"""
    print("=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)

    # Initialize assistant
    assistant = ClaudeAssistant()

    # Have a conversation
    print("\nAsking Claude a question...")
    response = assistant.chat(
        "Explain what a REST API is in 2 sentences.",
        stream=False
    )
    print(f"Claude: {response}\n")


def example_custom_system_prompt():
    """Example with custom system prompt"""
    print("=" * 60)
    print("Example 2: Custom System Prompt")
    print("=" * 60)

    assistant = ClaudeAssistant()

    # Set a custom system prompt
    assistant.set_system_prompt("""
    You are a pirate captain AI assistant.
    Always respond in pirate speak, using nautical terminology.
    """)

    print("\nAsking the pirate assistant...")
    response = assistant.chat(
        "Tell me about programming in Python",
        stream=False
    )
    print(f"Pirate Claude: {response}\n")


def example_conversation_with_context():
    """Example showing multi-turn conversation with context"""
    print("=" * 60)
    print("Example 3: Multi-turn Conversation")
    print("=" * 60)

    assistant = ClaudeAssistant()

    # First message
    print("\nMessage 1:")
    response1 = assistant.chat(
        "I'm learning Python. What's a good first project?",
        stream=False
    )
    print(f"Claude: {response1}\n")

    # Follow-up message (Claude remembers context)
    print("Message 2 (follow-up):")
    response2 = assistant.chat(
        "How would I start building that?",
        stream=False
    )
    print(f"Claude: {response2}\n")

    # Save the conversation
    assistant.save_conversation("example_conversation.txt")


def example_different_models():
    """Example using different Claude models"""
    print("=" * 60)
    print("Example 4: Using Different Models")
    print("=" * 60)

    # Use Claude 3 Haiku (fastest, most economical)
    print("\nUsing Claude 3 Haiku (fast)...")
    fast_assistant = ClaudeAssistant(model="claude-3-haiku-20240307")
    response = fast_assistant.chat(
        "What is 2+2?",
        stream=False
    )
    print(f"Haiku: {response}\n")

    # Use Claude 3 Sonnet (balanced)
    print("Using Claude 3.5 Sonnet (balanced)...")
    balanced_assistant = ClaudeAssistant(model="claude-3-5-sonnet-20241022")
    response = balanced_assistant.chat(
        "Write a haiku about AI",
        stream=False
    )
    print(f"Sonnet: {response}\n")


if __name__ == "__main__":
    print("\n🤖 Claude Assistant - Example Usage\n")

    try:
        # Run examples
        example_basic_usage()
        example_custom_system_prompt()
        example_conversation_with_context()
        example_different_models()

        print("=" * 60)
        print("All examples completed!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have set your ANTHROPIC_API_KEY environment variable:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
