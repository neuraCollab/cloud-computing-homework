"""Entry point: small REST API that stores notes in PostgreSQL."""
import os
import time

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "notes"),
    "user": os.environ.get("DB_USER", "notes"),
    "password": os.environ.get("DB_PASSWORD", "notes"),
}


def get_conn(retries: int = 30, delay: float = 1.0):
    """Connect to the DB, retrying while the database container starts."""
    last_err = None
    for _ in range(retries):
        try:
            return psycopg2.connect(**DB_CONFIG)
        except psycopg2.OperationalError as err:
            last_err = err
            time.sleep(delay)
    raise last_err


def init_db():
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                )
                """
            )
    finally:
        conn.close()



@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/notes")
def list_notes():
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, text, created_at FROM notes ORDER BY id")
            rows = cur.fetchall()
    finally:
        conn.close()
    return jsonify(
        [{"id": r[0], "text": r[1], "created_at": r[2].isoformat()} for r in rows]
    )


@app.post("/notes")
def add_note():
    payload = request.get_json(silent=True) or {}
    text = (payload.get("text") or "").strip()
    if not text:
        return jsonify(error="field 'text' is required"), 400
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO notes (text) VALUES (%s) RETURNING id", (text,))
            note_id = cur.fetchone()[0]
    finally:
        conn.close()
    return jsonify(id=note_id, text=text), 201


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)
