# Playroom : Modular Gaming Platform

**Authors:** Diwan Ghimire and Bibhushan Karki

Playroom is a small, expandable web gaming platform built with Django. The main `game` app provides shared platform pages and game records. Individual games live in `game/games/`; Tic-Tac-Toe is the first implemented game.

## Features

- Player vs Player on one device and Player vs AI Tic-Tac-Toe.
- Easy, medium, and hard AI difficulty. The hard AI uses minimax; it is not machine-trained.
- Account registration, login/logout, profile settings, and password changes using Django authentication.
- A personal dashboard and game history for signed-in users.
- Responsive home and games-library pages, with persistent light/dark theme selection.
- SQLite persistence with Django migrations.

Online multiplayer, matchmaking, leaderboards, WebSockets, and machine-learning models are intentionally out of scope.

## Requirements

- Python 3.10 or newer
- Django 5.2 (`requirements.txt` pins the supported range)

No separate database server or frontend build system is required. SQLite is included with Python.

## Quick start (Windows PowerShell)

From the project directory:

```powershell
# Only create the environment if .venv does not already exist.
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/> and register or log in before starting a game. Each game is attached to your account, and only you can access it from your dashboard and history.

The database file is `db.sqlite3` in the project root. Django creates it when `migrate` is run. Keep a backup of this file if you need to preserve local accounts and game history.

## Project structure

```text
accounts/                       Built-in Django authentication flows and account pages
game/                           Shared platform views, URLs, and game data
game/games/tictactoe/           Standalone Tic-Tac-Toe rules and AI
templates/accounts/             Login, registration, dashboard, and settings
templates/game/                 Home, games library, setup, play, and history
static/css/style.css            Responsive light/dark interface styles
static/js/game.js               Board interaction and AI requests
static/js/password-toggle.js    Accessible show/hide password controls
tictactoe_project/              Django settings, root URLs, and WSGI entry point
presentation/                   Defense prompt and presentation screenshots
```

The Tic-Tac-Toe rules engine has no Django dependency and can be imported from `game.games.tictactoe.logic`. Add a future game as a package under `game/games/`, then add its finished page to the shared library.

## Data and request flow

1. A signed-in player submits a game mode, player names, and symbols to the shared `game` app.
2. The app creates a `Game` record owned by that player; setup, play, and game API endpoints require authentication.
3. Browser moves are sent as CSRF-protected POST requests. The server validates the session, turns, and empty cells, updates the board, and returns the game state.
4. For AI turns, the game view calls the separate Tic-Tac-Toe engine. The engine selects a legal move and the server saves the resulting state.
5. Account history is filtered to the signed-in user's games.

The board is stored as nine cells (`0` empty, `1` player one, `2` player two). Django migrations define and evolve the database schema.

## Development and verification

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

Create an admin account with `python manage.py createsuperuser`, then visit `/admin/`.

## Deployment notes

For a public deployment, configure `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=0`, and set `DJANGO_ALLOWED_HOSTS` to the actual host names. Production mode refuses to start without a secret key and enables secure session and CSRF cookies. Serve the site over HTTPS; set `DJANGO_SECURE_SSL_REDIRECT=1` only when HTTPS is correctly configured at the app or trusted reverse proxy. Run `python manage.py collectstatic` and back up the SQLite database regularly.

SQLite is appropriate for this small, single-instance project. A larger multi-instance deployment would need a planned database migration and operational backup strategy.

## Presentation material

See `presentation/defense_prompt.txt` for a ready-to-use project-defense prompt and `presentation/screenshots/` for screenshots of the main user flows.
