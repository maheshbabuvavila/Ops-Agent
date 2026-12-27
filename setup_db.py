import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

sql = """
CREATE TABLE IF NOT EXISTS servers (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    cpu_cores INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS actions (
    id SERIAL PRIMARY KEY,
    server_id INTEGER NOT NULL REFERENCES servers(id),
    action TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    action_id INTEGER NOT NULL REFERENCES actions(id),
    decision TEXT NOT NULL,
    decided_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO servers (name, status, cpu_cores) VALUES
    ('web-01', 'running', 2),
    ('db-01', 'stopped', 4),
    ('cache-01', 'running', 8)
ON CONFLICT (name) DO NOTHING;
"""

with psycopg.connect(
    host="localhost",
    dbname="ops_agent",
    user="postgres",
    password=os.getenv("DB_PASSWORD"),
) as connection:
    connection.execute(sql)
    print("Tables are ready!")