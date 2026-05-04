"""
news.py — Módulo de consumo da API NewsData.io.
Normaliza os dados para um formato interno independente do fornecedor.
Rotas:
    GET /api/news?category=<cat>&page=<token>&q=<keyword>  — lista de notícias
    GET /api/news/categories                                — categorias disponíveis
"""

import os
import requests
from flask import Blueprint, request, jsonify, session

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db

news_bp = Blueprint('news', __name__)

# Categorias disponíveis na NewsData.io (com emojis para o frontend)
CATEGORIES = {
    'business': '💼',
    'crime': '🔍',
    'domestic': '🏠',
    'education': '📚',
    'entertainment': '🎬',
    'environment': '🌍',
    'food': '🍔',
    'health': '🏥',
    'lifestyle': '✨',
    'other': '📋',
    'politics': '🏛️',
    'science': '🔬',
    'sports': '⚽',
    'technology': '💻',
    'top': '🔥',
    'tourism': '✈️',
    'world': '🌐'
}


def _get_api_config():
    """Carrega configuração da API a partir das variáveis de ambiente."""
    api_key = os.getenv('NEWS_API_KEY', '')
    api_url = os.getenv('NEWS_API_URL', 'https://newsdata.io/api/1/latest')
    return api_key, api_url


def _normalize_article(raw, default_category=None):
    """Normaliza um artigo da API para o formato interno."""
    category = None
    if raw.get('category') and isinstance(raw['category'], list) and len(raw['category']) > 0:
        category = raw['category'][0]
    elif default_category:
        category = default_category

    title = raw.get('title', '').strip()
    description = raw.get('description', '') or ''

    # Filtrar artigos de baixa qualidade
    if not title or len(title) < 15:
        return None
    if not description or len(description.strip()) < 20:
        return None

    return {
        'title': title,
        'description': description.strip(),
        'source': raw.get('source_id', raw.get('source_name', 'Desconhecida')),
        'source_name': raw.get('source_name', ''),
        'published_at': raw.get('pubDate', ''),
        'url': raw.get('link', '#'),
        'image_url': raw.get('image_url', None),
        'category': category
    }


def get_news(category=None, page=None, query=None):
    """
    Faz pedido à NewsData.io API e retorna artigos normalizados.
    Retorna: (articles_list, next_page_token, error_message)
    """
    api_key, api_url = _get_api_config()

    if not api_key or api_key == 'YOUR_NEWSDATA_IO_KEY_HERE':
        return [], None, 'Chave da API não configurada. Configure NEWS_API_KEY no ficheiro .env.'

    params = {
        'apikey': api_key,
        'language': 'en',
        'removeduplicate': 1,
        'prioritydomain': 'top'
    }

    if category and category in CATEGORIES:
        params['category'] = category
    if page:
        params['page'] = page
    if query and query.strip():
        params['q'] = query.strip()

    try:
        response = requests.get(api_url, params=params, timeout=15)

        if response.status_code == 401:
            return [], None, 'Chave de API inválida.'
        if response.status_code == 429:
            return [], None, 'Limite de pedidos excedido. Tente novamente mais tarde.'
        if response.status_code != 200:
            return [], None, f'Erro da API (código {response.status_code}).'

        data = response.json()

        if data.get('status') != 'success':
            error_msg = data.get('results', {}).get('message', 'Erro desconhecido da API.')
            return [], None, error_msg

        results = data.get('results', [])
        if not results:
            return [], None, None

        # Normalizar e filtrar artigos de baixa qualidade
        articles = []
        for a in results:
            normalized = _normalize_article(a, category)
            if normalized:
                articles.append(normalized)

        next_page = data.get('nextPage', None)

        return articles, next_page, None

    except requests.exceptions.Timeout:
        return [], None, 'A API demorou demasiado a responder. Tente novamente.'
    except requests.exceptions.ConnectionError:
        return [], None, 'Sem ligação à internet. Verifique a sua conexão.'
    except requests.exceptions.RequestException as e:
        return [], None, f'Erro de rede: {str(e)}'
    except Exception as e:
        return [], None, f'Erro inesperado: {str(e)}'


@news_bp.route('/api/news', methods=['GET'])
def api_news():
    """Rota para obter notícias, com personalização se autenticado."""
    category = request.args.get('category', None)
    page = request.args.get('page', None)
    query = request.args.get('q', None)

    # Se há pesquisa, ignorar personalização
    if query:
        articles, next_page, error = get_news(category=category, page=page, query=query)
        if error and not articles:
            return jsonify({'articles': [], 'nextPage': None, 'error': error}), 200
        return jsonify({
            'articles': articles,
            'nextPage': next_page,
            'personalized': False,
            'search': True,
            'error': error
        }), 200

    # Personalização: se autenticado e sem filtro de categoria, priorizar preferências
    if 'user_id' in session and not category:
        db = get_db()
        prefs = db.execute(
            'SELECT category FROM preferences WHERE user_id = ?',
            (session['user_id'],)
        ).fetchall()

        if prefs:
            # Buscar notícias das categorias preferidas
            preferred_articles = []
            for pref in prefs[:3]:  # Limitar a 3 categorias para não exceder limite da API
                arts, _, _ = get_news(category=pref['category'], page=None)
                preferred_articles.extend(arts)

            # Complementar com notícias gerais
            general_articles, next_pg, error = get_news(category=None, page=page)

            # Remover duplicados (por URL)
            seen_urls = {a['url'] for a in preferred_articles}
            for a in general_articles:
                if a['url'] not in seen_urls:
                    preferred_articles.append(a)
                    seen_urls.add(a['url'])

            return jsonify({
                'articles': preferred_articles,
                'nextPage': next_pg,
                'personalized': True,
                'error': error
            }), 200

    # Sem personalização: buscar normalmente
    articles, next_page, error = get_news(category=category, page=page)

    if error and not articles:
        return jsonify({'articles': [], 'nextPage': None, 'error': error}), 200

    return jsonify({
        'articles': articles,
        'nextPage': next_page,
        'personalized': False,
        'error': error
    }), 200


@news_bp.route('/api/news/categories', methods=['GET'])
def api_categories():
    """Retorna lista de categorias disponíveis com emojis."""
    categories_list = [{'name': k, 'emoji': v} for k, v in CATEGORIES.items()]
    return jsonify({'categories': categories_list}), 200
