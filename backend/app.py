"""
app.py — Ficheiro principal Flask.
Ponto de entrada da aplicação. Regista blueprints, inicia BD,
serve o frontend e configura error handlers.

Executar: python backend/app.py
"""

import sys
import os

# Adicionar a raiz do projecto ao path para permitir imports absolutos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from flask import Flask, send_from_directory
from dotenv import load_dotenv

# Carregar variáveis de ambiente do .env
env_path = os.path.join(BASE_DIR, '.env')
load_dotenv(env_path, override=True)

# Debug: confirmar carregamento
print(f"[ENV] Ficheiro .env: {env_path} (existe: {os.path.exists(env_path)})")
print(f"[ENV] NEWS_API_KEY: {'***' + os.getenv('NEWS_API_KEY', '')[-6:] if os.getenv('NEWS_API_KEY') else 'NÃO DEFINIDA'}")
print(f"[ENV] NEWS_API_URL: {os.getenv('NEWS_API_URL', 'NÃO DEFINIDA')}")

from database.db import init_db, close_db
from backend.auth import auth_bp
from backend.news import news_bp
from backend.categories import categories_bp
from backend.favorites import favorites_bp
from utils.ai_feature import ai_bp
from utils.error_handler import register_error_handlers

# ── Criar aplicação Flask ──────────────────────────────────────────
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# ── Registar Blueprints ───────────────────────────────────────────
app.register_blueprint(auth_bp)
app.register_blueprint(news_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(favorites_bp)
app.register_blueprint(ai_bp)

# ── Error Handlers ────────────────────────────────────────────────
register_error_handlers(app)

# ── Fechar BD no fim de cada request ──────────────────────────────
app.teardown_appcontext(close_db)

# ── Rotas para servir o Frontend ──────────────────────────────────

@app.route('/')
def index():
    """Página principal — redirige para index.html."""
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:filename>')
def serve_frontend(filename):
    """Serve ficheiros estáticos do frontend (HTML, CSS, JS)."""
    return send_from_directory(FRONTEND_DIR, filename)


# ── Iniciar aplicação ─────────────────────────────────────────────

if __name__ == '__main__':
    # Inicializar base de dados ao arrancar
    init_db()
    print("=" * 50)
    print("  AGREGADOR DE NOTÍCIAS — ISPTEC 2025/2026")
    print("  Servidor: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
