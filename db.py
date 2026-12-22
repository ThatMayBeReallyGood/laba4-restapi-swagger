import sqlite3
from flask import Flask, g

DATABASE = 'exhibitions.db'

SCHEMA = """
CREATE TABLE IF NOT EXISTS exhibitions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT    NOT NULL,
    museum          TEXT    NOT NULL,
    city            TEXT    NOT NULL,
    year            INTEGER NOT NULL,
    exhibits_count  INTEGER NOT NULL,
    ticket_price    REAL    NOT NULL,
    visitors_month  INTEGER NOT NULL
);
"""

SEED = [
    ("Сокровища Эрмитажа", "Эрмитаж", "Санкт-Петербург", 2023, 450, 1200.0, 18000),
    ("Передвижники", "Третьяковская галерея", "Москва", 2022, 320, 900.0, 15000),
    ("Моне и импрессионисты", "Музей Пушкина", "Москва", 2024, 210, 1500.0, 22000),
    ("Сибирские пейзажи", "Краеведческий музей", "Томск", 2021, 80, 300.0, 4000),
    ("Золото скифов", "Эрмитаж", "Санкт-Петербург", 2020, 150, 1000.0, 12000),
]

def get_db():
    """Одно соединение на запрос, живёт во flask.g."""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(exc=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Создаёт таблицу и сидирует данные. Вызывается один раз при старте"""
    db = sqlite3.connect(DATABASE)
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM exhibitions").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO exhibitions (title, museum, city, year,"
            " exhibits_count, ticket_price, visitors_month)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            SEED,
        )
    db.commit()
    db.close()

def init_app(app: Flask):
    app.teardown_appcontext(close_db)
