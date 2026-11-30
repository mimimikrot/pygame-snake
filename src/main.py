"""Entry point: python src/main.py"""
import sys
from pathlib import Path

from game import Game

ROOT = Path(__file__).resolve().parent.parent


def ensure_sounds():
    """Generate the .wav files on first run if they are missing."""
    if not (ROOT / "assets" / "sounds" / "music.wav").exists():
        sys.path.insert(0, str(ROOT))
        import make_sounds
        make_sounds.generate()


def main():
    ensure_sounds()
    Game().run()


if __name__ == "__main__":
    main()
