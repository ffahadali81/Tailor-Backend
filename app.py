from flask import Flask, jsonify, render_template
from .config import Config
from .customers import customers_bp
from .orders import orders_bp
from .payments import payments_bp

def create_app():
    app = Flask(
        __name__,
        template_folder="../frontend",
        static_folder="../frontend",
        static_url_path="/static",
    )
    app.config.from_object(Config)

    app.register_blueprint(customers_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(payments_bp)

    @app.get("/")
    def dashboard():
        return render_template("dashboard.html")

    @app.get("/customers")
    def customers_page():
        return render_template("customers.html")

    @app.get("/orders")
    def orders_page():
        return render_template("orders.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "application": "Tailor Shop Management System"})

    @app.errorhandler(404)
    def not_found(error):
        if app.accept_mimetypes.accept_json and not app.accept_mimetypes.accept_html:
            return jsonify({"error": "Resource not found."}), 404
        return "Page not found", 404

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
