from flask import Flask, jsonify

from config import Config
from models import db
from seed_admin import create_admin


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # ---- Register the route files (blueprints) ----

    @app.get("/")
    def home():
        return jsonify(message="Trekking Management Application API is running")

    # ---- Create the database tables and the Admin user (no manual DB work) ----
    with app.app_context():
        db.create_all()
        create_admin()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
