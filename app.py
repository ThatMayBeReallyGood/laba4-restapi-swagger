from flask import Flask, jsonify
from flasgger import Swagger

import db
from routes.exhibitions import bp

app = Flask(__name__)

Swagger(app, template={
    'swagger': '2.0',
    'info': {
        'title': 'Exhibitions API',
        'description': 'Лабораторная работа №4',
        'version': '1.0.0',
    },
    'definitions': {
        'Exhibition': {
            'type': 'object',
            'properties': {
                'id': {'type': 'integer', 'example': 1},
                'title': {'type': 'string', 'example': 'Сокровища Эрмитажа'},
                'museum': {'type': 'string', 'example': 'Эрмитаж'},
                'city': {'type': 'string', 'example': 'Санкт-Петербург'},
                'year': {'type': 'integer', 'example': 2023},
                'exhibits_count': {'type': 'integer', 'example': 450},
                'ticket_price': {'type': 'number', 'example': 1200.0},
                'visitors_month': {'type': 'integer', 'example': 18000},
            },
        },
        'ExhibitionInput': {
            'type': 'object',
            'required': ['title', 'museum', 'city', 'year',
                         'exhibits_count', 'ticket_price', 'visitors_month'],
            'properties': {
                'title': {'type': 'string', 'example': 'Айвазовский и море'},
                'museum': {'type': 'string', 'example': 'Русский музей'},
                'city': {'type': 'string', 'example': 'Санкт-Петербург'},
                'year': {'type': 'integer', 'example': 2025},
                'exhibits_count': {'type': 'integer', 'example': 120},
                'ticket_price': {'type': 'number', 'example': 750.0},
                'visitors_month': {'type': 'integer', 'example': 9000},
            },
        },
        'Error': {
            'type': 'object',
            'properties': {'error': {'type': 'string', 'example': 'Выставка не найдена'}},
        },
        'Errors': {
            'type': 'object',
            'properties': {'errors': {'type': 'object',
                           'example': {'year': 'Целое число от 1800 до 2100'}}},
        },
        'Agg': {
            'type': 'object',
            'properties': {
                'avg': {'type': 'number', 'example': 2022.5},
                'min': {'type': 'number', 'example': 2020},
                'max': {'type': 'number', 'example': 2025},
            },
        },
    },
})

db.init_app(app)
db.init_db()

app.register_blueprint(bp, url_prefix='/api')


@app.route('/')
def index():
    return jsonify({
        "message": "REST API is running",
        "docs": "/apidocs",
        "api": '/api/exhibitions',
    })

# @app.route('/health')
# def health():
#     """
#     Проверка работоспособности сервиса
#     ---
#     tags:
#         - Служебные
#     responses:
#         200:
#             description: Сервис жив и отвечает JSON-ом
#     """
#     return {"status": "ok"}

if __name__ == '__main__':
    app.run(debug=True)