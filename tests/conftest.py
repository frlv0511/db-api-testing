import os
import tempfile

import pytest

from app import create_app
from app import db as db_module


@pytest.fixture()
def app():
    """
    Создаёт Flask-приложение с отдельным временным файлом SQLite под каждый тест.
    Файл создаётся перед тестом и удаляется после — БД всегда чистая и изолированная.
    """
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    test_app = create_app(config={"TESTING": True, "DB_PATH": db_path})

    yield test_app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture()
def client(app):
    """Тестовый HTTP-клиент Flask для отправки запросов к API."""
    return app.test_client()


@pytest.fixture()
def db_path(app):
    """Путь к файлу БД текущего теста — для прямых SQL-проверок в обход API."""
    return app.config["DB_PATH"]
