# Working on Othello

These instructions apply throughout this repository. Read `README.md` for
local setup and check `git status --short --branch` before editing. Preserve
unrelated changes.
## Agent workflow

1. **Never push to `master`.** Before editing, run `git fetch origin master`
   and create a fresh branch for each task with
   `git switch --no-track -c <branch> origin/master`.
2. Use your agent name and a short lowercase title with hyphens between
   words. Include the issue number only when working on a specific issue.
   Git forbids spaces and colons in branch names, so keep that punctuation
   in the pull request title.

   | Task | Branch | Pull request title |
   | --- | --- | --- |
   | Issue #42 | `codex/42-validate-moves` | `42: Validate moves` |
   | No issue | `codex/validate-moves` | `Validate moves` |

3. After implementation and verification, commit the task changes, push
   only the task branch and open a pull request targeting `master`.
   Summarize the changes and checks, and link the issue when applicable.

## Coding guidelines

- Write clear, readable code. Use descriptive names and straightforward logic.
- Do one thing per line. Separate assignments, function calls with side
  effects and control flow when they perform distinct actions.
- Do not use Python comprehensions. Use explicit loops for lists, sets
  and dictionaries.
- Never supply default values for environment variables in code or
  configuration. Validate required settings at startup and identify any
  missing variable by name without exposing its value.
- Keep functions short and focused on a single responsibility.
- Fail early and gracefully. Validate inputs before changing state and
  return useful errors without leaking sensitive details.
- Use guard clauses to exit early on invalid inputs or exceptional cases.
  Keep the main path shallow and easy to follow.


## Plan the change

The current app handles registration, sign-in, a private home page and
sign-out. Gameplay is planned. Keep changes focused on the requested behavior.

This project explores OpenSpec. If `openspec/` exists, read the relevant
specs and active change before editing. Until then, describe new behavior
with a short acceptance scenario and capture it in a test. For example,
after Alice signs out, visiting `/` redirects her to sign-in.

## Where changes belong

- Keep `create_app(config=None)` in `app.py` usable by Gunicorn and pytest.
  Apply configuration overrides before initializing extensions or SQLite.
- Keep presentation in `templates/page.html`. Use Jinja escaping and validate
  input on the server. Keep forms usable with a keyboard and visible labels.
- When adding game rules, use pure Python functions independent of Flask
  and SQLite. Test legal moves, flips in multiple directions, forced passes
  and game completion. Derive the player from the session and validate
  moves on the server.
- Pin runtime dependencies in `requirements.txt`. The Dockerfile copies
  specific paths. Include new modules, templates and assets in the image
  and verify that the non-root runtime user can read them.

## Protect accounts and data

- Use Flask-Login for session handling and protect private routes.
  Keep logout and other state changes on POST with Flask-WTF CSRF checks.
- Use Werkzeug password hashing and parameterized SQL. Preserve
  case-insensitive username uniqueness in SQLite.
- Keep secrets, credentials, cookies and database files out of commits,
  logs and review examples. Reuse an existing local `.env`.
- Plan schema changes for existing accounts. `CREATE TABLE IF NOT EXISTS`
  does not update an existing table. Test upgrades on a disposable database.
  Use `docker compose down` to stop the app. Adding `-v` deletes accounts.

## Verify the work

Run commands from the repository root. For Python changes, use Python 3.12
and install dependencies once per virtual environment.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
```

Follow the fixture in `test_app.py`. Use a temporary database and a test-only
secret. Keep CSRF enabled and exercise both success and rejection paths.

For packaging or runtime changes, follow the README to initialize `.env`,
then run the following checks.

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps
curl -fsSL -o /dev/null -w '%{url_effective} %{http_code}\n' http://127.0.0.1:8000/
```

Expect the anonymous request to end at sign-in with HTTP 200. For auth or
UI changes, also register a disposable account, sign in, sign out and
confirm that the private page requires sign-in again.

For documentation-only edits, check referenced paths and command syntax.
Before handoff, review the diff including new files, run `git diff --check`
and report what passed, what was skipped and why. Update the README when
setup, configuration or user-facing behavior changes.
