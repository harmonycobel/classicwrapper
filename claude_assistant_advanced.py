#!/usr/bin/env python3
"""
Advanced Claude AI Personal Assistant Wrapper
Feature-rich interface with vision, tools, conversation management, and more
"""

import anthropic
import os
import sys
import json
import base64
import mimetypes
from datetime import datetime
from typing import List, Dict, Any, Optional, Callable
from pathlib import Path
import re


class TokenTracker:
    """Track token usage across conversations"""

    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.requests = 0

    def add_usage(self, input_tokens: int, output_tokens: int):
        """Add token usage from a request"""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.requests += 1

    def get_stats(self) -> Dict[str, int]:
        """Get usage statistics"""
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "requests": self.requests
        }

    def estimate_cost(self, model: str) -> float:
        """Estimate cost based on current pricing (as of 2024)"""
        pricing = {
            "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
            "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
            "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
        }

        if model not in pricing:
            return 0.0

        input_cost = (self.total_input_tokens / 1_000_000) * pricing[model]["input"]
        output_cost = (self.total_output_tokens / 1_000_000) * pricing[model]["output"]
        return input_cost + output_cost


class ConversationManager:
    """Manage multiple conversation sessions"""

    def __init__(self, save_dir: str = "conversations"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
        self.sessions: Dict[str, List[Dict]] = {}
        self.current_session = "default"

    def create_session(self, name: str):
        """Create a new conversation session"""
        self.sessions[name] = []
        self.current_session = name

    def switch_session(self, name: str):
        """Switch to a different session"""
        if name not in self.sessions:
            self.sessions[name] = []
        self.current_session = name

    def get_current_history(self) -> List[Dict]:
        """Get current session's history"""
        if self.current_session not in self.sessions:
            self.sessions[self.current_session] = []
        return self.sessions[self.current_session]

    def add_message(self, role: str, content: Any):
        """Add a message to current session"""
        if self.current_session not in self.sessions:
            self.sessions[self.current_session] = []
        self.sessions[self.current_session].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def list_sessions(self) -> List[str]:
        """List all session names"""
        return list(self.sessions.keys())

    def save_session(self, name: str = None, format: str = "json"):
        """Save a session to disk"""
        session_name = name or self.current_session
        if session_name not in self.sessions:
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{session_name}_{timestamp}.{format}"
        filepath = self.save_dir / filename

        if format == "json":
            with open(filepath, "w") as f:
                json.dump({
                    "session_name": session_name,
                    "messages": self.sessions[session_name],
                    "saved_at": datetime.now().isoformat()
                }, f, indent=2)

        return str(filepath)

    def load_session(self, filepath: str) -> str:
        """Load a session from disk"""
        with open(filepath, "r") as f:
            data = json.load(f)

        session_name = data.get("session_name", "loaded_session")
        self.sessions[session_name] = data["messages"]
        self.current_session = session_name
        return session_name


class AdvancedClaudeAssistant:
    """Advanced Claude AI assistant with full feature set"""

    def __init__(
        self,
        api_key: str = None,
        model: str = "claude-3-5-sonnet-20241022",
        max_tokens: int = 4096,
        temperature: float = 1.0,
        enable_token_tracking: bool = True,
        conversation_dir: str = "conversations"
    ):
        """
        Initialize the Advanced Claude Assistant

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Claude model to use
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0-1)
            enable_token_tracking: Track token usage
            conversation_dir: Directory to save conversations
        """
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key must be provided or set in ANTHROPIC_API_KEY environment variable")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

        # Advanced features
        self.conversation_manager = ConversationManager(conversation_dir)
        self.token_tracker = TokenTracker() if enable_token_tracking else None
        self.tools: List[Dict] = []
        self.tool_handlers: Dict[str, Callable] = {}

        # System prompt
        self.system_prompt = """You are Claude, a helpful AI assistant created by Anthropic.
You are knowledgeable, thoughtful, and aim to provide accurate and helpful information.
You engage in natural conversation while being honest about your limitations."""

        # Callbacks
        self.on_message_start: Optional[Callable] = None
        self.on_message_end: Optional[Callable] = None

    def set_system_prompt(self, prompt: str):
        """Set a custom system prompt"""
        self.system_prompt = prompt

    def add_tool(self, name: str, description: str, input_schema: Dict, handler: Callable):
        """
        Add a custom tool/function that Claude can call

        Args:
            name: Tool name
            description: Tool description
            input_schema: JSON schema for tool inputs
            handler: Function to handle tool calls
        """
        self.tools.append({
            "name": name,
            "description": description,
            "input_schema": input_schema
        })
        self.tool_handlers[name] = handler

    def chat(
        self,
        user_message: str = None,
        images: List[str] = None,
        stream: bool = True,
        show_tokens: bool = False
    ) -> str:
        """
        Send a message to Claude and get a response

        Args:
            user_message: The user's message text
            images: List of image file paths to include
            stream: Whether to stream the response
            show_tokens: Show token usage after response

        Returns:
            Claude's response
        """
        # Build message content
        content = []

        # Add images if provided
        if images:
            for image_path in images:
                image_content = self._load_image(image_path)
                if image_content:
                    content.append(image_content)

        # Add text message
        if user_message:
            content.append({
                "type": "text",
                "text": user_message
            })

        if not content:
            return ""

        # Add to conversation history
        self.conversation_manager.add_message("user", content if len(content) > 1 else user_message)

        try:
            # Callback
            if self.on_message_start:
                self.on_message_start()

            # Get response
            if stream:
                response_text, usage = self._stream_response()
            else:
                response_text, usage = self._get_response()

            # Track tokens
            if self.token_tracker and usage:
                self.token_tracker.add_usage(
                    usage.get("input_tokens", 0),
                    usage.get("output_tokens", 0)
                )

            # Show token stats
            if show_tokens and usage:
                self._display_token_usage(usage)

            # Add assistant response to history
            self.conversation_manager.add_message("assistant", response_text)

            # Callback
            if self.on_message_end:
                self.on_message_end(response_text)

            return response_text

        except Exception as e:
            print(f"\n❌ Error: {str(e)}", file=sys.stderr)
            # Remove the user message if request failed
            history = self.conversation_manager.get_current_history()
            if history:
                history.pop()
            raise

    def _load_image(self, image_path: str) -> Optional[Dict]:
        """Load an image file for vision"""
        try:
            path = Path(image_path)
            if not path.exists():
                print(f"⚠️  Image not found: {image_path}")
                return None

            # Determine media type
            mime_type, _ = mimetypes.guess_type(image_path)
            if not mime_type or not mime_type.startswith("image/"):
                print(f"⚠️  Not a valid image: {image_path}")
                return None

            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = base64.standard_b64encode(f.read()).decode("utf-8")

            return {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": mime_type,
                    "data": image_data
                }
            }
        except Exception as e:
            print(f"⚠️  Error loading image {image_path}: {e}")
            return None

    def _stream_response(self) -> tuple[str, Dict]:
        """Stream the response from Claude"""
        full_response = ""
        usage = {}

        # Prepare messages for API
        messages = self._prepare_messages()

        with self.client.messages.stream(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=self.system_prompt,
            messages=messages,
            tools=self.tools if self.tools else anthropic.NOT_GIVEN,
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
                full_response += text

            # Get final message for usage stats
            final_message = stream.get_final_message()
            if hasattr(final_message, 'usage'):
                usage = {
                    "input_tokens": final_message.usage.input_tokens,
                    "output_tokens": final_message.usage.output_tokens
                }

        print()  # New line after streaming
        return full_response, usage

    def _get_response(self) -> tuple[str, Dict]:
        """Get a complete response from Claude without streaming"""
        messages = self._prepare_messages()

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=self.system_prompt,
            messages=messages,
            tools=self.tools if self.tools else anthropic.NOT_GIVEN,
        )

        # Extract text from response
        response_text = ""
        for block in response.content:
            if hasattr(block, 'text'):
                response_text += block.text

        usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens
        } if hasattr(response, 'usage') else {}

        return response_text, usage

    def _prepare_messages(self) -> List[Dict]:
        """Prepare messages for API call"""
        history = self.conversation_manager.get_current_history()
        messages = []

        for msg in history:
            # Remove timestamp from API messages
            api_msg = {
                "role": msg["role"],
                "content": msg["content"]
            }
            messages.append(api_msg)

        return messages

    def _display_token_usage(self, usage: Dict):
        """Display token usage statistics"""
        print(f"\n📊 Tokens: {usage.get('input_tokens', 0)} in / {usage.get('output_tokens', 0)} out")

    def get_token_stats(self) -> Dict:
        """Get overall token usage statistics"""
        if not self.token_tracker:
            return {}

        stats = self.token_tracker.get_stats()
        stats["estimated_cost"] = self.token_tracker.estimate_cost(self.model)
        return stats

    def analyze_image(self, image_path: str, prompt: str = "What's in this image?") -> str:
        """Analyze an image with Claude's vision capabilities"""
        return self.chat(user_message=prompt, images=[image_path], stream=True)

    def analyze_pdf(self, pdf_path: str, prompt: str = "Summarize this document") -> str:
        """
        Analyze a PDF document
        Note: This requires PDF to be converted to images first
        """
        # This is a simplified version - in production you'd use a PDF library
        print("📄 PDF analysis requires conversion to images first")
        print("    Consider using pdf2image or similar library")
        return ""

    def export_conversation(
        self,
        format: str = "markdown",
        filename: str = None,
        session: str = None
    ) -> str:
        """
        Export conversation in various formats

        Args:
            format: Export format (markdown, html, json, text)
            filename: Output filename (auto-generated if None)
            session: Session name (current if None)

        Returns:
            Path to exported file
        """
        session_name = session or self.conversation_manager.current_session
        history = self.conversation_manager.sessions.get(session_name, [])

        if not history:
            print("No conversation to export")
            return ""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format == "json":
            filename = filename or f"conversation_{timestamp}.json"
            return self._export_json(history, filename, session_name)
        elif format == "markdown":
            filename = filename or f"conversation_{timestamp}.md"
            return self._export_markdown(history, filename, session_name)
        elif format == "html":
            filename = filename or f"conversation_{timestamp}.html"
            return self._export_html(history, filename, session_name)
        else:  # text
            filename = filename or f"conversation_{timestamp}.txt"
            return self._export_text(history, filename, session_name)

    def _export_json(self, history: List[Dict], filename: str, session_name: str) -> str:
        """Export as JSON"""
        with open(filename, "w") as f:
            json.dump({
                "session": session_name,
                "model": self.model,
                "exported_at": datetime.now().isoformat(),
                "messages": history,
                "token_stats": self.get_token_stats()
            }, f, indent=2)
        print(f"💾 Exported to {filename}")
        return filename

    def _export_markdown(self, history: List[Dict], filename: str, session_name: str) -> str:
        """Export as Markdown"""
        with open(filename, "w") as f:
            f.write(f"# Conversation: {session_name}\n\n")
            f.write(f"**Model:** {self.model}  \n")
            f.write(f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n\n")
            f.write("---\n\n")

            for msg in history:
                role = "👤 **User**" if msg["role"] == "user" else "🤖 **Claude**"
                content = msg["content"]
                if isinstance(content, str):
                    f.write(f"{role}\n\n{content}\n\n---\n\n")
                else:
                    # Handle multi-part content
                    f.write(f"{role}\n\n")
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            f.write(f"{part.get('text', '')}\n\n")
                    f.write("---\n\n")

        print(f"💾 Exported to {filename}")
        return filename

    def _export_html(self, history: List[Dict], filename: str, session_name: str) -> str:
        """Export as HTML"""
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Conversation: {session_name}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; line-height: 1.6; }}
        .header {{ border-bottom: 2px solid #333; padding-bottom: 20px; margin-bottom: 30px; }}
        .message {{ margin: 20px 0; padding: 15px; border-radius: 8px; }}
        .user {{ background: #e3f2fd; }}
        .assistant {{ background: #f5f5f5; }}
        .role {{ font-weight: bold; margin-bottom: 10px; }}
        .timestamp {{ color: #666; font-size: 0.9em; }}
        pre {{ background: #f8f8f8; padding: 10px; border-radius: 4px; overflow-x: auto; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Conversation: {session_name}</h1>
        <p><strong>Model:</strong> {self.model}</p>
        <p><strong>Exported:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
"""

        for msg in history:
            role_class = msg["role"]
            role_display = "User" if msg["role"] == "user" else "Claude"
            content = msg["content"]
            timestamp = msg.get("timestamp", "")

            html_content += f'    <div class="message {role_class}">\n'
            html_content += f'        <div class="role">{role_display}</div>\n'

            if isinstance(content, str):
                # Escape HTML and preserve formatting
                content_html = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                content_html = content_html.replace("\n", "<br>")
                html_content += f'        <div>{content_html}</div>\n'
            else:
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        text = part.get("text", "")
                        text_html = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                        text_html = text_html.replace("\n", "<br>")
                        html_content += f'        <div>{text_html}</div>\n'

            if timestamp:
                html_content += f'        <div class="timestamp">{timestamp}</div>\n'
            html_content += '    </div>\n'

        html_content += """</body>
</html>"""

        with open(filename, "w") as f:
            f.write(html_content)

        print(f"💾 Exported to {filename}")
        return filename

    def _export_text(self, history: List[Dict], filename: str, session_name: str) -> str:
        """Export as plain text"""
        with open(filename, "w") as f:
            f.write(f"Conversation: {session_name}\n")
            f.write(f"Model: {self.model}\n")
            f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 70 + "\n\n")

            for msg in history:
                role = "USER" if msg["role"] == "user" else "CLAUDE"
                content = msg["content"]

                f.write(f"{role}:\n")
                if isinstance(content, str):
                    f.write(f"{content}\n")
                else:
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            f.write(f"{part.get('text', '')}\n")

                f.write("\n" + "-" * 70 + "\n\n")

        print(f"💾 Exported to {filename}")
        return filename

    def load_conversation(self, filepath: str):
        """Load a previously saved conversation"""
        session_name = self.conversation_manager.load_session(filepath)
        print(f"📂 Loaded session: {session_name}")
        return session_name

    def clear_history(self):
        """Clear current conversation history"""
        session = self.conversation_manager.current_session
        self.conversation_manager.sessions[session] = []
        print("🗑️  Conversation history cleared")

    def new_session(self, name: str = None):
        """Start a new conversation session"""
        if name is None:
            name = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.conversation_manager.create_session(name)
        print(f"✨ New session created: {name}")
        return name

    def switch_session(self, name: str):
        """Switch to a different conversation session"""
        self.conversation_manager.switch_session(name)
        print(f"🔄 Switched to session: {name}")

    def list_sessions(self) -> List[str]:
        """List all conversation sessions"""
        return self.conversation_manager.list_sessions()
