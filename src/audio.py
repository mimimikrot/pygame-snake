"""Sound loading. Missing files are tolerated so the game still runs."""
import pygame

from settings import SOUNDS_DIR


class Audio:
    NAMES = ("eat", "bonus", "hit", "gameover")

    def __init__(self):
        self.enabled = True
        self.sounds = {}
        try:
            pygame.mixer.init()
            for name in self.NAMES:
                self.sounds[name] = pygame.mixer.Sound(str(SOUNDS_DIR / f"{name}.wav"))
        except (pygame.error, FileNotFoundError):
            self.enabled = False

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def start_music(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.load(str(SOUNDS_DIR / "music.wav"))
            pygame.mixer.music.set_volume(0.25)
            pygame.mixer.music.play(-1)
        except (pygame.error, FileNotFoundError):
            pass

    def pause_music(self, paused):
        if self.enabled:
            (pygame.mixer.music.pause if paused else pygame.mixer.music.unpause)()
