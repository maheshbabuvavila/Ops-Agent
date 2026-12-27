# Ops Agent

An approval-gated AI assistant for infrastructure tasks on a simulated server inventory.

## How it works
1. You describe a problem.
2. The AI proposes an action (restart or scale up) using tool calling.
3. The action waits as `pending`.
4. A person approves or rejects it.
5. The decision is saved in an audit log.

## Tech
Python, FastAPI, PostgreSQL, Angular, Gemini API, pytest

## Run the API (Windows)
1. Create a PostgreSQL database named `ops_agent`.
2. Create a `.env` file with `DB_PASSWORD` and `GEMINI_API_KEY`.
3. Run:

       py -m venv venv
       venv\Scripts\python -m pip install -r requirements.txt
       venv\Scripts\python setup_db.py
       venv\Scripts\python -m fastapi dev main.py

## Run the screen
In a second terminal:

    cd frontend
    npm.cmd install
    npm.cmd start

Then open http://localhost:4200

## Tests
`venv\Scripts\python -m pytest` (needs the database set up)

## Limitations and next steps
- No login yet, so anyone with access can approve actions.
- Servers are simulated.
- Next: better error handling for AI failures.