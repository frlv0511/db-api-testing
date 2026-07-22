from flask import Flask, jsonify, request

from . import db


def create_app(config=None):
    """Фабрика приложения. config позволяет переопределить путь к БД для тестов."""
    app = Flask(__name__)
    app.config["DB_PATH"] = "app.db"

    if config:
        app.config.update(config)

    db.init_db(app.config["DB_PATH"])
    register_routes(app)
    return app


def register_routes(app):
    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.post("/users")
    def create_user():
        data = request.get_json(silent=True) or {}
        name = data.get("name")
        email = data.get("email")

        if not name or not email:
            return jsonify({"error": "Поля 'name' и 'email' обязательны"}), 400

        if db.get_user_by_email(app.config["DB_PATH"], email):
            return jsonify({"error": f"Пользователь с email '{email}' уже существует"}), 400

        user = db.create_user(app.config["DB_PATH"], name, email)
        return jsonify(user), 201

    @app.get("/users")
    def list_users_route():
        return jsonify(db.list_users(app.config["DB_PATH"])), 200

    @app.get("/users/<int:user_id>")
    def get_user_route(user_id):
        user = db.get_user_by_id(app.config["DB_PATH"], user_id)
        if user is None:
            return jsonify({"error": "Пользователь не найден"}), 404
        return jsonify(user), 200

    @app.delete("/users/<int:user_id>")
    def delete_user_route(user_id):
        user = db.get_user_by_id(app.config["DB_PATH"], user_id)
        if user is None:
            return jsonify({"error": "Пользователь не найден"}), 404
        db.delete_user(app.config["DB_PATH"], user_id)
        return jsonify({"result": "deleted"}), 200
