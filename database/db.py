"""
db.py — Inicialização e conexão à base de dados SQLite.
Funções:
    get_db()  — retorna uma conexão à BD (reutiliza por request Flask)
    init_db() — cria as tabelas se não existirem (lê schema.sql)
    close_db() — fecha a conexão no fim do request
"""

import sqlite3
import os

# Caminho base do projecto (pasta raiz)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'database', 'aggregator.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')

# Variável global para guardar a conexão fora do contexto Flask
_connection = None


def get_db():
    """Retorna uma conexão SQLite. Dentro do Flask, reutiliza por request."""
    try:
        from flask import g
        if 'db' not in g:
            g.db = sqlite3.connect(DB_PATH)
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db
    except RuntimeError:
        # Fora do contexto Flask (ex: scripts de teste)
        global _connection
        if _connection is None:
            _connection = sqlite3.connect(DB_PATH)
            _connection.row_factory = sqlite3.Row
            _connection.execute("PRAGMA foreign_keys = ON")
        return _connection


def init_db():
    """Cria as tabelas da base de dados a partir do schema.sql."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"[DB] Base de dados inicializada em: {DB_PATH}")


def close_db(e=None):
    """Fecha a conexão à BD no fim do request Flask."""
    try:
        from flask import g
        db = g.pop('db', None)
        if db is not None:
            db.close()
    except RuntimeError:
        global _connection
        if _connection is not None:
            _connection.close()
            _connection = None


if __name__ == '__main__':
    init_db()
    print("[DB] Schema criado com sucesso!")
