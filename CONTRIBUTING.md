# Contributing to Subtitle QC

Thank you for your interest in contributing! This document provides guidelines for development.

## Development Setup

### Prerequisites
- Python 3.9 or higher
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/jaden20030518-lgtm/bilingual-subtitle-workflow.git
cd bilingual-subtitle-workflow
```

2. Install in development mode:
```bash
pip install -e ".[dev]"
```

Or if you encounter pip issues, you can use the development wrapper:
```bash
python3 subtitle-qc.py --help
```

### Project Structure

```
bilingual-subtitle-workflow/
├── src/subtitle_qc/          # Main package
│   ├── __init__.py           # Package metadata
│   ├── cli.py                # Command-line interface
│   ├── core.py               # Validation logic
│   ├── formats.py            # SRT/ASS parsers
│   ├── config.py             # Configuration management
│   └── output.py             # Output formatting
├── tests/                     # Test suite
├── examples/                  # Sample subtitle files
├── references/                # Documentation
└── pyproject.toml            # Package configuration
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage (requires pytest-cov)
pytest --cov=subtitle_qc --cov-report=html

# Run specific test file
pytest tests/test_subtitle_qc.py -v
```

## Code Style

We use modern Python tooling for code quality:

- **Black**: Code formatting (100 char line length)
- **Ruff**: Fast linting
- **Mypy**: Static type checking

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type check
mypy src/
```

## Adding New Features

### Adding a New Validator

1. Add validation logic to `src/subtitle_qc/core.py`
2. Update the `qc_cues()` function to call your validator
3. Add tests in `tests/test_subtitle_qc.py`
4. Update documentation

### Adding a New Format

1. Create parser in `src/subtitle_qc/formats.py`
2. Update `load_cues()` to handle the new extension
3. Add format-specific tests
4. Document the new format in README

### Adding a New Command

1. Add command parser in `src/subtitle_qc/cli.py` → `parse_args()`
2. Add command handler in `main()`
3. Add tests for the new command
4. Update help documentation

## Configuration

The tool supports YAML configuration files:

- Project config: `.subtitle_qc.yml` (in current directory)
- User config: `~/.subtitle_qc.yml` (in home directory)

See `.subtitle_qc.example.yml` for available options.

## Testing Changes

Before submitting a PR:

1. Run the full test suite: `pytest`
2. Test with example files: `python3 subtitle-qc.py qc examples/caa_bilingual.srt`
3. Verify formatting: `black --check src/ tests/`
4. Check types: `mypy src/`

## Pull Request Guidelines

- **Branch naming**: `feature/your-feature` or `fix/your-fix`
- **Commit messages**: Use clear, descriptive messages
- **Tests**: Add tests for new features
- **Documentation**: Update README if adding user-facing features
- **Code style**: Follow Black formatting and pass Ruff checks

## Questions or Issues?

- Open an issue on GitHub
- Check existing issues for similar problems
- Provide minimal reproduction examples for bugs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
