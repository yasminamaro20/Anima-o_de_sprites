from __future__ import annotations

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
VENDOR_DIR = BASE_DIR / ".vendor"
if VENDOR_DIR.exists():
    sys.path.insert(0, str(VENDOR_DIR))

try:
    import pygame
except ModuleNotFoundError as exc:
    raise SystemExit(
        "Pygame nao esta instalado. Instale com `python3 -m pip install -r requirements.txt`."
    ) from exc

from sprite_config import (
    ANIMATIONS,
    FPS,
    GROUND_Y,
    SPRITE_SCALE,
    WINDOW_SIZE,
    find_sprite_sheet,
)


class SpriteAnimator:
    def __init__(self, animations: dict[str, dict[str, object]]) -> None:
        self.animations = animations
        self.current_name = "idle"
        self.frame_index = 0
        self.frame_timer = 0.0

    def set_animation(self, name: str) -> None:
        if name == self.current_name:
            return
        self.current_name = name
        self.frame_index = 0
        self.frame_timer = 0.0

    def update(self, dt: float) -> None:
        animation = self.animations[self.current_name]
        frames = animation["frames"]
        fps = animation["fps"]
        if len(frames) <= 1:
            return

        self.frame_timer += dt * fps
        while self.frame_timer >= 1.0:
            self.frame_timer -= 1.0
            self.frame_index = (self.frame_index + 1) % len(frames)

    def get_frame(self) -> pygame.Surface:
        animation = self.animations[self.current_name]
        return animation["frames"][self.frame_index]


class Player:
    WALK_SPEED = 220
    RUN_SPEED = 360

    def __init__(self, animator: SpriteAnimator, x: float, y: float) -> None:
        self.animator = animator
        self.x = x
        self.y = y
        self.velocity_x = 0.0
        self.facing = 1
        self.state = "idle"

    def handle_input(self, keys: pygame.key.ScancodeWrapper) -> None:
        move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        axis = int(move_right) - int(move_left)
        if axis != 0:
            self.facing = 1 if axis > 0 else -1

        if axis == 0:
            self.velocity_x = 0.0
            self.state = "idle"
        else:
            self.velocity_x = axis * (self.RUN_SPEED if running else self.WALK_SPEED)
            self.state = "run" if running else "walk"

        self.animator.set_animation(self.state)

    def update(self, dt: float, min_x: int, max_x: int) -> None:
        self.x += self.velocity_x * dt
        self.x = max(min_x, min(max_x, self.x))
        self.animator.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        frame = self.animator.get_frame()
        if self.facing < 0:
            frame = pygame.transform.flip(frame, True, False)

        rect = frame.get_rect(midbottom=(round(self.x), round(self.y)))
        surface.blit(frame, rect)


def load_frame(
    sheet: pygame.Surface, rect: tuple[int, int, int, int]
) -> pygame.Surface:
    x, y, width, height = rect
    # Usa superficie com alpha para preservar a transparencia nativa do sprite
    frame = pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()
    frame.fill((0, 0, 0, 0))
    frame.blit(sheet, (0, 0), pygame.Rect(x, y, width, height))

    if SPRITE_SCALE != 1:
        frame = pygame.transform.scale(
            frame, (width * SPRITE_SCALE, height * SPRITE_SCALE)
        )

    return frame


def build_animations(sheet: pygame.Surface) -> dict[str, dict[str, object]]:
    animations: dict[str, dict[str, object]] = {}
    for name, config in ANIMATIONS.items():
        frames = [load_frame(sheet, rect) for rect in config["frames"]]
        animations[name] = {
            "fps": config["fps"],
            "frames": frames,
        }
    return animations


def draw_background(surface: pygame.Surface) -> None:
    sky_top = (22, 29, 52)
    sky_bottom = (76, 112, 173)
    width, height = surface.get_size()
    for y in range(height):
        blend = y / max(1, height - 1)
        color = (
            int(sky_top[0] + (sky_bottom[0] - sky_top[0]) * blend),
            int(sky_top[1] + (sky_bottom[1] - sky_top[1]) * blend),
            int(sky_top[2] + (sky_bottom[2] - sky_top[2]) * blend),
        )
        pygame.draw.line(surface, color, (0, y), (width, y))

    pygame.draw.rect(surface, (53, 127, 55), (0, GROUND_Y, width, height - GROUND_Y))
    pygame.draw.line(surface, (102, 195, 89), (0, GROUND_Y), (width, GROUND_Y), 6)
    pygame.draw.ellipse(surface, (247, 212, 110), (width - 180, 50, 90, 90))


def draw_hud(
    surface: pygame.Surface, font: pygame.font.Font, sprite_sheet_path: Path, state: str
) -> None:
    lines = (
        "Setas ou WASD para mover | Shift para correr | Esc para sair",
        f"Spritesheet: {sprite_sheet_path.name}",
        f"Animacao atual: {state}",
    )
    panel = pygame.Rect(18, 18, 600, 88)
    overlay = pygame.Surface(panel.size, pygame.SRCALPHA)
    overlay.fill((8, 12, 22, 180))
    surface.blit(overlay, panel)

    for index, line in enumerate(lines):
        text = font.render(line, True, (245, 247, 255))
        surface.blit(text, (panel.x + 16, panel.y + 14 + index * 24))


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 28)

    try:
        sprite_sheet_path = find_sprite_sheet(BASE_DIR)
    except FileNotFoundError as exc:
        pygame.quit()
        raise SystemExit(str(exc)) from exc

    # convert_alpha() preserva o canal de transparencia do sprite_novo.png
    sheet = pygame.image.load(str(sprite_sheet_path)).convert_alpha()

    animations = build_animations(sheet)
    player = Player(SpriteAnimator(animations), x=WINDOW_SIZE[0] // 2, y=GROUND_Y + 8)

    pygame.display.set_caption("Sprite Animation Demo")

    running = True
    horizontal_margin = 90
    while running:
        dt = clock.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        keys = pygame.key.get_pressed()
        player.handle_input(keys)
        player.update(
            dt, min_x=horizontal_margin, max_x=WINDOW_SIZE[0] - horizontal_margin
        )

        draw_background(screen)
        player.draw(screen)
        draw_hud(screen, font, sprite_sheet_path, player.state)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
