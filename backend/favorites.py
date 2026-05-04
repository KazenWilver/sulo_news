"""
favorites.py — Gestão de artigos favoritos do utilizador.
Rotas:
    GET    /api/favorites              — lista artigos favoritos
    POST   /api/favorites              — adiciona artigo aos favoritos
    DELETE /api/favorites/<article_id> — remove artigo dos favoritos
"""

from flask import Blueprint, request, jsonify, session

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from backend.auth import login_required

favorites_bp = Blueprint('favorites', __name__)


@favorites_bp.route('/api/favorites', methods=['GET'])
@login_required
def get_favorites():
    """Lista todos os artigos favoritos do utilizador autenticado."""
    db = get_db()
    favs = db.execute(
        '''SELECT id, article_url, title, description, source,
                  published_at, image_url, saved_at
           FROM favorites WHERE user_id = ?
           ORDER BY saved_at DESC''',
        (session['user_id'],)
    ).fetchall()

    articles = []
    for f in favs:
        articles.append({
            'id': f['id'],
            'url': f['article_url'],
            'title': f['title'],
            'description': f['description'],
            'source': f['source'],
            'published_at': f['published_at'],
            'image_url': f['image_url'],
            'saved_at': f['saved_at']
        })

    return jsonify({'favorites': articles}), 200


@favorites_bp.route('/api/favorites', methods=['POST'])
@login_required
def add_favorite():
    """Adiciona um artigo aos favoritos. Guarda todos os campos."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados em falta.'}), 400

    url = data.get('url', '').strip()
    title = data.get('title', '').strip()

    if not url or not title:
        return jsonify({'error': 'URL e título são obrigatórios.'}), 400

    db = get_db()

    # Verificar se já está nos favoritos
    existing = db.execute(
        'SELECT id FROM favorites WHERE user_id = ? AND article_url = ?',
        (session['user_id'], url)
    ).fetchone()

    if existing:
        return jsonify({'error': 'Este artigo já está nos seus favoritos.'}), 409

    db.execute(
        '''INSERT INTO favorites (user_id, article_url, title, description,
                                   source, published_at, image_url)
           VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (
            session['user_id'],
            url,
            title,
            data.get('description', ''),
            data.get('source', ''),
            data.get('published_at', ''),
            data.get('image_url', None)
        )
    )
    db.commit()

    return jsonify({'message': 'Artigo adicionado aos favoritos!'}), 201


@favorites_bp.route('/api/favorites/<int:article_id>', methods=['DELETE'])
@login_required
def remove_favorite(article_id):
    """Remove um artigo dos favoritos pelo ID."""
    db = get_db()

    # Verificar que pertence ao utilizador
    fav = db.execute(
        'SELECT id FROM favorites WHERE id = ? AND user_id = ?',
        (article_id, session['user_id'])
    ).fetchone()

    if not fav:
        return jsonify({'error': 'Favorito não encontrado.'}), 404

    db.execute('DELETE FROM favorites WHERE id = ?', (article_id,))
    db.commit()

    return jsonify({'message': 'Artigo removido dos favoritos.'}), 200
