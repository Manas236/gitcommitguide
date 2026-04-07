import os
import json
import sys

class Config:
    """
    Manages the configuration for the GitCommitGuide tool.

    It loads default settings, then attempts to load and merge
    a project-specific configuration file (e.g., .git_commit_guide.json)
    found in the current working directory or from a specified path.
    Configuration values can be accessed via properties or the `get` method.
    """

    DEFAULT_CONFIG_FILE_NAME = ".git_commit_guide.json"

    def __init__(self, config_file_path: str = None):
        """
        Initializes the Config manager.

        Args:
            config_file_path (str, optional): An explicit path to a configuration file.
                                              If None, the tool will search for
                                              DEFAULT_CONFIG_FILE_NAME in the current
                                              working directory.
        """
        self._config = self._load_default_config()
        
        file_to_load = None
        if config_file_path:
            file_to_load = config_file_path
        else:
            # Check for a project-specific config file in the current working directory
            potential_project_config_path = os.path.join(os.getcwd(), self.DEFAULT_CONFIG_FILE_NAME)
            if os.path.exists(potential_project_config_path):
                file_to_load = potential_project_config_path

        if file_to_load:
            self._load_and_merge_config_file(file_to_load)

    def _load_default_config(self) -> dict:
        """
        Loads the hardcoded default configuration for GitCommitGuide.

        Returns:
            dict: A dictionary containing the default configuration settings.
        """
        return {
            "commit_types": [
                {"type": "feat", "description": "A new feature"},
                {"type": "fix", "description": "A bug fix"},
                {"type": "docs", "description": "Documentation only changes"},
                {"type": "chore", "description": "Changes to the build process or auxiliary tools and libraries"},
                {"type": "style", "description": "Changes that do not affect the meaning of the code (white-space, formatting, missing semicolons, etc)"},
                {"type": "refactor", "description": "A code change that neither fixes a bug nor adds a feature"},
                {"type": "perf", "description": "A code change that improves performance"},
                {"type": "test", "description": "Adding missing tests or correcting existing tests"},
                {"type": "build", "description": "Changes that affect the build system or external dependencies"},
                {"type": "ci", "description": "Changes to our CI configuration files and scripts"}
            ],
            "validation_rules": {
                "subject": {
                    "min_length": 5,
                    "max_length": 72,
                    "required_type_prefix": True, # e.g., "feat:"
                    "type_scope_delimiter": ":", # e.g., "feat(scope):"
                    "scope_start_delimiter": "(",
                    "scope_end_delimiter": ")",
                    "enforce_lowercase_type": True, # "feat" vs "Feat"
                    "no_trailing_period": True, # "feat: message."
                    "no_leading_space": True, # "feat:  message"
                    "first_letter_uppercase": False # "feat: Message" vs "feat: message"
                },
                "body": {
                    "max_line_length": 72,
                    "required": False,
                    "blank_line_after_subject": True
                },
                "footer": {
                    "max_line_length": 72,
                    "required": False,
                    "blank_line_before_footer": True
                }
            },
            "default_commit_scope": None
        }

    def _load_and_merge_config_file(self, file_path: str):
        """
        Loads configuration from the specified JSON file and merges it with the current config.
        User-defined settings in the file will override default settings.

        Args:
            file_path (str): The path to the JSON configuration file.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                file_config = json.load(f)
            self._config = self._merge_dicts(self._config, file_config)
        except FileNotFoundError:
            # This case should ideally not be reached if os.path.exists() is checked
            # before calling this method, but it provides robustness.
            sys.stderr.write(f"Warning: Configuration file not found at '{file_path}' during load attempt.\n")
        except json.JSONDecodeError:
            sys.stderr.write(f"Warning: Invalid JSON format in configuration file '{file_path}'. Using available configuration.\n")
        except Exception as e:
            sys.stderr.write(f"Warning: An unexpected error occurred while loading config file '{file_path}': {e}. Using available configuration.\n")

    def _merge_dicts(self, default_dict: dict, custom_dict: dict) -> dict:
        """
        Recursively merges a custom dictionary into a default dictionary.
        Values from `custom_dict` will override values in `default_dict`.
        This handles nested dictionaries correctly.

        Args:
            default_dict (dict): The base dictionary (e.g., default configuration).
            custom_dict (dict): The dictionary to merge into the base (e.g., user config).

        Returns:
            dict: The merged dictionary.
        """
        merged = default_dict.copy()
        for key, value in custom_dict.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_dicts(merged[key], value)
            else:
                merged[key] = value
        return merged

    def get(self, key: str, default=None):
        """
        Safely retrieves a configuration value by key.
        Supports accessing nested values using dot notation (e.g., "validation_rules.subject.max_length").

        Args:
            key (str): The configuration key to retrieve.
            default (any, optional): The default value to return if the key is not found.

        Returns:
            any: The configuration value or the specified default.
        """
        keys = key.split('.')
        current_level = self._config
        for k in keys:
            if isinstance(current_level, dict) and k in current_level:
                current_level = current_level[k]
            else:
                return default
        return current_level

    @property
    def commit_types(self) -> list:
        """Returns the list of configured commit types."""
        return self.get("commit_types", [])

    @property
    def validation_rules(self) -> dict:
        """Returns the dictionary of all validation rules."""
        return self.get("validation_rules", {})

    @property
    def subject_rules(self) -> dict:
        """Returns the dictionary of subject validation rules."""
        return self.get("validation_rules.subject", {})

    @property
    def body_rules(self) -> dict:
        """Returns the dictionary of body validation rules."""
        return self.get("validation_rules.body", {})

    @property
    def footer_rules(self) -> dict:
        """Returns the dictionary of footer validation rules."""
        return self.get("validation_rules.footer", {})

    @property
    def default_commit_scope(self) -> str | None:
        """Returns the default commit scope, or None if not set."""
        return self.get("default_commit_scope", None)

    def save_config(self, file_path: str) -> bool:
        """
        Saves the current configuration to a specified JSON file.
        This can be useful if the CLI allows users to modify config via commands.

        Args:
            file_path (str): The path where the configuration should be saved.

        Returns:
            bool: True if the configuration was saved successfully, False otherwise.
        """
        try:
            # Ensure the directory exists before writing the file
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2)
            return True
        except Exception as e:
            sys.stderr.write(f"Error: Could not save configuration to '{file_path}': {e}\n")
            return False

    def reset_to_default(self):
        """Resets the configuration to its initial default state."""
        self._config = self._load_default_config()