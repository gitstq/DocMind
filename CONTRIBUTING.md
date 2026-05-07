# Contributing to DocMind

Thank you for your interest in contributing to DocMind! This document provides guidelines and instructions for contributing.

## 🌟 Ways to Contribute

- **Bug Reports**: Submit issues for bugs you encounter
- **Feature Requests**: Suggest new features or improvements
- **Code Contributions**: Submit pull requests with bug fixes or new features
- **Documentation**: Help improve or translate documentation
- **Examples**: Share example use cases

## 🐛 Reporting Bugs

Before submitting a bug report, please:

1. Check if the issue has already been reported
2. Use a clear and descriptive title
3. Include steps to reproduce the problem
4. Describe the expected behavior vs actual behavior
5. Include your environment details (Python version, OS, etc.)

## 💡 Requesting Features

Feature requests are welcome! Please:

1. Use a clear and descriptive title
2. Provide a detailed description of the proposed feature
3. Explain why this feature would be useful
4. List any alternatives you've considered

## 🔧 Pull Request Process

1. **Fork the repository** and create your branch from `main`

2. **Make your changes**:
   - Follow the existing code style
   - Add tests for new functionality
   - Update documentation as needed

3. **Commit your changes**:
   - Use conventional commit messages:
     - `feat:` for new features
     - `fix:` for bug fixes
     - `docs:` for documentation changes
     - `test:` for test additions/changes
     - `refactor:` for code refactoring
   - Example: `feat: add CSV file support`

4. **Push to your fork** and submit a pull request

5. **Wait for review**: Maintainers will review your PR

## 📝 Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Write docstrings for public functions and classes
- Keep functions focused and modular

## 🧪 Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Run with coverage
pytest --cov=docmind tests/
```

## 📚 Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions/classes
- Update examples if needed

## 🌍 Translations

Help translate DocMind to other languages! The README supports multiple languages. Feel free to add more translations.

## ❓ Questions?

Feel free to open an issue with the "question" label, or start a discussion in the repository.

---

Thank you for contributing to DocMind! 🙏
