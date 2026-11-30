"""Player entity: the snake."""
import pygame

from settings import CELL, GRID_W, GRID_H, HUD_H, SNAKE_HEAD, SNAKE_BODY

UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)


class Segment(pygame.sprite.Sprite):
    """One cell of the snake body."""

    def __init__(self, cell, is_head=False):
        super().__init__()
        self.cell = cell
        self.image = pygame.Surface((CELL - 2, CELL - 2), pygame.SRCALPHA)
        color = SNAKE_HEAD if is_head else SNAKE_BODY
        pygame.draw.rect(self.image, color, self.image.get_rect(), border_radius=6)
        self.rect = self.image.get_rect()
        self.sync()

    def sync(self):
        self.rect.topleft = (self.cell[0] * CELL + 1, self.cell[1] * CELL + HUD_H + 1)


class Snake:
    """Snake made of sprites, moves on a grid and wraps around borders."""

    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = GRID_W // 2, GRID_H // 2
        self.direction = RIGHT
        self._next_direction = RIGHT
        self.segments = [Segment((cx - i, cy), is_head=(i == 0)) for i in range(3)]
        self.group = pygame.sprite.Group(self.segments)
        self._grow = 0

    @property
    def head(self):
        return self.segments[0]

    def cells(self):
        return [s.cell for s in self.segments]

    def turn(self, direction):
        # forbid turning 180 degrees
        if (direction[0] + self.direction[0], direction[1] + self.direction[1]) != (0, 0):
            self._next_direction = direction

    def grow(self, amount=1):
        self._grow += amount

    def step(self):
        """Advance one cell. Returns True if the snake bit itself."""
        self.direction = self._next_direction
        hx, hy = self.head.cell
        new = ((hx + self.direction[0]) % GRID_W, (hy + self.direction[1]) % GRID_H)
        bitten = new in self.cells()[:-1] if self._grow == 0 else new in self.cells()
        # old head becomes body
        self.head.image = Segment(self.head.cell).image
        seg = Segment(new, is_head=True)
        self.segments.insert(0, seg)
        self.group.add(seg)
        if self._grow > 0:
            self._grow -= 1
        else:
            tail = self.segments.pop()
            tail.kill()
        return bitten

    def draw(self, surface):
        self.group.draw(surface)
