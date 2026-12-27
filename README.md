# Ops Agent (in progress)

An approval-gated AI assistant for infrastructure tasks on a simulated server inventory.

## How it works
1. You describe a problem.
2. The AI proposes an action (restart or scale up) using tool calling.
3. The action waits as `pending`.
4. A person approves or rejects it.
5. The decision is saved in an audit log.

## Tech
Python, FastAPI, PostgreSQL, Gemini API, pytest

## Run it (Windows)
1. Create a PostgreSQL database named `ops_agent`.
2. Create a `.env` file:
   ```
   DB_PASSWORD=your_password
   GEMINI_API_KEY=your_key
   ```
3. Run:
   ```
   py -m venv venv
   venv\Scripts\python -m pip install -r requirements.txt
   venv\Scripts\python setup_db.py
   venv\Scripts\python -m fastapi dev main.py
   ```
4. Open http://127.0.0.1:8000/docs

## Tests
`venv\Scripts\python -m pytest` (needs the database set up)

## Limitations and next steps
- No login yet, so anyone with access can approve actions.
- Servers are simulated.
- Next: an Angular screen and better error handling for AI failures.