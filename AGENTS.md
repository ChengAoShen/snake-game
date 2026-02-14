# AGENTS.md

## Purpose
This document is the operating guide for coding agents working in this repository.
It defines commands, style rules, and expected engineering behavior.

## Project Context
- Name: `snake-game`
- Language: Python
- Python version: `>=3.10`
- Package/dependency workflow: `uv`
- Main dependency: `pygame>=2.6.1`
- Current entry script: `main.py`
- Current phase: early bootstrap (small codebase, no tests committed yet)

## Repository Layout
- `main.py`: executable script entry.
- `pyproject.toml`: project metadata and dependencies.
- `uv.lock`: locked dependency graph.
- `.gitignore`: ignore list.
- `README.md`: currently minimal.

## Environment Setup Commands
- Sync dependencies: `uv sync`
- Confirm Python: `uv run python --version`
- Add runtime dependency: `uv add <package>`
- Add dev dependency: `uv add --dev <package>`

## Run Commands
- Run app/game: `uv run python main.py`
- Future package-mode run (if package structure is introduced):
  - `uv run python -m snake_game`

## Lint / Format / Type Commands
The repo does not currently pin lint/type tools in `pyproject.toml`.
When available, agents should use these commands consistently.

- Lint: `uv run ruff check .`
- Lint autofix: `uv run ruff check . --fix`
- Format: `uv run ruff format .`
- Type check: `uv run mypy .`

If missing, install first:
- `uv add --dev ruff mypy pytest`

## Test Commands
Tests are not yet present, but all future tests should use `pytest`.

- Run all tests: `uv run pytest`
- Verbose run: `uv run pytest -v`
- Single file: `uv run pytest tests/test_game.py`
- Single test (important):
  - `uv run pytest tests/test_game.py::test_snake_moves_right`
- Keyword filter: `uv run pytest -k "movement"`
- Stop early: `uv run pytest -x`

## Test Conventions
- Put tests in `tests/`.
- Name files `test_*.py`.
- Name test functions `test_*`.
- Keep tests deterministic and fast.
- Avoid real-time sleeps for gameplay logic tests.
- Separate pure logic from rendering so logic is testable.

## Coding Style Baseline
Follow PEP 8 and the project-specific conventions below.

## Imports
- Order imports by group:
  1. Python standard library
  2. Third-party packages (`pygame`, etc.)
  3. Local modules
- Separate groups with one blank line.
- Prefer explicit imports; avoid wildcard imports.
- Avoid function-local imports unless needed for cycles/startup optimization.

## Formatting
- Use 4 spaces for indentation.
- Target max line length: 88.
- End files with a trailing newline.
- Keep functions small and focused.
- Use trailing commas in multiline structures when useful for cleaner diffs.
- Do not add comments for obvious code; comments should explain intent, not syntax.

## Type Usage
- Add type hints for public functions and methods.
- Type parameters and return values.
- Prefer concrete types (`list[int]`, `dict[str, int]`) when clear.
- Avoid `Any` unless unavoidable.
- Use explicit optional types (`T | None`).

## Naming Rules
- Modules/files: `snake_case.py`
- Variables/functions: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Internal helpers: `_leading_underscore`
- Boolean names should read as predicates (`is_alive`, `has_food`).

## Pygame Architecture Expectations
- Keep game loop stages explicit:
  - input handling
  - state update
  - rendering
- Keep rendering side effects out of pure gameplay/state logic.
- Centralize tunable constants (FPS, tile size, colors, speed).
- Avoid hidden global mutable state when explicit state passing is practical.
- Keep collision and bounds logic straightforward and easy to test.

## Error Handling
- Fail fast for invalid state/configuration.
- Raise specific exceptions instead of generic exceptions.
- Never use bare `except:`.
- Catch only when recovery or user-facing messaging is possible.
- Use actionable error messages.

## Git and Change Hygiene
- Make focused changes only for requested scope.
- Do not modify unrelated files.
- Preserve user edits in dirty worktrees.
- Keep diffs minimal and readable.
- Update tests/docs when behavior changes.

## Documentation Expectations
- Update `README.md` when setup/run instructions change.
- Add concise docstrings for non-obvious public APIs.
- Keep command examples aligned with actual tooling.

## Performance and Determinism
- Keep movement/collision logic deterministic.
- Avoid avoidable per-frame allocations.
- Keep update paths simple enough for unit tests.

## Security and Safety
- Never commit secrets, keys, or tokens.
- Avoid unsafe dynamic execution patterns.
- Validate external input if file/network features are added.

## Cursor / Copilot Rules Check
Checked locations:
- `.cursor/rules/`
- `.cursorrules`
- `.github/copilot-instructions.md`

Current repository status:
- No Cursor rule files found.
- No Copilot instructions file found.

If these files are added later, treat them as higher-priority repository instructions.

## Agent Checklist
Before coding:
- Read `AGENTS.md` and `pyproject.toml`.
- Inspect affected files for existing patterns.

Before finishing:
- Run the relevant lint/format/type/test commands that exist.
- If tests exist, run at least one targeted single test for changed logic.
- Verify no unrelated files changed.
- Report concise change notes with touched file paths.
