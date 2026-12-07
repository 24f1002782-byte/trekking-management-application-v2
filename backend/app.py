from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from config import Config
from models import db
from seed_admin import create_admin


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    JWTManager(app)

    # ---- Register the route files (blueprints) ----
    from routes.auth import auth_bp
    app.register_blueprint(auth_bp)
    from routes.admin import admin_bp
    app.register_blueprint(admin_bp)
    from routes.staff import staff_bp
    app.register_blueprint(staff_bp)
    from routes.trekker import trekker_bp
    app.register_blueprint(trekker_bp)
    from routes.export import export_bp
    app.register_blueprint(export_bp)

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
