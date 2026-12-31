"""Check real rendered frames with the overlay disabled."""
from pathlib import Path

import pygame

shots = sorted(Path("shots").glob("pass*.png"))
assert len(shots) == 12, shots
frames = set()
for shot in shots:
    image = pygame.image.load(str(shot))
    w, h = image.get_size()
    pixels = pygame.image.tobytes(image, "RGB")
    assert max(pixels) - min(pixels) > 15, shot
    frames.add(pixels)
    if shot.stem == "pass06":
        assert min(image.get_at((w // 2, h // 2))[:3]) >= 250, "Missing stencil silhouette"
        assert max(image.get_at((2, 2))[:3]) <= 5, "Stencil leaked into background"
assert len(frames) == 12, "Duplicate render passes"
print("12 distinct passes, stencil center and background verified.")
