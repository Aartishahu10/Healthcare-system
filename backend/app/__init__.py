import os
from pathlib import Path
from flask import Flask, abort, jsonify, send_from_directory
from flask_cors import CORS
from .config import Config
from .extensions import db, jwt


def create_app(config_class=Config):
    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    app = Flask(
        __name__,
        static_folder=str(frontend_dist / "assets"),
        static_url_path="/assets",
    )
    app.config["FRONTEND_DIST"] = str(frontend_dist)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["FRONTEND_URL"]}})

    from .routes.auth import auth_bp
    from .routes.pets import pets_bp
    from .routes.appointments import appointments_bp
    from .routes.medical import medical_bp
    from .routes.ai import ai_bp
    from .routes.admin import admin_bp
    from .routes.notifications import notifications_bp
    from .routes.doctors import doctors_bp
    from .routes.clinics import clinics_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(pets_bp, url_prefix="/api/pets")
    app.register_blueprint(appointments_bp, url_prefix="/api/appointments")
    app.register_blueprint(medical_bp, url_prefix="/api")
    app.register_blueprint(ai_bp, url_prefix="/api/ai")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(notifications_bp, url_prefix="/api")
    app.register_blueprint(doctors_bp, url_prefix="/api")
    app.register_blueprint(clinics_bp, url_prefix="/api")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "Smart Veterinary Healthcare API"})

    @app.get("/")
    @app.get("/<path:path>")
    def frontend(path=""):
        if path.startswith("api/"):
            abort(404)
        index = Path(app.config["FRONTEND_DIST"]) / "index.html"
        if not index.exists():
            return jsonify({
                "error": "Frontend build not found. Run npm run build in the frontend directory."
            }), 503
        return send_from_directory(app.config["FRONTEND_DIST"], "index.html")

    @app.errorhandler(413)
    def file_too_large(_):
        return jsonify({"error": "Uploaded file exceeds the allowed size"}), 413

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Resource not found"}), 404

    with app.app_context():
        db.create_all()
    return app

