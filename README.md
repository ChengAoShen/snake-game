# snake-game

A simple Snake game built with Python and Pygame.

## Download Release Binaries

You can run the game without installing Python by downloading the latest binaries from
GitHub Releases.

- Linux: `snake-game-linux-x86_64`
- Windows: `snake-game-windows-x86_64.exe`

Linux run example:

```bash
chmod +x snake-game-linux-x86_64
./snake-game-linux-x86_64
```

## Requirements

- Python `>=3.10`
- `uv`

## Setup

```bash
uv sync
```

## Run

```bash
uv run python main.py
```

## Controls

- `WASD` / Arrow keys: move (only while RUNNING)
- `Enter` or `Space`: start from START screen
- `Space`: pause / resume while running
- `R`: restart only when GAME_OVER
- `F11` or `Alt+Enter`: toggle fullscreen (keeps gameplay scale and aspect ratio)
- `Esc`: quit

## Gameplay Notes

- Wall behavior is wrap-around.
- Direct reverse movement is blocked.
- Self-collision ends the game.
- Food and snake are restricted to the playable area below the HUD.

## Scoring and Difficulty

- Current score is shown in the HUD.
- Best score is persisted in a per-user data directory:
  - Linux: `$XDG_DATA_HOME/snake-game/best_score.json` (or `~/.local/share/snake-game/best_score.json`)
  - Windows: `%APPDATA%\snake-game\best_score.json`
- Snake speed increases by 1 FPS every 5 points.
- Base speed is 10 FPS, capped at 18 FPS.
- Current run time is shown as `Time: MM:SS`.
- Time only accumulates while the game state is RUNNING.

## Release Automation

This repository includes GitHub Actions workflows:

- `.github/workflows/ci.yml`: verifies dependency sync and Python syntax on Linux/Windows.
- `.github/workflows/release.yml`: builds single-file binaries and publishes a GitHub Release on tag push.

To publish a new version:

```bash
git tag v0.1.0
git push origin v0.1.0
```

Pushing a `v*` tag triggers automatic build and release upload for Linux and Windows.
