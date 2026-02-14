import json
import os
import random
import sys
from enum import Enum, auto
from pathlib import Path

import pygame

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
INTEGER_SCALING = True
CELL_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE
HUD_HEIGHT = 40
PLAYFIELD_TOP = HUD_HEIGHT
PLAYFIELD_HEIGHT = WINDOW_HEIGHT - PLAYFIELD_TOP
PLAYFIELD_ROWS = PLAYFIELD_HEIGHT // CELL_SIZE
BASE_FPS = 10
SCORE_PER_SPEED_STEP = 5
MAX_FPS = 18
APP_NAME = "snake-game"

BACKGROUND_COLOR = (18, 22, 28)
SNAKE_COLOR = (74, 196, 120)
HEAD_COLOR = (42, 160, 92)
FOOD_COLOR = (220, 88, 88)
TEXT_COLOR = (236, 241, 247)
GRID_COLOR = (33, 38, 46)
PANEL_COLOR = (12, 15, 20)

DIRECTION_UP = (0, -1)
DIRECTION_DOWN = (0, 1)
DIRECTION_LEFT = (-1, 0)
DIRECTION_RIGHT = (1, 0)

KEY_DIRECTIONS: dict[int, tuple[int, int]] = {
    pygame.K_w: DIRECTION_UP,
    pygame.K_UP: DIRECTION_UP,
    pygame.K_s: DIRECTION_DOWN,
    pygame.K_DOWN: DIRECTION_DOWN,
    pygame.K_a: DIRECTION_LEFT,
    pygame.K_LEFT: DIRECTION_LEFT,
    pygame.K_d: DIRECTION_RIGHT,
    pygame.K_RIGHT: DIRECTION_RIGHT,
}


class GameState(Enum):
    START = auto()
    RUNNING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


def get_user_data_dir() -> Path:
    if sys.platform.startswith("win"):
        app_data = os.environ.get("APPDATA")
        if app_data:
            return Path(app_data) / APP_NAME
        return Path.home() / "AppData" / "Roaming" / APP_NAME

    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    if xdg_data_home:
        return Path(xdg_data_home) / APP_NAME

    return Path.home() / ".local" / "share" / APP_NAME


def get_best_score_path() -> Path:
    return get_user_data_dir() / "best_score.json"


def is_opposite(
    new_direction: tuple[int, int], current_direction: tuple[int, int]
) -> bool:
    return (
        new_direction[0] + current_direction[0] == 0
        and new_direction[1] + current_direction[1] == 0
    )


def get_video_driver_candidates() -> list[str | None]:
    configured_driver = os.environ.get("SDL_VIDEODRIVER")
    if configured_driver:
        return [configured_driver]

    candidates: list[str | None] = []
    if os.environ.get("WSL_DISTRO_NAME"):
        if os.environ.get("WAYLAND_DISPLAY"):
            candidates.append("wayland")
        if os.environ.get("DISPLAY"):
            candidates.append("x11")

    candidates.append(None)
    return candidates


def create_game_window() -> pygame.Surface:
    init_errors: list[str] = []

    for driver in get_video_driver_candidates():
        if driver is None:
            os.environ.pop("SDL_VIDEODRIVER", None)
        else:
            os.environ["SDL_VIDEODRIVER"] = driver

        pygame.init()
        try:
            return pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        except pygame.error as exc:
            init_errors.append(f"{driver or 'default'} -> {exc}")
            pygame.quit()

    details = "; ".join(init_errors)
    raise RuntimeError(f"Unable to initialize pygame display: {details}")


def load_best_score() -> int:
    best_score_path = get_best_score_path()
    try:
        raw_text = best_score_path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return 0

    if isinstance(data, dict):
        candidate = data.get("best_score", 0)
    else:
        candidate = data

    if isinstance(candidate, bool) or not isinstance(candidate, int):
        return 0

    return max(candidate, 0)


def set_display_mode(fullscreen: bool) -> pygame.Surface:
    if fullscreen:
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    return pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))


def calculate_viewport(
    display_size: tuple[int, int], integer_scaling: bool = INTEGER_SCALING
) -> pygame.Rect:
    display_width, display_height = display_size
    width_ratio = display_width / WINDOW_WIDTH
    height_ratio = display_height / WINDOW_HEIGHT
    scale_ratio = min(width_ratio, height_ratio)

    if integer_scaling and scale_ratio >= 1:
        scale_ratio = float(int(scale_ratio))

    target_width = max(1, int(WINDOW_WIDTH * scale_ratio))
    target_height = max(1, int(WINDOW_HEIGHT * scale_ratio))
    left = (display_width - target_width) // 2
    top = (display_height - target_height) // 2
    return pygame.Rect(left, top, target_width, target_height)


def save_best_score(best_score: int) -> None:
    if best_score < 0:
        raise ValueError("best_score must be non-negative")

    best_score_path = get_best_score_path()
    payload = {"best_score": best_score}
    temp_path = best_score_path.with_suffix(".tmp")
    try:
        best_score_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path.write_text(json.dumps(payload), encoding="utf-8")
        temp_path.replace(best_score_path)
    except OSError as exc:
        print(f"Warning: unable to save best score: {exc}", file=sys.stderr)


def get_current_fps(score: int) -> int:
    speed_steps = max(score, 0) // SCORE_PER_SPEED_STEP
    return min(BASE_FPS + speed_steps, MAX_FPS)


def format_elapsed_time(total_seconds: float) -> str:
    whole_seconds = max(0, int(total_seconds))
    minutes, seconds = divmod(whole_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def generate_food(snake: list[tuple[int, int]]) -> tuple[int, int] | None:
    snake_cells = set(snake)
    available_cells = [
        (x_pos, y_pos)
        for x_pos in range(GRID_WIDTH)
        for y_pos in range(PLAYFIELD_ROWS)
        if (x_pos, y_pos) not in snake_cells
    ]
    if not available_cells:
        return None

    return random.choice(available_cells)


def create_initial_snake() -> list[tuple[int, int]]:
    start_x = GRID_WIDTH // 2
    start_y = PLAYFIELD_ROWS // 2
    return [
        (start_x, start_y),
        (start_x - 1, start_y),
        (start_x - 2, start_y),
    ]


def reset_game() -> tuple[
    list[tuple[int, int]],
    tuple[int, int],
    tuple[int, int],
    tuple[int, int] | None,
    int,
]:
    snake = create_initial_snake()
    current_direction = DIRECTION_RIGHT
    next_direction = DIRECTION_RIGHT
    food = generate_food(snake)
    score = 0
    return snake, current_direction, next_direction, food, score


def draw_grid(screen: pygame.Surface) -> None:
    for x_pos in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(
            screen, GRID_COLOR, (x_pos, PLAYFIELD_TOP), (x_pos, WINDOW_HEIGHT)
        )
    for y_pos in range(PLAYFIELD_TOP, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y_pos), (WINDOW_WIDTH, y_pos))


def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    score: int,
    best_score: int,
    elapsed_time: str,
    current_fps: int,
    state: GameState,
) -> None:
    hud_rect = pygame.Rect(0, 0, WINDOW_WIDTH, HUD_HEIGHT)
    pygame.draw.rect(screen, PANEL_COLOR, hud_rect)
    score_surface = font.render(
        f"Score: {score}  Best: {best_score}  Time: {elapsed_time}",
        True,
        TEXT_COLOR,
    )
    status_surface = font.render(
        f"Speed: {current_fps}  State: {state.name.title()}",
        True,
        TEXT_COLOR,
    )
    screen.blit(score_surface, (12, 10))
    status_rect = status_surface.get_rect(topright=(WINDOW_WIDTH - 12, 10))
    screen.blit(status_surface, status_rect)


def draw_overlay_message(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    body_font: pygame.font.Font,
    title: str,
    body: str,
    footer: str | None = None,
) -> None:
    panel = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    panel.fill((5, 8, 12, 165))
    screen.blit(panel, (0, 0))

    title_surface = title_font.render(title, True, TEXT_COLOR)
    body_surface = body_font.render(body, True, TEXT_COLOR)
    title_rect = title_surface.get_rect(
        center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 26)
    )
    body_rect = body_surface.get_rect(
        center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 24)
    )
    screen.blit(title_surface, title_rect)
    screen.blit(body_surface, body_rect)

    if footer is not None:
        footer_surface = body_font.render(footer, True, TEXT_COLOR)
        footer_rect = footer_surface.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 62)
        )
        screen.blit(footer_surface, footer_rect)


def main() -> None:
    display_surface = create_game_window()
    game_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    viewport = calculate_viewport(display_surface.get_size())
    scaled_surface: pygame.Surface | None = None
    fullscreen = False
    driver = pygame.display.get_driver()
    if driver == "offscreen":
        print(
            "Warning: SDL is using offscreen driver; no game window will appear.",
            file=sys.stderr,
        )
        print(
            "In WSL2, ensure WSLg is enabled and try setting SDL_VIDEODRIVER=wayland or x11.",
            file=sys.stderr,
        )
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 72)
    body_font = pygame.font.Font(None, 36)
    hud_font = pygame.font.Font(None, 28)

    snake, current_direction, next_direction, food, score = reset_game()
    best_score = load_best_score()
    record_broken = False
    elapsed_seconds = 0.0
    last_tick_ms = pygame.time.get_ticks()
    state = GameState.START
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F11 or (
                    event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT
                ):
                    fullscreen = not fullscreen
                    display_surface = set_display_mode(fullscreen)
                    viewport = calculate_viewport(display_surface.get_size())
                    scaled_surface = None
                elif state == GameState.START and event.key in (
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                ):
                    state = GameState.RUNNING
                    last_tick_ms = pygame.time.get_ticks()
                elif state == GameState.PAUSED and event.key == pygame.K_SPACE:
                    state = GameState.RUNNING
                    last_tick_ms = pygame.time.get_ticks()
                elif state == GameState.RUNNING and event.key == pygame.K_SPACE:
                    state = GameState.PAUSED
                elif state == GameState.GAME_OVER and event.key == pygame.K_r:
                    snake, current_direction, next_direction, food, score = reset_game()
                    record_broken = False
                    elapsed_seconds = 0.0
                    state = GameState.RUNNING
                    last_tick_ms = pygame.time.get_ticks()
                elif state == GameState.RUNNING and event.key in KEY_DIRECTIONS:
                    candidate_direction = KEY_DIRECTIONS[event.key]
                    if not is_opposite(candidate_direction, current_direction):
                        next_direction = candidate_direction

        now_ms = pygame.time.get_ticks()
        delta_seconds = (now_ms - last_tick_ms) / 1000
        last_tick_ms = now_ms
        if state == GameState.RUNNING:
            elapsed_seconds += delta_seconds

        if state == GameState.RUNNING:
            current_direction = next_direction
            head_x, head_y = snake[0]
            delta_x, delta_y = current_direction
            new_head = (
                (head_x + delta_x) % GRID_WIDTH,
                (head_y + delta_y) % PLAYFIELD_ROWS,
            )
            is_eating = food is not None and new_head == food
            blocked_cells = snake if is_eating else snake[:-1]

            if new_head in blocked_cells:
                state = GameState.GAME_OVER
            else:
                snake.insert(0, new_head)
                if is_eating:
                    score += 1
                    if score > best_score:
                        best_score = score
                        record_broken = True
                        save_best_score(best_score)
                    food = generate_food(snake)
                    if food is None:
                        state = GameState.GAME_OVER
                else:
                    snake.pop()

        game_surface.fill(BACKGROUND_COLOR)
        draw_grid(game_surface)
        if food is not None:
            outer_food_rect = pygame.Rect(
                food[0] * CELL_SIZE + 2,
                PLAYFIELD_TOP + food[1] * CELL_SIZE + 2,
                CELL_SIZE - 4,
                CELL_SIZE - 4,
            )
            inner_food_rect = pygame.Rect(
                food[0] * CELL_SIZE + 6,
                PLAYFIELD_TOP + food[1] * CELL_SIZE + 6,
                CELL_SIZE - 12,
                CELL_SIZE - 12,
            )
            pygame.draw.rect(game_surface, FOOD_COLOR, outer_food_rect, border_radius=6)
            pygame.draw.rect(
                game_surface,
                (248, 184, 184),
                inner_food_rect,
                border_radius=6,
            )

        for index, (x_pos, y_pos) in enumerate(snake):
            rect = pygame.Rect(
                x_pos * CELL_SIZE,
                PLAYFIELD_TOP + y_pos * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            if index == 0:
                pygame.draw.rect(game_surface, HEAD_COLOR, rect)
                pygame.draw.rect(game_surface, (212, 255, 229), rect, width=2)
            else:
                body_rect = rect.inflate(-2, -2)
                pygame.draw.rect(game_surface, SNAKE_COLOR, body_rect)

        current_fps = get_current_fps(score)
        elapsed_time = format_elapsed_time(elapsed_seconds)
        draw_hud(
            game_surface,
            hud_font,
            score,
            best_score,
            elapsed_time,
            current_fps,
            state,
        )

        if state == GameState.START:
            draw_overlay_message(
                game_surface,
                title_font,
                body_font,
                "Snake Game",
                "Press Enter or Space to Start",
            )
        elif state == GameState.PAUSED:
            draw_overlay_message(
                game_surface,
                title_font,
                body_font,
                "Paused",
                "Press Space to Continue",
            )
        elif state == GameState.GAME_OVER:
            game_over_footer = "Press R to Restart"
            if record_broken:
                game_over_footer = "New Record! Press R to Restart"
            draw_overlay_message(
                game_surface,
                title_font,
                body_font,
                "Game Over",
                f"Score: {score}  Best: {best_score}  Time: {elapsed_time}",
                game_over_footer,
            )

        display_surface.fill((0, 0, 0))
        if viewport.size == (WINDOW_WIDTH, WINDOW_HEIGHT):
            display_surface.blit(game_surface, viewport.topleft)
        else:
            if scaled_surface is None or scaled_surface.get_size() != viewport.size:
                scaled_surface = pygame.Surface(viewport.size)
            pygame.transform.scale(game_surface, viewport.size, scaled_surface)
            display_surface.blit(scaled_surface, viewport.topleft)

        pygame.display.flip()
        clock.tick(current_fps)

    pygame.quit()


if __name__ == "__main__":
    main()
