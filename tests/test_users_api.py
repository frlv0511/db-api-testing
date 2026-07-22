"""
Тесты связки API + БД: POST /users -> проверка через прямой SQL-запрос к БД,
что запись действительно появилась и поля совпадают с отправленными.
"""
from app import db as db_module


def test_create_user_success_and_persisted_in_db(client, db_path):
    """После успешного POST /users запись должна появиться в таблице users."""
    payload = {"name": "Иван Иванов", "email": "ivan@example.com"}

    response = client.post("/users", json=payload)
    data = response.get_json()

    assert response.status_code == 201
    assert data["name"] == payload["name"]
    assert data["email"] == payload["email"]

    # Проверяем напрямую в БД, в обход API
    user_in_db = db_module.get_user_by_email(db_path, payload["email"])
    assert user_in_db is not None
    assert user_in_db["name"] == payload["name"]
    assert user_in_db["email"] == payload["email"]


def test_create_user_missing_name_returns_400(client, db_path):
    """POST без обязательного поля 'name' должен вернуть 400 и не создавать запись."""
    response = client.post("/users", json={"email": "no-name@example.com"})

    assert response.status_code == 400
    assert db_module.get_user_by_email(db_path, "no-name@example.com") is None


def test_create_user_duplicate_email_returns_400(client, db_path):
    """Повторное создание пользователя с уже существующим email должно вернуть 400."""
    payload = {"name": "Пётр Петров", "email": "petr@example.com"}
    client.post("/users", json=payload)

    response = client.post("/users", json=payload)

    assert response.status_code == 400
    # В БД должна остаться только одна запись с этим email
    all_users = db_module.list_users(db_path)
    matching = [u for u in all_users if u["email"] == payload["email"]]
    assert len(matching) == 1


def test_get_user_by_id(client):
    """GET /users/{id} должен возвращать корректные данные созданного пользователя."""
    create_response = client.post("/users", json={"name": "Анна", "email": "anna@example.com"})
    user_id = create_response.get_json()["id"]

    response = client.get(f"/users/{user_id}")
    data = response.get_json()

    assert response.status_code == 200
    assert data["id"] == user_id
    assert data["email"] == "anna@example.com"


def test_get_nonexistent_user_returns_404(client):
    """GET несуществующего пользователя должен возвращать 404."""
    response = client.get("/users/999999")
    assert response.status_code == 404


def test_delete_user_removes_from_db(client, db_path):
    """DELETE должен удалять пользователя и из API, и из БД."""
    create_response = client.post("/users", json={"name": "Олег", "email": "oleg@example.com"})
    user_id = create_response.get_json()["id"]

    delete_response = client.delete(f"/users/{user_id}")
    assert delete_response.status_code == 200

    assert db_module.get_user_by_id(db_path, user_id) is None
    assert client.get(f"/users/{user_id}").status_code == 404
