"""
ai_feature.py — Funcionalidade inteligente: Análise de Sentimento (VADER).
100% local, sem API externa, sem custos.

Rotas:
    POST /api/ai/sentiment       — recebe {title, description} → {label, score, emoji}
    POST /api/ai/sentiment/batch — recebe {articles: [...]} → [{label, score, emoji}, ...]
"""

from flask import Blueprint, request, jsonify

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    analyzer = SentimentIntensityAnalyzer()
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False
    analyzer = None

ai_bp = Blueprint('ai', __name__)


def analyze_sentiment(title, description=''):
    """
    Analisa o sentimento de um texto usando VADER.
    Retorna: {label: str, score: float, emoji: str}
    """
    if not VADER_AVAILABLE:
        return {'label': 'Indisponível', 'score': 0.0, 'emoji': '⚪'}

    # Concatenar título e descrição para análise mais precisa
    text = f"{title}. {description}".strip()

    if not text or text == '.':
        return {'label': 'Neutra', 'score': 0.0, 'emoji': '🟡'}

    scores = analyzer.polarity_scores(text)
    compound = scores['compound']

    if compound >= 0.05:
        return {'label': 'Positiva', 'score': round(compound, 3), 'emoji': '🟢'}
    elif compound <= -0.05:
        return {'label': 'Negativa', 'score': round(compound, 3), 'emoji': '🔴'}
    else:
        return {'label': 'Neutra', 'score': round(compound, 3), 'emoji': '🟡'}


def analyze_batch(articles):
    """Analisa sentimento de uma lista de artigos. Retorna lista com sentimento."""
    results = []
    for article in articles:
        sentiment = analyze_sentiment(
            article.get('title', ''),
            article.get('description', '')
        )
        article_with_sentiment = {**article, 'sentiment': sentiment}
        results.append(article_with_sentiment)
    return results


@ai_bp.route('/api/ai/sentiment', methods=['POST'])
def api_sentiment():
    """Rota para analisar sentimento de um artigo."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados em falta.'}), 400

    title = data.get('title', '')
    description = data.get('description', '')

    if not title:
        return jsonify({'error': 'Título é obrigatório.'}), 400

    result = analyze_sentiment(title, description)
    return jsonify(result), 200


@ai_bp.route('/api/ai/sentiment/batch', methods=['POST'])
def api_sentiment_batch():
    """Rota para analisar sentimento de múltiplos artigos de uma vez."""
    data = request.get_json()
    if not data or 'articles' not in data:
        return jsonify({'error': 'Lista de artigos em falta.'}), 400

    articles = data['articles']
    if not isinstance(articles, list):
        return jsonify({'error': 'Formato inválido.'}), 400

    results = []
    for article in articles:
        title = article.get('title', '')
        description = article.get('description', '')
        sentiment = analyze_sentiment(title, description)
        results.append(sentiment)

    return jsonify({'sentiments': results}), 200
