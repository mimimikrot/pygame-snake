"""Generates the .wav sound effects and background music into assets/sounds (stdlib only)."""
import math
import struct
import wave
from pathlib import Path

OUT = Path(__file__).parent / "assets" / "sounds"
RATE = 22050


def tone(freqs, ms, vol=0.4, wave_type="sine"):
    n = int(RATE * ms / 1000)
    frames = []
    per = n // len(freqs)
    for i in range(n):
        f = freqs[min(i // per, len(freqs) - 1)]
        t = i / RATE
        s = math.sin(2 * math.pi * f * t)
        if wave_type == "square":
            s = 1.0 if s >= 0 else -1.0
        env = min(1.0, (n - i) / (RATE * 0.05))
        frames.append(int(32767 * vol * s * env))
    return frames


def save(name, frames):
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", x) for x in frames))


def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    save("eat", tone([660, 880], 110))
    save("bonus", tone([880, 1100, 1320], 240))
    save("hit", tone([220, 160], 260, 0.5, "square"))
    save("gameover", tone([330, 247, 196, 147], 700, 0.45, "square"))
    notes = [262, 330, 392, 330, 294, 349, 440, 349]
    music = []
    for _ in range(2):
        for n in notes:
            music += tone([n], 300, 0.12)
    save("music", music)


if __name__ == "__main__":
    generate()
