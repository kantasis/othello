# Othello

OpenSpec test project. The first milestone covers account registration, sign-in,
a private home page and sign-out. Gameplay is still planned.

## Run locally

# Notes:

## Installation
```bash
# Update cache
sudo apt update

# Install node
sudo apt install -y nodejs npm

# Install NVM
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
nvm install --lts

# Install OpenSpec
npm install -g @fission-ai/openspec@latest

openspec init

```


With Docker Compose v2 and OpenSSL installed, run from the project directory.
Generate the secret once and keep it private.

```sh
test -f .env || (umask 077 && echo "SECRET_KEY=$(openssl rand -hex 32)" > .env)
docker compose up --build -d
```

Open http://127.0.0.1:8000 and choose **Create account**.
Use 3–32 ASCII letters, digits or underscores and a 12–128 character password.
Usernames are case insensitive.

Gunicorn runs Flask as a non-root user. Flask-Login manages sessions,
Flask-WTF checks CSRF tokens, and Werkzeug hashes passwords with scrypt.
SQLite stores accounts in the Compose volume named `accounts`.
Use `docker compose down` to stop. Adding `-v` deletes the account data.

The port is bound to loopback for local use. Before public deployment,
configure HTTPS, set HTTPS_ONLY=1, and add login and registration rate limits.

## Test with Python 3.12

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
```
