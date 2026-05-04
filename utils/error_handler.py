"""
error_handler.py — Tratamento global de erros no Flask.
Garante que nenhum erro mostra stack trace ao utilizador.
"""

from flask import jsonify


def register_error_handlers(app):
    """Regista handlers globais de erro na aplicação Flask."""

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({
            'error': 'Pedido inválido.',
            'code': 400
        }), 400

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({
            'error': 'Acesso negado. Autenticação necessária.',
            'code': 403
        }), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({
            'error': 'Recurso não encontrado.',
            'code': 404
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({
            'error': 'Método HTTP não permitido.',
            'code': 405
        }), 405

    @app.errorhandler(409)
    def conflict(e):
        return jsonify({
            'error': 'Conflito — recurso já existe.',
            'code': 409
        }), 409

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({
            'error': 'Erro interno do servidor. Tente novamente mais tarde.',
            'code': 500
        }), 500
