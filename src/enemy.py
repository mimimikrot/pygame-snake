"""Hostile and collectible entities: walls (obstacles), food and bonuses."""
import random

import pygame

from settings import (CELL, GRID_W, GRID_H, HUD_H, FOOD_COLOR, BONUS_COLOR, WALL_COLOR)


class GridSprite(pygame.sprite.Sprite):
    def __init__(self, cell, color, shape="rect"):
        super().__init__()
        self.cell = cell
        self.image = pygame.Surface((CELL - 2, CELL - 2), pygame.SRCALPHA)
        r = self.image.get_rect()
        if shape == "circle":
            pygame.draw.circle(self.image, color, r.center, r.width // 2 - 1)
        elif shape == "diamond":
            pts = [(r.centerx, 1), (r.right - 1, r.centery), (r.centerx, r.bottom - 1), (1, r.centery)]
            pygame.draw.polygon(self.image, color, pts)
        else:
            pygame.draw.rect(self.image, color, r, border_radius=3)
        self.rect = self.image.get_rect(topleft=(cell[0] * CELL + 1, cell[1] * CELL + HUD_H + 1))


class Wall(GridSprite):
    """Obstacle: touching it costs one life (the 'enemy')."""

    def __init__(self, cell):
        super().__init__(cell, WALL_COLOR, "rect")


class Food(GridSprite):
    def __init__(self, cell):
        super().__init__(cell, FOOD_COLOR, "circle")
        self.points = 10


class Bonus(GridSprite):
    """Temporary bonus worth more points; disappears after a few seconds."""

    LIFETIME_MS = 6000

    def __init__(self, cell):
        super().__init__(cell, BONUS_COLOR, "diamond")
        self.points = 50
        self.born = pygame.time.get_ticks()

    def expired(self):
        return pygame.time.get_ticks() - self.born > self.LIFETIME_MS


def free_cell(occupied):
    """Random grid cell that is not in `occupied`."""
    while True:
        cell = (random.randrange(GRID_W), random.randrange(GRID_H))
        if cell not in occupied:
            return cell
