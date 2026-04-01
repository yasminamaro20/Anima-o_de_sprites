from __future__ import annotations

from pathlib import Path

# None = usar canal alpha nativo da imagem (sem colorkey)
BACKGROUND_KEY = None
WINDOW_SIZE = (960, 540)
FPS = 60
SPRITE_SCALE = 3
GROUND_Y = 470

# Coordenadas extraidas automaticamente do sprite_novo.png
# Row 0 (Y:11-93)  = idle  - 7 frames
# Row 3 (Y:288-377)= walk  - 9 frames
# Row 4 (Y:392-471)= run   - 11 frames
ANIMATIONS = {
    "idle": {
        "fps": 8,
        "frames": (
            (7, 11, 90, 83),
            (113, 11, 87, 83),
            (218, 11, 86, 83),
            (324, 11, 84, 83),
            (426, 11, 86, 83),
            (528, 11, 88, 83),
            (630, 11, 90, 83),
        ),
    },
    "walk": {
        "fps": 12,
        "frames": (
            (6, 288, 90, 90),
            (112, 288, 89, 90),
            (219, 288, 87, 90),
            (318, 288, 91, 90),
            (420, 288, 91, 90),
            (524, 288, 91, 90),
            (628, 288, 91, 90),
            (732, 288, 91, 90),
            (837, 288, 89, 90),
        ),
    },
    "run": {
        "fps": 18,
        "frames": (
            (5, 392, 88, 80),
            (109, 392, 89, 80),
            (214, 392, 89, 80),
            (318, 392, 89, 80),
            (423, 392, 89, 80),
            (528, 392, 91, 80),
            (631, 392, 89, 80),
            (734, 392, 89, 80),
            (837, 392, 89, 80),
            (940, 392, 89, 80),
            (1043, 392, 89, 80),
        ),
    },
}


def find_sprite_sheet(base_dir: Path) -> Path:
    """Find the provided PNG either in the project root or in ./assets."""
    candidates = []
    search_roots = (base_dir, base_dir / "assets")
    for root in search_roots:
        if not root.exists():
            continue
        candidates.extend(sorted(root.glob("*.png")))

    if not candidates:
        raise FileNotFoundError(
            "Nenhuma spritesheet PNG foi encontrada. Coloque o arquivo na raiz do projeto ou em ./assets."
        )

    preferred = [
        candidate
        for candidate in candidates
        if "sprite_novo" in candidate.name.lower()
        or "novo" in candidate.name.lower()
        or "super sonic" in candidate.name.lower()
        or "sonic" in candidate.name.lower()
    ]
    return preferred[0] if preferred else candidates[0]
