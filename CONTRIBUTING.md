# Contributing

Thanks for wanting to contribute! Please follow these guidelines to make reviews faster and keep the project healthy.

## How to contribute

1. Fork the repository and create a feature branch: `git checkout -b feat/my-change`
2. Keep commits small and focused. Use present-tense, imperative commit messages.
3. Run linters and tests locally before opening a PR:
   - `pip install -r requirements.txt`
   - `black --check src/`
   - `pylint src/`
4. Open a Pull Request against `main` with a clear description and link to any related issues.

## Pull Request Checklist

- [ ] Branch name follows `feat/`, `fix/`, `docs/`, or `chore/` convention
- [ ] Tests added or updated where applicable
- [ ] Code formatted with Black and isort
- [ ] No secrets committed (.env excluded)
- [ ] CI checks pass

## Code style
Follow the existing Python style configured in `pyproject.toml` (Black, isort). Keep functions small and well-documented.

## Tests
Add unit tests for new logic where practical. Tests should be runnable via `pytest` if present.

## Communication
If your change is large or architectural, open an issue first to discuss design and scope.

Thank you for improving the project! 🙏
