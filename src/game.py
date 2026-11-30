"""Game class: state machine (menu / playing / paused / game over), HUD, rules."""
import pygame

from audio import Audio
from enemy import Bonus, Food, Wall, free_cell
from player import DOWN, LEFT, RIGHT, UP, Snake
from settings import (ACCENT, BASE_SPEED, BG, CELL, FOOD_PER_LEVEL, GRID_COLOR, GRID_H, GRID_W,
                      HEIGHT, HUD_H, OBSTACLES_PER_LEVEL, SPEED_STEP, START_LIVES, TEXT, WIDTH)
from storage import load_highscore, save_highscore

MENU, PLAYING, PAUSED, GAME_OVER, HELP = "menu", "playing", "paused", "game_over", "help"


class Button:
    def __init__(self, text, rect, action):
        self.text, self.rect, self.action = text, pygame.Rect(rect), action

    def draw(self, surface, font, hover):
        color = ACCENT if hover else (60, 70, 95)
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        label = font.render(self.text, True, TEXT)
        surface.blit(label, label.get_rect(center=self.rect.center))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake - Pygame project")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.big = pygame.font.Font(None, 72)
        self.audio = Audio()
        self.highscore = load_highscore()
        self.state = MENU
        self.running = True
        self.buttons = self._make_buttons()
        self.new_game()

    # ---------- setup ----------
    def _make_buttons(self):
        cx = WIDTH // 2 - 110
        return [
            Button("Play  (Enter)", (cx, 200, 220, 48), self.start),
            Button("Controls  (H)", (cx, 264, 220, 48), lambda: self.set_state(HELP)),
            Button("Quit  (Esc)", (cx, 328, 220, 48), self.quit),
        ]

    def new_game(self):
        self.snake = Snake()
        self.walls = pygame.sprite.Group()
        self.foods = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()
        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.eaten = 0
        self.move_timer = 0.0
        self.spawn_food()

    def start(self):
        self.new_game()
        self.audio.start_music()
        self.set_state(PLAYING)

    def set_state(self, state):
        self.state = state

    def quit(self):
        self.running = False

    # ---------- helpers ----------
    def occupied(self):
        cells = set(self.snake.cells())
        for g in (self.walls, self.foods, self.bonuses):
            cells.update(s.cell for s in g)
        return cells

    def spawn_food(self):
        self.foods.add(Food(free_cell(self.occupied())))

    def speed(self):
        return BASE_SPEED + (self.level - 1) * SPEED_STEP

    def level_up(self):
        self.level += 1
        for _ in range(OBSTACLES_PER_LEVEL):
            self.walls.add(Wall(free_cell(self.occupied() | self.danger_zone())))

    def danger_zone(self):
        """Cells right in front of the snake head, kept free of new walls."""
        hx, hy = self.snake.head.cell
        dx, dy = self.snake.direction
        return {((hx + dx * i) % GRID_W, (hy + dy * i) % GRID_H) for i in range(1, 5)}

    def lose_life(self):
        self.audio.play("hit")
        self.lives -= 1
        if self.lives <= 0:
            self.game_over()
        else:
            self.snake.reset()

    def game_over(self):
        self.audio.play("gameover")
        self.audio.pause_music(True)
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)
        self.set_state(GAME_OVER)

    # ---------- events ----------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.on_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.state == MENU:
                for b in self.buttons:
                    if b.rect.collidepoint(event.pos):
                        b.action()

    def on_key(self, key):
        if self.state == MENU:
            if key == pygame.K_RETURN:
                self.start()
            elif key == pygame.K_h:
                self.set_state(HELP)
            elif key == pygame.K_ESCAPE:
                self.quit()
        elif self.state == HELP:
            self.set_state(MENU)
        elif self.state == PLAYING:
            moves = {pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
                     pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT}
            if key in moves:
                self.snake.turn(moves[key])
            elif key in (pygame.K_p, pygame.K_ESCAPE):
                self.audio.pause_music(True)
                self.set_state(PAUSED)
        elif self.state == PAUSED:
            if key in (pygame.K_p, pygame.K_ESCAPE):
                self.audio.pause_music(False)
                self.set_state(PLAYING)
            elif key == pygame.K_m:
                self.set_state(MENU)
        elif self.state == GAME_OVER:
            if key == pygame.K_r:
                self.start()
            elif key in (pygame.K_m, pygame.K_ESCAPE):
                self.set_state(MENU)

    # ---------- update ----------
    def update(self, dt):
        if self.state != PLAYING:
            return
        for b in list(self.bonuses):
            if b.expired():
                b.kill()
        self.move_timer += dt
        interval = 1.0 / self.speed()
        while self.move_timer >= interval and self.state == PLAYING:
            self.move_timer -= interval
            self.step()

    def step(self):
        if self.snake.step():
            self.lose_life()
            return
        head = self.snake.head
        if pygame.sprite.spritecollideany(head, self.walls):
            self.lose_life()
            return
        for food in pygame.sprite.spritecollide(head, self.foods, True):
            self.audio.play("eat")
            self.score += food.points * self.level
            self.snake.grow()
            self.eaten += 1
            self.spawn_food()
            if self.eaten % 4 == 0 and not self.bonuses:
                self.bonuses.add(Bonus(free_cell(self.occupied())))
            if self.eaten % FOOD_PER_LEVEL == 0:
                self.level_up()
        for bonus in pygame.sprite.spritecollide(head, self.bonuses, True):
            self.audio.play("bonus")
            self.score += bonus.points * self.level
            self.snake.grow(2)

    # ---------- drawing ----------
    def draw_grid(self):
        for x in range(0, WIDTH, CELL):
            pygame.draw.line(self.screen, GRID_COLOR, (x, HUD_H), (x, HEIGHT))
        for y in range(HUD_H, HEIGHT, CELL):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y))

    def draw_hud(self):
        pygame.draw.rect(self.screen, (28, 34, 48), (0, 0, WIDTH, HUD_H))
        parts = [f"Score: {self.score}", f"Best: {self.highscore}", f"Level: {self.level}",
                 f"Lives: {'<3 ' * self.lives}".rstrip()]
        for i, text in enumerate(parts):
            self.screen.blit(self.font.render(text, True, TEXT), (16 + i * 190, 18))

    def center_text(self, text, y, font=None, color=TEXT):
        label = (font or self.font).render(text, True, color)
        self.screen.blit(label, label.get_rect(center=(WIDTH // 2, y)))

    def overlay(self):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        self.screen.blit(shade, (0, 0))

    def draw(self):
        self.screen.fill(BG)
        if self.state == MENU:
            self.center_text("SNAKE", 110, self.big, ACCENT)
            mouse = pygame.mouse.get_pos()
            for b in self.buttons:
                b.draw(self.screen, self.font, b.rect.collidepoint(mouse))
            self.center_text(f"High score: {self.highscore}", 430)
        elif self.state == HELP:
            self.center_text("Controls", 90, self.big, ACCENT)
            lines = ["Arrows / WASD - move the snake", "P or Esc - pause", "Red circle +10, gold diamond +50 (timed)",
                     "Grey blocks (walls) cost a life; so does biting yourself", "Every 5 food: next level, faster + more walls",
                     "Screen edges wrap around", "", "Press any key to go back"]
            for i, line in enumerate(lines):
                self.center_text(line, 180 + i * 38)
        else:
            self.draw_grid()
            self.walls.draw(self.screen)
            self.foods.draw(self.screen)
            self.bonuses.draw(self.screen)
            self.snake.draw(self.screen)
            self.draw_hud()
            if self.state == PAUSED:
                self.overlay()
                self.center_text("PAUSED", HEIGHT // 2 - 30, self.big, ACCENT)
                self.center_text("P - resume    M - menu", HEIGHT // 2 + 30)
            elif self.state == GAME_OVER:
                self.overlay()
                self.center_text("GAME OVER", HEIGHT // 2 - 70, self.big, (235, 90, 90))
                self.center_text(f"Score: {self.score}    Best: {self.highscore}", HEIGHT // 2)
                self.center_text("R - restart    M - menu", HEIGHT // 2 + 45)
        pygame.display.flip()

    # ---------- main loop ----------
    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
