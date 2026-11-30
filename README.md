# Snake (Pygame project)

2D game on Python + Pygame: a classic snake with levels, lives, bonuses and obstacles.

## Features
- State machine: start menu (buttons + hotkeys), gameplay, pause, game over (restart without restarting the script)
- Controls: arrows / WASD, mouse for the menu
- Entities are `pygame.sprite.Sprite` classes in sprite groups, collisions via `spritecollide`
- Score, lives, levels; speed and number of walls grow every level
- Timed gold bonus (+50), walls as obstacles ("enemies") that cost a life
- HUD with score / best / level / lives
- Sound: background music and 4 effects (eat, bonus, hit, game over); the .wav files are generated automatically on first run by `make_sounds.py`
- High score is saved to `highscore.json`

## Run
```
pip install -r requirements.txt
python src/main.py
```
The sounds are generated automatically on first launch.

## Structure
```
snake_game/
├── assets/ images/ sounds/ fonts/
├── src/ main.py settings.py game.py player.py enemy.py audio.py storage.py
├── make_sounds.py
├── requirements.txt
└── README.md
```

## Controls
| Key | Action |
|---|---|
| Arrows / WASD | move |
| P / Esc | pause |
| Enter | start (menu) |
| R | restart (game over) |
| M | menu |

## Authors
Imagulov Ignat - the whole project (game logic, structure, sounds, README).
