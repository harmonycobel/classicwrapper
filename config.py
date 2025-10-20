"""
Configuration management for Claude Assistant
Supports profiles, templates, and customization
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class AssistantProfile:
    """Profile configuration for the assistant"""
    name: str
    model: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 4096
    temperature: float = 1.0
    system_prompt: str = "You are Claude, a helpful AI assistant."
    description: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'AssistantProfile':
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


class ConfigManager:
    """Manage configuration, profiles, and templates"""

    def __init__(self, config_dir: str = ".claude"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)

        self.profiles_file = self.config_dir / "profiles.json"
        self.templates_file = self.config_dir / "templates.json"
        self.settings_file = self.config_dir / "settings.json"

        # Load or create default config
        self.profiles = self._load_profiles()
        self.templates = self._load_templates()
        self.settings = self._load_settings()

    def _load_profiles(self) -> Dict[str, AssistantProfile]:
        """Load assistant profiles"""
        if self.profiles_file.exists():
            with open(self.profiles_file, 'r') as f:
                data = json.load(f)
                return {
                    name: AssistantProfile.from_dict(profile_data)
                    for name, profile_data in data.items()
                }

        # Create default profiles
        default_profiles = {
            "default": AssistantProfile(
                name="default",
                model="claude-3-5-sonnet-20241022",
                description="Balanced assistant for general use"
            ),
            "creative": AssistantProfile(
                name="creative",
                model="claude-3-5-sonnet-20241022",
                temperature=1.0,
                system_prompt="You are a creative writing assistant. Help users with storytelling, brainstorming, and creative tasks.",
                description="Creative assistant for writing and brainstorming"
            ),
            "technical": AssistantProfile(
                name="technical",
                model="claude-3-5-sonnet-20241022",
                temperature=0.3,
                system_prompt="You are a technical expert assistant. Provide precise, accurate, and well-structured technical information.",
                description="Technical assistant for coding and analysis"
            ),
            "concise": AssistantProfile(
                name="concise",
                model="claude-3-haiku-20240307",
                max_tokens=1024,
                system_prompt="You are a concise assistant. Provide brief, direct answers.",
                description="Fast, concise responses"
            ),
            "researcher": AssistantProfile(
                name="researcher",
                model="claude-3-opus-20240229",
                max_tokens=8192,
                temperature=0.5,
                system_prompt="You are a research assistant. Provide thorough, well-researched, and detailed responses with citations when applicable.",
                description="In-depth research and analysis"
            ),
            "teacher": AssistantProfile(
                name="teacher",
                model="claude-3-5-sonnet-20241022",
                system_prompt="You are a patient teacher. Explain concepts clearly with examples, analogies, and step-by-step guidance.",
                description="Educational assistant for learning"
            ),
            "coder": AssistantProfile(
                name="coder",
                model="claude-3-5-sonnet-20241022",
                temperature=0.2,
                system_prompt="You are an expert programming assistant. Provide clean, well-documented code with best practices. Explain your solutions.",
                description="Programming and code review assistant"
            )
        }

        self._save_profiles(default_profiles)
        return default_profiles

    def _load_templates(self) -> Dict[str, str]:
        """Load prompt templates"""
        if self.templates_file.exists():
            with open(self.templates_file, 'r') as f:
                return json.load(f)

        # Create default templates
        default_templates = {
            "summarize": "Please provide a concise summary of the following:\n\n{content}",
            "explain_eli5": "Explain the following concept as if I'm 5 years old:\n\n{concept}",
            "code_review": "Please review this code and suggest improvements:\n\n```\n{code}\n```",
            "brainstorm": "Help me brainstorm ideas for: {topic}\n\nProvide at least 10 creative ideas.",
            "translate": "Translate the following to {language}:\n\n{text}",
            "email_draft": "Draft a professional email about: {topic}\n\nTone: {tone}\nRecipient: {recipient}",
            "debug": "Help me debug this code. The issue is: {issue}\n\nCode:\n```\n{code}\n```",
            "optimize": "Optimize this code for better performance and readability:\n\n```\n{code}\n```",
            "explain_code": "Explain what this code does in detail:\n\n```\n{code}\n```",
            "meeting_notes": "Convert these meeting notes into a structured summary with action items:\n\n{notes}",
            "pros_cons": "List the pros and cons of: {topic}",
            "essay": "Write an essay about: {topic}\n\nLength: {length}\nTone: {tone}",
        }

        self._save_templates(default_templates)
        return default_templates

    def _load_settings(self) -> Dict[str, Any]:
        """Load general settings"""
        if self.settings_file.exists():
            with open(self.settings_file, 'r') as f:
                return json.load(f)

        # Default settings
        default_settings = {
            "default_profile": "default",
            "auto_save_conversations": True,
            "show_token_usage": True,
            "stream_responses": True,
            "color_output": True,
            "conversation_dir": "conversations",
            "max_history_display": 50
        }

        self._save_settings(default_settings)
        return default_settings

    def _save_profiles(self, profiles: Dict[str, AssistantProfile]):
        """Save profiles to disk"""
        with open(self.profiles_file, 'w') as f:
            json.dump(
                {name: profile.to_dict() for name, profile in profiles.items()},
                f,
                indent=2
            )

    def _save_templates(self, templates: Dict[str, str]):
        """Save templates to disk"""
        with open(self.templates_file, 'w') as f:
            json.dump(templates, f, indent=2)

    def _save_settings(self, settings: Dict[str, Any]):
        """Save settings to disk"""
        with open(self.settings_file, 'w') as f:
            json.dump(settings, f, indent=2)

    def get_profile(self, name: str) -> Optional[AssistantProfile]:
        """Get a profile by name"""
        return self.profiles.get(name)

    def add_profile(self, profile: AssistantProfile):
        """Add or update a profile"""
        self.profiles[profile.name] = profile
        self._save_profiles(self.profiles)

    def delete_profile(self, name: str) -> bool:
        """Delete a profile"""
        if name in self.profiles and name != "default":
            del self.profiles[name]
            self._save_profiles(self.profiles)
            return True
        return False

    def list_profiles(self) -> Dict[str, str]:
        """List all profiles with descriptions"""
        return {
            name: profile.description or profile.name
            for name, profile in self.profiles.items()
        }

    def get_template(self, name: str) -> Optional[str]:
        """Get a template by name"""
        return self.templates.get(name)

    def add_template(self, name: str, template: str):
        """Add or update a template"""
        self.templates[name] = template
        self._save_templates(self.templates)

    def list_templates(self) -> Dict[str, str]:
        """List all templates"""
        return self.templates.copy()

    def use_template(self, name: str, **kwargs) -> Optional[str]:
        """Use a template with variable substitution"""
        template = self.get_template(name)
        if template:
            try:
                return template.format(**kwargs)
            except KeyError as e:
                print(f"Missing template variable: {e}")
                return None
        return None

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value"""
        return self.settings.get(key, default)

    def set_setting(self, key: str, value: Any):
        """Set a setting value"""
        self.settings[key] = value
        self._save_settings(self.settings)

    def export_config(self, filepath: str):
        """Export all configuration to a single file"""
        config = {
            "profiles": {name: p.to_dict() for name, p in self.profiles.items()},
            "templates": self.templates,
            "settings": self.settings
        }

        # Determine format from extension
        path = Path(filepath)
        if path.suffix == '.yaml' or path.suffix == '.yml':
            with open(filepath, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)
        else:
            with open(filepath, 'w') as f:
                json.dump(config, f, indent=2)

        print(f"✅ Configuration exported to {filepath}")

    def import_config(self, filepath: str):
        """Import configuration from a file"""
        path = Path(filepath)

        if path.suffix == '.yaml' or path.suffix == '.yml':
            with open(filepath, 'r') as f:
                config = yaml.safe_load(f)
        else:
            with open(filepath, 'r') as f:
                config = json.load(f)

        # Import profiles
        if 'profiles' in config:
            for name, profile_data in config['profiles'].items():
                self.profiles[name] = AssistantProfile.from_dict(profile_data)
            self._save_profiles(self.profiles)

        # Import templates
        if 'templates' in config:
            self.templates.update(config['templates'])
            self._save_templates(self.templates)

        # Import settings
        if 'settings' in config:
            self.settings.update(config['settings'])
            self._save_settings(self.settings)

        print(f"✅ Configuration imported from {filepath}")
