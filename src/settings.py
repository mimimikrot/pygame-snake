"""Global game settings and constants."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
SOUNDS_DIR = ASSETS_DIR / "sounds"
IMAGES_DIR = ASSETS_DIR / "images"
HIGHSCORE_FILE = BASE_DIR / "highscore.json"

CELL = 24
GRID_W, GRID_H = 28, 22
HUD_H = 56
WIDTH, HEIGHT = CELL * GRID_W, CELL * GRID_H + HUD_H
FPS = 60

START_LIVES = 3
BASE_SPEED = 8          # snake moves per second
SPEED_STEP = 1          # added every level
FOOD_PER_LEVEL = 5
OBSTACLES_PER_LEVEL = 2

BG = (18, 22, 30)
GRID_COLOR = (26, 32, 44)
SNAKE_HEAD = (90, 220, 120)
SNAKE_BODY = (50, 170, 90)
FOOD_COLOR = (235, 70, 70)
BONUS_COLOR = (250, 200, 60)
WALL_COLOR = (110, 120, 140)
TEXT = (235, 238, 245)
ACCENT = (120, 170, 255)
