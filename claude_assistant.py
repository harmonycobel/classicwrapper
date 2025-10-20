#!/usr/bin/env python3
"""
Classic Claude AI Personal Assistant Wrapper
A simple, elegant interface for conversing with Claude AI
"""

import anthropic
import os
import sys
from datetime import datetime
from typing import List, Dict
from tos_manager import TermsOfServiceManager


class ClaudeAssistant:
    """A classic personal assistant powered by Claude AI"""

    def __init__(self, api_key: str = None, model: str = "claude-3-5-sonnet-20241022"):
        """
        Initialize the Claude Assistant

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Claude model to use
        """
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key must be provided or set in ANTHROPIC_API_KEY environment variable")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        self.conversation_history: List[Dict[str, str]] = []
        self.system_prompt = """You are Claude, a helpful AI assistant created by Anthropic.
You are knowledgeable, thoughtful, and aim to provide accurate and helpful information.
You engage in natural conversation while being honest about your limitations."""

    def set_system_prompt(self, prompt: str):
        """Set a custom system prompt"""
        self.system_prompt = prompt

    def chat(self, user_message: str, stream: bool = True) -> str:
        """
        Send a message to Claude and get a response

        Args:
            user_message: The user's message
            stream: Whether to stream the response

        Returns:
            Claude's response
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        try:
            if stream:
                response_text = self._stream_response()
            else:
                response_text = self._get_response()

            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })

            return response_text

        except Exception as e:
            print(f"\n❌ Error: {str(e)}", file=sys.stderr)
            # Remove the user message if request failed
            self.conversation_history.pop()
            raise

    def _stream_response(self) -> str:
        """Stream the response from Claude"""
        full_response = ""

        with self.client.messages.stream(
            model=self.model,
            max_tokens=4096,
            system=self.system_prompt,
            messages=self.conversation_history,
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
                full_response += text

        print()  # New line after streaming
        return full_response

    def _get_response(self) -> str:
        """Get a complete response from Claude without streaming"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=self.system_prompt,
            messages=self.conversation_history,
        )

        return response.content[0].text

    def clear_history(self):
        """Clear the conversation history"""
        self.conversation_history = []
        print("🗑️  Conversation history cleared")

    def show_history(self):
        """Display the conversation history"""
        if not self.conversation_history:
            print("No conversation history yet")
            return

        print("\n📝 Conversation History:")
        print("=" * 60)
        for i, msg in enumerate(self.conversation_history, 1):
            role = msg["role"].upper()
            content = msg["content"]
            print(f"\n[{i}] {role}:")
            print(content)
            print("-" * 60)

    def save_conversation(self, filename: str = None):
        """Save the conversation to a file"""
        if not self.conversation_history:
            print("No conversation to save")
            return

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.txt"

        with open(filename, "w") as f:
            f.write(f"Claude Assistant Conversation\n")
            f.write(f"Saved: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")

            for msg in self.conversation_history:
                role = msg["role"].upper()
                content = msg["content"]
                f.write(f"{role}:\n{content}\n\n")
                f.write("-" * 60 + "\n\n")

        print(f"💾 Conversation saved to {filename}")


def print_welcome():
    """Print welcome message"""
    print("\n" + "=" * 60)
    print("🤖 Classic Claude AI Personal Assistant")
    print("=" * 60)
    print("\nCommands:")
    print("  /help     - Show this help message")
    print("  /clear    - Clear conversation history")
    print("  /history  - Show conversation history")
    print("  /save     - Save conversation to file")
    print("  /quit     - Exit the assistant")
    print("\nJust type your message to chat with Claude!")
    print("=" * 60 + "\n")


def main():
    """Main interactive loop"""
    # Check Terms of Service acceptance first
    tos_manager = TermsOfServiceManager()
    if not tos_manager.require_acceptance():
        print("\n❌ Terms of Service must be accepted to use this software.")
        sys.exit(1)

    try:
        assistant = ClaudeAssistant()
    except ValueError as e:
        print(f"❌ {e}")
        print("\nPlease set your ANTHROPIC_API_KEY environment variable:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        print("\nOr create a .env file with:")
        print("  ANTHROPIC_API_KEY=your-api-key-here")
        sys.exit(1)

    print_welcome()

    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.lower() == "/quit" or user_input.lower() == "/exit":
                print("\n👋 Goodbye!")
                break

            elif user_input.lower() == "/help":
                print_welcome()
                continue

            elif user_input.lower() == "/clear":
                assistant.clear_history()
                continue

            elif user_input.lower() == "/history":
                assistant.show_history()
                continue

            elif user_input.lower() == "/save":
                assistant.save_conversation()
                continue

            # Regular chat message
            print("\nClaude: ", end="")
            assistant.chat(user_input, stream=True)
            print()

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ An error occurred: {e}")
            print("Continuing...")


if __name__ == "__main__":
    main()
