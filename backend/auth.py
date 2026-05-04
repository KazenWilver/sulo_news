"""
auth.py — Sistema de autenticação com bcrypt e sessões Flask.
Rotas:
    POST /api/auth/register  — registo de novo utilizador
    POST /api/auth/login     — login com email e password
    POST /api/auth/logout    — termina sessão
    GET  /api/auth/me        — dados do utilizador autenticado
"""

import re
import bcrypt
from functools import wraps
from flask import Blueprint, request, jsonify, session

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db

auth_bp = Blueprint('auth', __name__)


def login_required(f):
    """Decorador que protege rotas — exige sessão activa."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Autenticação necessária. Faça login.'}), 403
        return f(*args, **kwargs)
    return decorated


def _validate_email(email):
    """Validação simples de formato de email."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    """Regista um novo utilizador com hash bcrypt na password."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados em falta.'}), 400

    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    # Validações
    if not full_name or not email or not password:
        return jsonify({'error': 'Todos os campos são obrigatórios.'}), 400
    if not _validate_email(email):
        return jsonify({'error': 'Formato de email inválido.'}), 400
    if len(password) < 6:
        return jsonify({'error': 'A password deve ter no mínimo 6 caracteres.'}), 400

    db = get_db()

    # Verificar se email já existe
    existing = db.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
    if existing:
        return jsonify({'error': 'Este email já está registado.'}), 409

    # Hash da password com bcrypt
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    db.execute(
        'INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)',
        (full_name, email, password_hash.decode('utf-8'))
    )
    db.commit()

    return jsonify({'message': 'Utilizador registado com sucesso!'}), 201


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """Login com verificação de credenciais e criação de sessão."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados em falta.'}), 400

    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email e password são obrigatórios.'}), 400

    db = get_db()
    user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()

    if not user:
        return jsonify({'error': 'Credenciais inválidas.'}), 401

    # Verificar password com bcrypt
    if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return jsonify({'error': 'Credenciais inválidas.'}), 401

    # Criar sessão
    session['user_id'] = user['id']
    session['user_name'] = user['full_name']
    session['user_email'] = user['email']

    return jsonify({
        'message': 'Login efectuado com sucesso!',
        'user': {
            'id': user['id'],
            'full_name': user['full_name'],
            'email': user['email']
        }
    }), 200


@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    """Termina a sessão activa."""
    session.clear()
    return jsonify({'message': 'Sessão terminada com sucesso.'}), 200


@auth_bp.route('/api/auth/me', methods=['GET'])
def me():
    """Retorna dados do utilizador autenticado."""
    if 'user_id' not in session:
        return jsonify({'authenticated': False}), 200

    return jsonify({
        'authenticated': True,
        'user': {
            'id': session['user_id'],
            'full_name': session['user_name'],
            'email': session['user_email']
        }
    }), 200
