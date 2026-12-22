def valid_exhibition(**overrides):
    exhibition = {
        'title': 'Тестовая выставка',
        'museum': 'Тестовый музей',
        'city': 'Томск',
        'year': 2025,
        'exhibits_count': 100,
        'ticket_price': 500.0,
        'visitors_month': 1000,
    }
    exhibition.update(overrides)
    return exhibition


def test_list_exhibitions_returns_list_of_objects(client):
    response = client.get('/api/exhibitions')

    assert response.status_code == 200
    exhibitions = response.get_json()
    assert isinstance(exhibitions, list)
    assert exhibitions
    assert all(isinstance(exhibition, dict) for exhibition in exhibitions)


def test_list_exhibitions_sorts_ticket_price_descending(client):
    response = client.get('/api/exhibitions?sort_by=ticket_price&order=desc')

    assert response.status_code == 200
    prices = [exhibition['ticket_price'] for exhibition in response.get_json()]
    assert prices == sorted(prices, reverse=True)


def test_list_exhibitions_rejects_invalid_sort_field(client):
    response = client.get('/api/exhibitions?sort_by=hack')

    assert response.status_code == 400


def test_get_exhibition_and_missing_exhibition(client):
    found = client.get('/api/exhibitions/1')
    missing = client.get('/api/exhibitions/9999')

    assert found.status_code == 200
    assert isinstance(found.get_json(), dict)
    assert missing.status_code == 404


def test_create_exhibition_returns_location_and_new_record(client):
    response = client.post('/api/exhibitions', json=valid_exhibition())

    assert response.status_code == 201
    location = response.headers['Location']
    assert location.startswith('/api/exhibitions/')
    created = client.get(location)
    assert created.status_code == 200
    assert created.get_json()['title'] == 'Тестовая выставка'


def test_create_exhibition_reports_validation_errors(client):
    response = client.post(
        '/api/exhibitions',
        json=valid_exhibition(title='', year='abc'),
    )

    assert response.status_code == 400
    errors = response.get_json()['errors']
    assert 'title' in errors
    assert 'year' in errors


def test_update_exhibition_and_missing_exhibition(client):
    response = client.put(
        '/api/exhibitions/1',
        json=valid_exhibition(title='Обновленная выставка', year=2025),
    )
    missing = client.put('/api/exhibitions/9999', json=valid_exhibition())

    assert response.status_code == 200
    updated = response.get_json()
    assert updated['title'] == 'Обновленная выставка'
    assert updated['year'] == 2025
    assert missing.status_code == 404


def test_delete_exhibition_and_repeated_delete(client):
    response = client.delete('/api/exhibitions/1')
    repeated = client.delete('/api/exhibitions/1')

    assert response.status_code == 204
    assert response.data == b''
    assert repeated.status_code == 404


def test_stats_include_aggregates_for_each_numeric_field(client):
    response = client.get('/api/stats')

    assert response.status_code == 200
    stats = response.get_json()
    for field in ('year', 'exhibits_count', 'ticket_price', 'visitors_month'):
        assert {'avg', 'min', 'max'} <= stats[field].keys()
