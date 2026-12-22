from flask import Blueprint, jsonify, request

from db import get_db
from validation import validate_exhibition

bp = Blueprint('exhibitions', __name__)

SORTABLE = {'id', 'title', 'museum', 'city', 'year',
            'exhibits_count', 'ticket_price', 'visitors_month'}
NUMERIC = ('year', 'exhibits_count', 'ticket_price', 'visitors_month')
FIELDS = list(SORTABLE) + list(NUMERIC)

@bp.route('/exhibitions', methods=['GET'])
def list_exhibitions():
    """
    Получить список выставок с сортировкой
    ---
    tags:
      - Выставки
    parameters:
      - name: sort_by
        in: query
        type: string
        enum: [id, title, museum, city, year, exhibits_count, ticket_price, visitors_month]
        default: id
        description: Поле для сортировки
      - name: order
        in: query
        type: string
        enum: [asc, desc]
        default: asc
        description: Направление сортировки
    responses:
      200:
        description: Массив выставок
      400:
        description: Недопустимые параметры сортировки
    """
    sort_by = request.args.get('sort_by', 'id')
    order = request.args.get('order', 'asc')
    if sort_by not in SORTABLE:
        return jsonify({'error': f'Недопустимое поле сортировки: {sort_by}'}), 400
    if order not in ('asc', 'desc'):
        return jsonify({'error': 'Порядок сортировки: asc или desc'}), 400

    db = get_db()
    rows = db.execute(f'SELECT * FROM exhibitions ORDER BY {sort_by} {order}').fetchall()
    return jsonify([dict(row) for row in rows]), 200

@bp.route('/exhibitions/<int:ex_id>', methods=['GET'])
def get_exhibition(ex_id):
    """
    Получить одну выставку по идентификатору
    ---
    tags:
      - Выставки
    parameters:
      - name: ex_id
        in: path
        type: integer
        required: true
        description: Идентификатор выставки
    responses:
      200:
        description: Найденная выставка
        schema:
          $ref: '#/definitions/Exhibition'
      404:
        description: Выставка не найдена
        schema:
          $ref: '#/definitions/Error'
    """
    db = get_db()
    row = db.execute('SELECT * FROM exhibitions WHERE id = ?', (ex_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Выставка не найдена'}), 404
    return jsonify(dict(row)), 200

@bp.route('/exhibitions', methods=['POST'])
def create_exhibition():
    """
    Создать новую выставку
    ---
    tags:
      - Выставки
    parameters:
      - name: body
        in: body
        required: true
        schema:
          $ref: '#/definitions/ExhibitionInput'
    responses:
      201:
        description: Выставка создана, в заголовке Location её адрес
        schema:
          $ref: '#/definitions/Exhibition'
      400:
        description: Ошибки валидации полей
        schema:
          $ref: '#/definitions/Errors'
    """
    data = request.get_json(silent=True)
    clean, errors = validate_exhibition(data)
    if errors:
        return jsonify({'errors': errors}), 400

    assert clean is not None
    db = get_db()
    cur = db.execute(
        'INSERT INTO exhibitions (title, museum, city, year,'
        ' exhibits_count, ticket_price, visitors_month)'
        ' VALUES (:title, :museum, :city, :year, :exhibits_count,'
        ' :ticket_price, :visitors_month)',
        clean,
    )
    db.commit()
    row = db.execute('SELECT * FROM exhibitions WHERE id = ?', (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201, {'Location': f'/api/exhibitions/{cur.lastrowid}'}

@bp.route('/exhibitions/<int:ex_id>', methods=['PUT'])
def update_exhibition(ex_id):
    """
    Полностью обновить выставку по идентификатору
    ---
    tags:
      - Выставки
    parameters:
      - name: ex_id
        in: path
        type: integer
        required: true
        description: Идентификатор выставки
      - name: body
        in: body
        required: true
        schema:
          $ref: '#/definitions/ExhibitionInput'
    responses:
      200:
        description: Обновлённая выставка
        schema:
          $ref: '#/definitions/Exhibition'
      400:
        description: Ошибки валидации полей
        schema:
          $ref: '#/definitions/Errors'
      404:
        description: Выставка не найдена
        schema:
          $ref: '#/definitions/Error'
    """
    db = get_db()
    if db.execute('SELECT 1 FROM exhibitions WHERE id = ?', (ex_id,)).fetchone() is None:
        return jsonify({'error': 'Выставка не найдена'}), 404

    data = request.get_json(silent=True)
    clean, errors = validate_exhibition(data)
    if errors:
        return jsonify({'errors': errors}), 400

    assert clean is not None
    clean['id'] = ex_id
    db.execute(
        'UPDATE exhibitions SET title = :title, museum = :museum, city = :city,'
        ' year = :year, exhibits_count = :exhibits_count, ticket_price = :ticket_price,'
        ' visitors_month = :visitors_month WHERE id = :id',
        clean,
    )
    db.commit()
    row = db.execute('SELECT * FROM exhibitions WHERE id = ?', (ex_id,)).fetchone()
    return jsonify(dict(row)), 200

@bp.route('/exhibitions/<int:ex_id>', methods=['PATCH'])
def patch_exhibition(ex_id):
    """
    Частично обновить выставку по идентификатору
    ---
    tags:
      - Выставки
    parameters:
      - name: ex_id
        in: path
        type: integer
        required: true
        description: Идентификатор выставки
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            museum:
              type: string
            city:
              type: string
            year:
              type: integer
            exhibits_count:
              type: integer
            ticket_price:
              type: number
            visitors_month:
              type: integer
    responses:
      200:
        description: Обновлённая выставка
        schema:
          $ref: '#/definitions/Exhibition'
      400:
        description: Ошибки валидации полей
        schema:
          $ref: '#/definitions/Errors'
      404:
        description: Выставка не найдена
        schema:
          $ref: '#/definitions/Error'
    """
    db = get_db()
    row = db.execute('SELECT * FROM exhibitions WHERE id = ?', (ex_id,)).fetchone()
    if row is None:
        return jsonify({'error': 'Выставка не найдена'}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        clean, errors = validate_exhibition(data)
        return jsonify({'errors': errors}), 400

    updated = dict(row)
    updated.update(data)
    clean, errors = validate_exhibition(updated)
    if errors:
        return jsonify({'errors': errors}), 400

    assert clean is not None
    changed_fields = {field: clean[field] for field in data if field in clean and clean[field] != row[field]}
    if changed_fields:
        assignments = ', '.join(f'{field} = :{field}' for field in changed_fields)
        changed_fields['id'] = ex_id
        db.execute(
            f'UPDATE exhibitions SET {assignments} WHERE id = :id',
            changed_fields,
        )
        db.commit()

    row = db.execute('SELECT * FROM exhibitions WHERE id = ?', (ex_id,)).fetchone()
    return jsonify(dict(row)), 200

@bp.route('/exhibitions/<int:ex_id>', methods=['DELETE'])
def delete_exhibition(ex_id):
    """
    Удалить выставку по идентификатору
    ---
    tags:
      - Выставки
    parameters:
      - name: ex_id
        in: path
        type: integer
        required: true
        description: Идентификатор выставки
    responses:
      204:
        description: Выставка удалена, тело ответа пустое
      404:
        description: Выставка не найдена
        schema:
          $ref: '#/definitions/Error'
    """
    db = get_db()
    cur = db.execute('DELETE FROM exhibitions WHERE id = ?', (ex_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({'error': 'Выставка не найдена'}), 404
    return '', 204

@bp.route('/stats', methods=['GET'])
def stats():
    """
    Агрегированная статистика по числовым полям
    ---
    tags:
      - Статистика
    responses:
      200:
        description: Среднее, минимум и максимум по каждому числовому полю
        schema:
          type: object
          properties:
            year:
              $ref: '#/definitions/Agg'
            exhibits_count:
              $ref: '#/definitions/Agg'
            ticket_price:
              $ref: '#/definitions/Agg'
            visitors_month:
              $ref: '#/definitions/Agg'
    """
    db = get_db()
    row = db.execute(
        'SELECT AVG(year), MIN(year), MAX(year),'
        ' AVG(exhibits_count), MIN(exhibits_count), MAX(exhibits_count),'
        ' AVG(ticket_price), MIN(ticket_price), MAX(ticket_price),'
        ' AVG(visitors_month), MIN(visitors_month), MAX(visitors_month)'
        ' FROM exhibitions'
    ).fetchone()

    result = {}
    for i, field in enumerate(NUMERIC):
        avg = row[i * 3]
        result[field] = {
            'avg': round(avg, 2) if avg is not None else None,
            'min': row[i * 3 + 1],
            'max': row[i * 3 + 2],
        }
    return jsonify(result), 200