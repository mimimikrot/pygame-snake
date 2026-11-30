"""Night Race - mini game on Pygame.

Goal: drive FINISH_DISTANCE metres without crashing 3 times.
Dodge the traffic, grab fuel cans (+ time / points) and reach the finish line to WIN.
Controls: LEFT/RIGHT or A/D - change lane (hold to steer smoothly), UP/W - boost, R - restart, Esc - quit.
"""
import random
import sys

import pygame

WIDTH, HEIGHT, FPS = 480, 720, 60
ROAD_X, ROAD_W, LANES = 80, 320, 4
LANE_W = ROAD_W // LANES
FINISH_DISTANCE = 3000      # metres to win
LIVES = 3
BASE_SPEED = 260            # px/s of the world
BOOST_SPEED = 180

BG = (24, 28, 36)
ROAD = (50, 54, 64)
GRASS = (30, 90, 55)
TEXT = (240, 245, 250)
RED, GREEN, YELLOW, BLUE = (220, 60, 60), (70, 200, 100), (250, 210, 70), (70, 140, 230)

MENU, PLAY, WIN, LOSE = "menu", "play", "win", "lose"


class Car(pygame.sprite.Sprite):
    def __init__(self, x, y, color, w=34, h=62):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(self.image, color, (0, 0, w, h), border_radius=8)
        pygame.draw.rect(self.image, (30, 30, 40), (5, 10, w - 10, 16), border_radius=4)   # windshield
        pygame.draw.rect(self.image, (30, 30, 40), (5, h - 22, w - 10, 12), border_radius=4)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos_y = float(self.rect.centery)


class Player(Car):
    def __init__(self):
        super().__init__(ROAD_X + LANE_W + LANE_W // 2, HEIGHT - 120, BLUE)
        self.vx = 0.0
        self.invulnerable = 0.0

    def update(self, dt, keys):
        direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.vx += (direction * 420 - self.vx) * min(1.0, dt * 10)
        self.rect.centerx += round(self.vx * dt)
        self.rect.clamp_ip(pygame.Rect(ROAD_X + 4, 0, ROAD_W - 8, HEIGHT))
        self.invulnerable = max(0.0, self.invulnerable - dt)


class Traffic(Car):
    def __init__(self, lane, speed_factor):
        color = random.choice([RED, (200, 120, 40), (150, 80, 200), (200, 200, 200)])
        super().__init__(ROAD_X + lane * LANE_W + LANE_W // 2, -60, color)
        self.speed_factor = speed_factor            # slower than the world = we catch up

    def update(self, dt, world_speed):
        self.pos_y += world_speed * self.speed_factor * dt
        self.rect.centery = round(self.pos_y)
        if self.rect.top > HEIGHT:
            self.kill()


class Fuel(pygame.sprite.Sprite):
    def __init__(self, lane):
        super().__init__()
        self.image = pygame.Surface((26, 30), pygame.SRCALPHA)
        pygame.draw.rect(self.image, GREEN, (0, 4, 26, 26), border_radius=5)
        pygame.draw.rect(self.image, YELLOW, (8, 0, 10, 8), border_radius=2)
        pygame.draw.rect(self.image, TEXT, (11, 12, 4, 12))
        self.rect = self.image.get_rect(center=(ROAD_X + lane * LANE_W + LANE_W // 2, -40))
        self.pos_y = float(self.rect.centery)

    def update(self, dt, world_speed):
        self.pos_y += world_speed * dt
        self.rect.centery = round(self.pos_y)
        if self.rect.top > HEIGHT:
            self.kill()


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Night Race")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.big = pygame.font.Font(None, 64)
        self.state = MENU
        self.best = 0
        self.reset()

    def reset(self):
        self.player = Player()
        self.traffic = pygame.sprite.Group()
        self.fuels = pygame.sprite.Group()
        self.distance = 0.0
        self.lives = LIVES
        self.fuel_collected = 0
        self.score = 0
        self.spawn_timer = 0.0
        self.fuel_timer = 3.0
        self.line_offset = 0.0

    # ----- logic -----
    def world_speed(self, keys):
        speed = BASE_SPEED + self.distance / FINISH_DISTANCE * 220     # gets faster with distance
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            speed += BOOST_SPEED
        return speed

    def update(self, dt):
        keys = pygame.key.get_pressed()
        speed = self.world_speed(keys)
        self.player.update(dt, keys)
        self.distance += speed * dt / 10                 # 10 px = 1 m
        self.score = int(self.distance) + self.fuel_collected * 50
        self.line_offset = (self.line_offset + speed * dt) % 60

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = max(0.45, 1.1 - self.distance / FINISH_DISTANCE * 0.6)
            for lane in random.sample(range(LANES), random.choice([1, 1, 2])):   # always leave a free lane
                self.traffic.add(Traffic(lane, random.uniform(0.25, 0.55)))
        self.fuel_timer -= dt
        if self.fuel_timer <= 0:
            self.fuel_timer = random.uniform(3, 6)
            self.fuels.add(Fuel(random.randrange(LANES)))

        self.traffic.update(dt, speed)
        self.fuels.update(dt, speed)

        for _ in pygame.sprite.spritecollide(self.player, self.fuels, True):
            self.fuel_collected += 1
            self.distance += 15                           # fuel gives a small boost forward
        if self.player.invulnerable <= 0 and pygame.sprite.spritecollide(
                self.player, self.traffic, True, pygame.sprite.collide_mask):
            self.lives -= 1
            self.player.invulnerable = 1.5
            if self.lives <= 0:
                self.best = max(self.best, self.score)
                self.state = LOSE
        if self.distance >= FINISH_DISTANCE and self.state == PLAY:
            self.score += self.lives * 200               # bonus for remaining lives
            self.best = max(self.best, self.score)
            self.state = WIN

    # ----- drawing -----
    def text(self, msg, y, font=None, color=TEXT):
        img = (font or self.font).render(msg, True, color)
        self.screen.blit(img, img.get_rect(center=(WIDTH // 2, y)))

    def draw_world(self):
        self.screen.fill(GRASS)
        pygame.draw.rect(self.screen, ROAD, (ROAD_X, 0, ROAD_W, HEIGHT))
        for i in range(1, LANES):
            x = ROAD_X + i * LANE_W
            for y in range(-60, HEIGHT, 60):
                pygame.draw.rect(self.screen, (200, 200, 210), (x - 2, y + self.line_offset, 4, 30))
        pygame.draw.rect(self.screen, TEXT, (ROAD_X - 4, 0, 4, HEIGHT))
        pygame.draw.rect(self.screen, TEXT, (ROAD_X + ROAD_W, 0, 4, HEIGHT))
        self.fuels.draw(self.screen)
        self.traffic.draw(self.screen)
        if self.player.invulnerable <= 0 or int(self.player.invulnerable * 10) % 2 == 0:
            self.screen.blit(self.player.image, self.player.rect)

    def draw_hud(self):
        pygame.draw.rect(self.screen, (15, 18, 26), (0, 0, WIDTH, 44))
        self.screen.blit(self.font.render(f"{int(self.distance)} / {FINISH_DISTANCE} m", True, TEXT), (12, 12))
        self.screen.blit(self.font.render(f"Fuel: {self.fuel_collected}", True, GREEN), (210, 12))
        self.screen.blit(self.font.render("Lives: " + "<3 " * self.lives, True, RED), (320, 12))
        progress = min(1.0, self.distance / FINISH_DISTANCE)
        pygame.draw.rect(self.screen, (60, 64, 78), (12, 46, WIDTH - 24, 6))
        pygame.draw.rect(self.screen, YELLOW, (12, 46, (WIDTH - 24) * progress, 6))

    def draw(self):
        self.draw_world()
        if self.state == MENU:
            self.shade()
            self.text("NIGHT RACE", 220, self.big, YELLOW)
            self.text(f"Drive {FINISH_DISTANCE} m and reach the finish", 290)
            self.text("Dodge the traffic - 3 lives", 325)
            self.text("Grab fuel cans: +distance, +50 points", 360)
            self.text("A/D or arrows - steer    W/Up - boost", 410)
            self.text("Press ENTER to start", 480, color=GREEN)
        else:
            self.draw_hud()
            if self.state == WIN:
                self.shade()
                self.text("YOU WIN!", 280, self.big, GREEN)
                self.text(f"Score: {self.score}    Best: {self.best}", 340)
                self.text("R - race again", 390)
            elif self.state == LOSE:
                self.shade()
                self.text("CRASHED", 280, self.big, RED)
                self.text(f"Distance: {int(self.distance)} m    Best: {self.best}", 340)
                self.text("R - try again", 390)
        pygame.display.flip()

    def shade(self):
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        self.screen.blit(s, (0, 0))

    # ----- loop -----
    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if self.state == MENU and e.key == pygame.K_RETURN:
                        self.reset()
                        self.state = PLAY
                    elif self.state in (WIN, LOSE) and e.key == pygame.K_r:
                        self.reset()
                        self.state = PLAY
            if self.state == PLAY:
                self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
