"""
SmartLine AI — Flask Application Factory
backend/app/__init__.py
"""

from flask import Flask, jsonify
from sqlalchemy import text
from app.config import Config
from app.extensions import db, migrate, jwt, cors
from app.routes import all_blueprints


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    # Register Blueprints
    for bp in all_blueprints:
        app.register_blueprint(bp)

    # Root API Welcome Routes
    @app.route("/", methods=["GET"])
    @app.route("/api", methods=["GET"])
    def index():
        return jsonify({
            "success": True,
            "service": "SmartLine AI OPD Queue Management System API",
            "version": "1.0.0",
            "documentation": "Backend REST API for OPD Queue Predictions & Management",
            "endpoints": {
                "health_check": "/api/health",
                "auth": "/api/auth",
                "doctors": "/api/doctors",
                "appointments": "/api/appointments",
                "queue": "/api/queue",
                "predictions": "/api/predictions",
                "notifications": "/api/notifications",
                "feedback": "/api/feedback",
                "admin": "/api/admin"
            }
        }), 200

    # Dynamic Health Check Route
    @app.route("/api/health", methods=["GET"])
    def health_check():
        db_status = "disconnected"
        try:
            db.session.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"

        return jsonify({
            "success": True,
            "service": "SmartLine AI API",
            "database": db_status
        }), 200

    # Error Handlers
    register_error_handlers(app)

    return app


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"success": False, "error": {"code": "BAD_REQUEST", "message": str(e.description if hasattr(e, 'description') else 'Bad Request')}}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"success": False, "error": {"code": "UNAUTHORIZED", "message": "Authentication required."}}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"success": False, "error": {"code": "FORBIDDEN", "message": "Access forbidden."}}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Resource not found."}}), 404

    @app.errorhandler(409)
    def conflict(e):
        return jsonify({"success": False, "error": {"code": "CONFLICT", "message": str(e.description if hasattr(e, 'description') else 'Resource conflict')}}), 409

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"success": False, "error": {"code": "UNPROCESSABLE_ENTITY", "message": "Unprocessable payload."}}), 422

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "error": {"code": "INTERNAL_SERVER_ERROR", "message": "An internal server error occurred."}}), 500
