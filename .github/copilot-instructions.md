# Project Guidelines

## Code Style
- Use `snake_case` for functions and variables, `CamelCase` for classes, `ALL_CAPS` for constants
- Minimal docstrings; prefer inline comments for explanations
- No type hints (Python 3.8 era code)
- Reference [settings.py](settings.py) for constant definitions and [entities/player.py](entities/player.py) for class structure examples

## Architecture
- Layered design: `engine/` orchestrates gameplay, `entities/` contains game objects, `ai_ml/` handles intelligence and telemetry
- 3-state game machine: MENU → PLAYING → GAME_OVER (60-second sessions)
- Core classes: Player (WASD movement, arrow aiming), Enemy (adaptive AI), Projectile (collision detection), Particle (effects), Wall (obstacles)
- Rule-based AI for skill classification (heuristic, not ML) with coach feedback
- See [Project_Report.md](Project_Report.md) for architecture diagram and component boundaries

## Build and Test
- Install dependencies: `pip install -r requirements.txt`
- Run game: `python main.py`
- No automated tests; manual testing by running the game and checking `player_telemetry.csv` output
- Virtual environment recommended: `venv/` already configured

## Conventions
- Physics: Circular collision detection (radius-based), wall AABB collision
- Rendering: Glassmorphic UI with RGBA surfaces, 40px grid background
- Math: Normalize diagonal movement by 0.7071, direction vectors via `hypot()`, reaction time calculations
- Data export: pandas DataFrame appends to CSV; check `os.path.exists()` for header handling
- AI adaptation: Score-based classification (accuracy, reaction, aggression) determines enemy difficulty
- Reference [ai_ml/model.py](ai_ml/model.py) for skill classification logic and [engine/game.py](engine/game.py) for main game loop patterns</content>
<parameter name="filePath">c:\Users\Deekshitha\OneDrive\Desktop\Battle Arena\.github\copilot-instructions.md