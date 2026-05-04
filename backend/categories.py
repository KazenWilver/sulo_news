"""
categories.py — Gestão de preferências de categorias do utilizador.
Rotas:
    GET    /api/preferences          — lista categorias preferidas
    POST   /api/preferences          — guarda/actualiza preferências
    DELETE /api/preferences/<cat>    — remove uma categoria
"""

from flask import Blueprint, request, jsonify, session

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from backend.auth import login_required

categories_bp = Blueprint('categories', __name__)


@categories_bp.route('/api/preferences', methods=['GET'])
@login_required
def get_preferences():
    """Lista as categorias preferidas do utilizador autenticado."""
    db = get_db()
    prefs = db.execute(
        'SELECT category, created_at FROM preferences WHERE user_id = ? ORDER BY created_at',
        (session['user_id'],)
    ).fetchall()

    categories = [{'category': p['category'], 'created_at': p['created_at']} for p in prefs]
    return jsonify({'preferences': categories}), 200


@categories_bp.route('/api/preferences', methods=['POST'])
@login_required
def save_preferences():
    """Guarda/actualiza a lista de categorias preferidas (substitui todas)."""
    data = request.get_json()
    if not data or 'categories' not in data:
        return jsonify({'error': 'Lista de categorias em falta.'}), 400

    categories = data['categories']
    if not isinstance(categories, list):
        return jsonify({'error': 'Formato inválido. Envie uma lista de categorias.'}), 400

    db = get_db()
    user_id = session['user_id']

    # Remover preferências anteriores
    db.execute('DELETE FROM preferences WHERE user_id = ?', (user_id,))

    # Inserir novas preferências
    for cat in categories:
        cat = cat.strip().lower()
        if cat:
            try:
                db.execute(
                    'INSERT INTO preferences (user_id, category) VALUES (?, ?)',
                    (user_id, cat)
                )
            except Exception:
                pass  # Ignorar duplicados silenciosamente

    db.commit()
    return jsonify({'message': 'Preferências guardadas com sucesso!'}), 200


@categories_bp.route('/api/preferences/<category>', methods=['DELETE'])
@login_required
def delete_preference(category):
    """Remove uma categoria específica das preferências."""
    db = get_db()
    db.execute(
        'DELETE FROM preferences WHERE user_id = ? AND category = ?',
        (session['user_id'], category.lower())
    )
    db.commit()
    return jsonify({'message': f'Categoria "{category}" removida.'}), 200
