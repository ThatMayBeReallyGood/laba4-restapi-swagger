import pytest

import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DATABASE', tmp_path / 'test_exhibitions.db')

    from app import app

    db.init_db()
    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client
