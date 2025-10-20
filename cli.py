#!/usr/bin/env python3
"""
Enhanced CLI for Advanced Claude Assistant
Features: colors, better UX, multiple commands, and rich features
"""

import sys
import os
from pathlib import Path
from typing import List, Optional
import argparse
import shlex

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
    COLORS_ENABLED = True
except ImportError:
    COLORS_ENABLED = False
    # Fallback no-color version
    class Fore:
        RED = GREEN = YELLOW = BLUE = MAGENTA = CYAN = WHITE = RESET = ""
    class Style:
        BRIGHT = DIM = RESET_ALL = ""

from claude_assistant_advanced import AdvancedClaudeAssistant
from config import ConfigManager, AssistantProfile
from tos_manager import TermsOfServiceManager


class EnhancedCLI:
    """Enhanced command-line interface for Claude Assistant"""

    def __init__(self):
        self.config = ConfigManager()
        self.assistant: Optional[AdvancedClaudeAssistant] = None
        self.current_profile = self.config.get_setting("default_profile", "default")
        self.running = True

        # Initialize assistant with default profile
        self._init_assistant()

        # Command mapping
        self.commands = {
            "/help": self.cmd_help,
            "/quit": self.cmd_quit,
            "/exit": self.cmd_quit,
            "/clear": self.cmd_clear,
            "/history": self.cmd_history,
            "/save": self.cmd_save,
            "/export": self.cmd_export,
            "/load": self.cmd_load,
            "/profile": self.cmd_profile,
            "/profiles": self.cmd_list_profiles,
            "/session": self.cmd_session,
            "/sessions": self.cmd_list_sessions,
            "/new": self.cmd_new_session,
            "/template": self.cmd_template,
            "/templates": self.cmd_list_templates,
            "/stats": self.cmd_stats,
            "/image": self.cmd_image,
            "/model": self.cmd_model,
            "/settings": self.cmd_settings,
            "/system": self.cmd_system_prompt,
        }

    def _init_assistant(self):
        """Initialize or reinitialize the assistant"""
        profile = self.config.get_profile(self.current_profile)
        if not profile:
            profile = self.config.get_profile("default")

        try:
            self.assistant = AdvancedClaudeAssistant(
                model=profile.model,
                max_tokens=profile.max_tokens,
                temperature=profile.temperature,
                enable_token_tracking=self.config.get_setting("show_token_usage", True),
                conversation_dir=self.config.get_setting("conversation_dir", "conversations")
            )
            self.assistant.set_system_prompt(profile.system_prompt)
        except ValueError as e:
            self.print_error(str(e))
            self.print_info("\nPlease set your ANTHROPIC_API_KEY environment variable:")
            self.print_info("  export ANTHROPIC_API_KEY='your-api-key-here'")
            sys.exit(1)

    def print_info(self, message: str):
        """Print info message"""
        if COLORS_ENABLED:
            print(f"{Fore.CYAN}{message}{Style.RESET_ALL}")
        else:
            print(message)

    def print_success(self, message: str):
        """Print success message"""
        if COLORS_ENABLED:
            print(f"{Fore.GREEN}{message}{Style.RESET_ALL}")
        else:
            print(message)

    def print_error(self, message: str):
        """Print error message"""
        if COLORS_ENABLED:
            print(f"{Fore.RED}{message}{Style.RESET_ALL}", file=sys.stderr)
        else:
            print(f"ERROR: {message}", file=sys.stderr)

    def print_warning(self, message: str):
        """Print warning message"""
        if COLORS_ENABLED:
            print(f"{Fore.YELLOW}{message}{Style.RESET_ALL}")
        else:
            print(f"WARNING: {message}")

    def print_header(self, message: str):
        """Print header message"""
        if COLORS_ENABLED:
            print(f"\n{Fore.MAGENTA}{Style.BRIGHT}{message}{Style.RESET_ALL}")
        else:
            print(f"\n{message}")

    def print_welcome(self):
        """Print welcome message"""
        self.print_header("=" * 70)
        self.print_header("🤖 Advanced Claude AI Personal Assistant")
        self.print_header("=" * 70)
        print()
        self.print_info(f"Profile: {self.current_profile}")
        self.print_info(f"Model: {self.assistant.model}")
        self.print_info(f"Session: {self.assistant.conversation_manager.current_session}")
        print()
        self.print_info("Type /help for available commands or just start chatting!")
        self.print_header("=" * 70)
        print()

    def cmd_help(self, args: List[str]):
        """Show help message"""
        self.print_header("Available Commands:")
        print()

        commands_help = [
            ("Conversation Management", [
                ("/help", "Show this help message"),
                ("/clear", "Clear current conversation history"),
                ("/history", "Show conversation history"),
                ("/save [filename]", "Save conversation (default: auto-generated name)"),
                ("/export <format> [filename]", "Export conversation (json, markdown, html, text)"),
                ("/load <filepath>", "Load a saved conversation"),
            ]),
            ("Session Management", [
                ("/new [name]", "Create a new conversation session"),
                ("/session <name>", "Switch to a different session"),
                ("/sessions", "List all sessions"),
            ]),
            ("Profiles & Configuration", [
                ("/profile <name>", "Switch to a different profile"),
                ("/profiles", "List all available profiles"),
                ("/model <name>", "Change the Claude model"),
                ("/system <prompt>", "Set custom system prompt"),
                ("/settings", "Show current settings"),
            ]),
            ("Templates & Tools", [
                ("/template <name> [args]", "Use a prompt template"),
                ("/templates", "List available templates"),
                ("/image <path> [prompt]", "Analyze an image"),
            ]),
            ("Statistics & Info", [
                ("/stats", "Show token usage statistics"),
            ]),
            ("General", [
                ("/quit or /exit", "Exit the assistant"),
            ]),
        ]

        for category, cmds in commands_help:
            self.print_success(f"\n{category}:")
            for cmd, desc in cmds:
                if COLORS_ENABLED:
                    print(f"  {Fore.YELLOW}{cmd:<30}{Fore.WHITE}{desc}")
                else:
                    print(f"  {cmd:<30}{desc}")

        print()

    def cmd_quit(self, args: List[str]):
        """Exit the assistant"""
        self.running = False
        self.print_success("\n👋 Goodbye!")

    def cmd_clear(self, args: List[str]):
        """Clear conversation history"""
        self.assistant.clear_history()

    def cmd_history(self, args: List[str]):
        """Show conversation history"""
        history = self.assistant.conversation_manager.get_current_history()

        if not history:
            self.print_warning("No conversation history yet")
            return

        self.print_header(f"Conversation History ({len(history)} messages)")
        print()

        max_display = self.config.get_setting("max_history_display", 50)

        for i, msg in enumerate(history[-max_display:], 1):
            role = "User" if msg["role"] == "user" else "Claude"
            content = msg["content"]

            if COLORS_ENABLED:
                role_color = Fore.CYAN if msg["role"] == "user" else Fore.GREEN
                print(f"{role_color}{Style.BRIGHT}[{i}] {role}:{Style.RESET_ALL}")
            else:
                print(f"[{i}] {role}:")

            if isinstance(content, str):
                print(content)
            else:
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        print(part.get("text", ""))

            print("-" * 70)

    def cmd_save(self, args: List[str]):
        """Save conversation"""
        filename = args[0] if args else None
        filepath = self.assistant.conversation_manager.save_session(filename=filename)
        if filepath:
            self.print_success(f"💾 Conversation saved to {filepath}")

    def cmd_export(self, args: List[str]):
        """Export conversation"""
        if not args:
            self.print_error("Usage: /export <format> [filename]")
            self.print_info("Formats: json, markdown, html, text")
            return

        format_type = args[0]
        filename = args[1] if len(args) > 1 else None

        filepath = self.assistant.export_conversation(format_type, filename)
        if filepath:
            self.print_success(f"✅ Exported to {filepath}")

    def cmd_load(self, args: List[str]):
        """Load a conversation"""
        if not args:
            self.print_error("Usage: /load <filepath>")
            return

        try:
            session_name = self.assistant.load_conversation(args[0])
            self.print_success(f"📂 Loaded session: {session_name}")
        except Exception as e:
            self.print_error(f"Failed to load conversation: {e}")

    def cmd_profile(self, args: List[str]):
        """Switch profile"""
        if not args:
            self.print_error("Usage: /profile <name>")
            self.print_info("Use /profiles to see available profiles")
            return

        profile_name = args[0]
        profile = self.config.get_profile(profile_name)

        if not profile:
            self.print_error(f"Profile '{profile_name}' not found")
            return

        self.current_profile = profile_name
        self._init_assistant()
        self.print_success(f"✅ Switched to profile: {profile_name}")
        self.print_info(f"   Model: {profile.model}")
        self.print_info(f"   Description: {profile.description}")

    def cmd_list_profiles(self, args: List[str]):
        """List all profiles"""
        profiles = self.config.list_profiles()

        self.print_header("Available Profiles:")
        print()

        for name, description in profiles.items():
            current = " (current)" if name == self.current_profile else ""
            if COLORS_ENABLED:
                print(f"  {Fore.YELLOW}{name}{current:<12}{Fore.WHITE}{description}")
            else:
                print(f"  {name}{current:<12}{description}")

        print()

    def cmd_session(self, args: List[str]):
        """Switch session"""
        if not args:
            self.print_error("Usage: /session <name>")
            return

        self.assistant.switch_session(args[0])

    def cmd_list_sessions(self, args: List[str]):
        """List all sessions"""
        sessions = self.assistant.list_sessions()
        current = self.assistant.conversation_manager.current_session

        self.print_header("Active Sessions:")
        print()

        for session in sessions:
            current_marker = " (current)" if session == current else ""
            history_count = len(self.assistant.conversation_manager.sessions.get(session, []))

            if COLORS_ENABLED:
                print(f"  {Fore.YELLOW}{session}{current_marker}{Fore.WHITE} - {history_count} messages")
            else:
                print(f"  {session}{current_marker} - {history_count} messages")

        print()

    def cmd_new_session(self, args: List[str]):
        """Create new session"""
        name = args[0] if args else None
        session_name = self.assistant.new_session(name)

    def cmd_template(self, args: List[str]):
        """Use a template"""
        if not args:
            self.print_error("Usage: /template <name> key=value key2=value2 ...")
            self.print_info("Use /templates to see available templates")
            return

        template_name = args[0]
        template = self.config.get_template(template_name)

        if not template:
            self.print_error(f"Template '{template_name}' not found")
            return

        # Parse key=value arguments
        kwargs = {}
        for arg in args[1:]:
            if '=' in arg:
                key, value = arg.split('=', 1)
                kwargs[key] = value

        # Show template and ask for missing values
        self.print_info(f"\nTemplate: {template_name}")
        print(template)
        print()

        # Extract required variables
        import re
        required_vars = re.findall(r'\{(\w+)\}', template)

        for var in required_vars:
            if var not in kwargs:
                value = input(f"Enter value for {var}: ").strip()
                kwargs[var] = value

        # Fill template
        try:
            message = template.format(**kwargs)
            print()
            if COLORS_ENABLED:
                print(f"{Fore.GREEN}Claude: {Style.RESET_ALL}", end="")
            else:
                print("Claude: ", end="")
            self.assistant.chat(
                message,
                stream=self.config.get_setting("stream_responses", True),
                show_tokens=self.config.get_setting("show_token_usage", True)
            )
            print()
        except KeyError as e:
            self.print_error(f"Missing template variable: {e}")

    def cmd_list_templates(self, args: List[str]):
        """List all templates"""
        templates = self.config.list_templates()

        self.print_header("Available Templates:")
        print()

        for name, template in templates.items():
            # Show first 60 chars of template
            preview = template.replace('\n', ' ')[:60]
            if len(template) > 60:
                preview += "..."

            if COLORS_ENABLED:
                print(f"  {Fore.YELLOW}{name:<20}{Fore.WHITE}{preview}")
            else:
                print(f"  {name:<20}{preview}")

        print()

    def cmd_stats(self, args: List[str]):
        """Show token usage stats"""
        stats = self.assistant.get_token_stats()

        if not stats:
            self.print_warning("Token tracking not enabled")
            return

        self.print_header("📊 Token Usage Statistics:")
        print()
        self.print_info(f"  Total Requests: {stats.get('requests', 0)}")
        self.print_info(f"  Input Tokens:   {stats.get('total_input_tokens', 0):,}")
        self.print_info(f"  Output Tokens:  {stats.get('total_output_tokens', 0):,}")
        self.print_info(f"  Total Tokens:   {stats.get('total_tokens', 0):,}")
        self.print_info(f"  Estimated Cost: ${stats.get('estimated_cost', 0):.4f}")
        print()

    def cmd_image(self, args: List[str]):
        """Analyze an image"""
        if not args:
            self.print_error("Usage: /image <path> [prompt]")
            return

        image_path = args[0]
        prompt = " ".join(args[1:]) if len(args) > 1 else "What's in this image? Describe it in detail."

        if not Path(image_path).exists():
            self.print_error(f"Image not found: {image_path}")
            return

        print()
        if COLORS_ENABLED:
            print(f"{Fore.GREEN}Claude: {Style.RESET_ALL}", end="")
        else:
            print("Claude: ", end="")

        self.assistant.chat(
            user_message=prompt,
            images=[image_path],
            stream=self.config.get_setting("stream_responses", True),
            show_tokens=self.config.get_setting("show_token_usage", True)
        )
        print()

    def cmd_model(self, args: List[str]):
        """Change the model"""
        if not args:
            self.print_error("Usage: /model <model_name>")
            self.print_info("\nAvailable models:")
            self.print_info("  claude-3-5-sonnet-20241022 (recommended)")
            self.print_info("  claude-3-opus-20240229 (most capable)")
            self.print_info("  claude-3-haiku-20240307 (fastest)")
            return

        self.assistant.model = args[0]
        self.print_success(f"✅ Model changed to: {args[0]}")

    def cmd_settings(self, args: List[str]):
        """Show current settings"""
        self.print_header("Current Settings:")
        print()

        settings = [
            ("Profile", self.current_profile),
            ("Model", self.assistant.model),
            ("Max Tokens", self.assistant.max_tokens),
            ("Temperature", self.assistant.temperature),
            ("Session", self.assistant.conversation_manager.current_session),
            ("Stream Responses", self.config.get_setting("stream_responses")),
            ("Show Token Usage", self.config.get_setting("show_token_usage")),
            ("Auto Save", self.config.get_setting("auto_save_conversations")),
        ]

        for key, value in settings:
            self.print_info(f"  {key:<20}: {value}")

        print()

    def cmd_system_prompt(self, args: List[str]):
        """Set system prompt"""
        if not args:
            self.print_info(f"\nCurrent system prompt:")
            print(self.assistant.system_prompt)
            print()
            return

        new_prompt = " ".join(args)
        self.assistant.set_system_prompt(new_prompt)
        self.print_success("✅ System prompt updated")

    def handle_command(self, user_input: str):
        """Handle a command"""
        parts = shlex.split(user_input)
        command = parts[0].lower()
        args = parts[1:]

        if command in self.commands:
            self.commands[command](args)
        else:
            self.print_error(f"Unknown command: {command}")
            self.print_info("Type /help for available commands")

    def run(self):
        """Main loop"""
        self.print_welcome()

        while self.running:
            try:
                # Get user input
                if COLORS_ENABLED:
                    user_input = input(f"{Fore.CYAN}You: {Style.RESET_ALL}").strip()
                else:
                    user_input = input("You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith("/"):
                    self.handle_command(user_input)
                    continue

                # Regular chat message
                print()
                if COLORS_ENABLED:
                    print(f"{Fore.GREEN}Claude: {Style.RESET_ALL}", end="")
                else:
                    print("Claude: ", end="")

                self.assistant.chat(
                    user_input,
                    stream=self.config.get_setting("stream_responses", True),
                    show_tokens=self.config.get_setting("show_token_usage", True)
                )
                print()

            except KeyboardInterrupt:
                print()
                self.cmd_quit([])
                break
            except Exception as e:
                self.print_error(f"An error occurred: {e}")
                import traceback
                traceback.print_exc()


def main():
    """Entry point"""
    # Check Terms of Service acceptance first
    tos_manager = TermsOfServiceManager()
    if not tos_manager.require_acceptance():
        print("\n❌ Terms of Service must be accepted to use this software.")
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Advanced Claude AI Assistant")
    parser.add_argument("--profile", "-p", help="Profile to use")
    parser.add_argument("--no-color", action="store_true", help="Disable colored output")

    args = parser.parse_args()

    # Disable colors if requested
    if args.no_color:
        global COLORS_ENABLED
        COLORS_ENABLED = False

    cli = EnhancedCLI()

    # Set profile if specified
    if args.profile:
        cli.cmd_profile([args.profile])

    cli.run()


if __name__ == "__main__":
    main()
