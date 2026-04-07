# GitCommitGuide

A command-line interface tool designed to assist developers in writing standardized and conventional Git commit messages. It allows users to generate commit message templates based on predefined types (e.g., `feat`, `fix`, `docs`, `chore`), validate custom messages against configurable rules (like subject length, required prefixes, body format), and store common commit types and their descriptions. This helps teams maintain a consistent and readable commit history, improving code review and automated release note generation. The tool uses a flat-file (e.g., JSON or YAML) for storing configuration and templates, making it easy to manage project-specific conventions. It can be optionally integrated as a pre-commit hook to enforce standards before commits are made.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd gitcommitguide
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start GitCommitGuide.

## Project Structure

```
├── cli.py
├── config.py
├── commit_service.py
├── git_hooks.py
├── template_manager.py
├── requirements.txt
└── README.md
```

## Modules

- **cli**: Core module for cli functionality.
- **config**: Core module for config functionality.
- **core**: Core module for core functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
