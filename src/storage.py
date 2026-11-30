"""High score persistence (JSON)."""
import json

from settings import HIGHSCORE_FILE


def load_highscore():
    try:
        return int(json.loads(HIGHSCORE_FILE.read_text(encoding="utf-8")).get("highscore", 0))
    except (OSError, ValueError, TypeError):
        return 0


def save_highscore(value):
    try:
        HIGHSCORE_FILE.write_text(json.dumps({"highscore": int(value)}), encoding="utf-8")
    except OSError:
        pass
