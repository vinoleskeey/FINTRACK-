from flask import Flask, render_template
from flask_cors import CORS
from config import Config
from extensions import db, jwt, bcrypt
from routes import auth_bp, transactions_bp, dashboard_bp, budget_bp, export_bp, admin_bp, chat_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    CORS(app)

    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(transactions_bp, url_prefix="/transactions")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(budget_bp, url_prefix="/budget")
    app.register_blueprint(export_bp, url_prefix="/export")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(chat_bp, url_prefix="/chat")

    @app.route("/")
    def home():
        return render_template("index.html")

    return app

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0')
