import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="ops_agent",
    user="postgres",
    password=os.getenv("DB_PASSWORD"),
) as connection:
    print("Connected to the database!")