STRING_FIELDS = ('title', 'museum', 'city')
INT_FIELDS = (
    ('year', 1800, 2100),
    ('exhibits_count', 0, 10_000_000),
    ('visitors_month', 0, 10_000_000),
)

def validate_exhibition(data):
    """Возвращает (clean_dict, errors_dict)"""
    if not isinstance(data, dict):
        return None, {'body': 'Ожидается JSON-объект'}

    clean, errors = {}, {}

    for field in STRING_FIELDS:
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors[field] = 'Непустая строка'
        else:
            clean[field] = value.strip()

    for field, low, high in INT_FIELDS:
        value = data.get(field)
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            errors[field] = f'Целое число от {low} до {high}'
        else:
            clean[field] = value

    price = data.get('ticket_price')
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        errors['ticket_price'] = 'Неотрицательное число'
    else:
        clean['ticket_price'] = float(price)

    if errors:
        return None, errors
    return clean, {}