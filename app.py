import os
from functools import wraps
from pathlib import Path

from flask import Flask, request, render_template, Response
import logging
from logging.handlers import RotatingFileHandler
from flask_sqlalchemy import SQLAlchemy
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

# Diretório de dados (SQLite + logs)
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

LOG_PATH = DATA_DIR / "flask.log"
DB_PATH = DATA_DIR / "app.db"

# Configuração de logs com rotação para evitar arquivos muito grandes
handler = RotatingFileHandler(str(LOG_PATH), maxBytes=10000, backupCount=3)
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s')
handler.setFormatter(formatter)

app = Flask(__name__)
app.logger.addHandler(handler)
app.logger.setLevel(logging.DEBUG)

# Configuração do banco de dados SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Autenticação básica (usuário/senha via env)
APP_USER = os.getenv('APP_USER', 'admin')
APP_PASS = os.getenv('APP_PASS', 'secret')


def check_auth(username: str, password: str) -> bool:
    return username == APP_USER and password == APP_PASS


def authenticate() -> Response:
    return Response('Unauthorized', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})


def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)

    return decorated


db = SQLAlchemy(app)

# Métricas Prometheus
REQUEST_COUNT = Counter('request_count', 'Total de requisições', ['method', 'endpoint', 'http_status'])


@app.after_request
def after_request(response):
    REQUEST_COUNT.labels(method=request.method, endpoint=request.path, http_status=response.status_code).inc()
    return response


# Modelo de banco de dados simples
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return f'<User {self.name}>'


# Criar tabelas no banco
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    try:
        app.logger.info("Acesso à rota home")
        return render_template("index.html")
    except Exception as e:
        app.logger.error(f"Erro na rota home: {e}")
        return "Erro interno", 500


@app.route("/sobre")
def sobre():
    try:
        app.logger.info("Acesso à rota sobre")
        return "Página Sobre - Flask no WSL"
    except Exception as e:
        app.logger.error(f"Erro na rota sobre: {e}")
        return "Erro interno", 500


@app.route("/health")
def health():
    try:
        app.logger.info("Verificação de saúde do aplicativo")
        return {"status": "OK"}, 200
    except Exception as e:
        app.logger.error(f"Erro na rota health: {e}")
        return {"status": "ERROR", "message": str(e)}, 500


@app.route("/metrics")
def metrics():
    return generate_latest(), CONTENT_TYPE_LATEST


@app.route("/add_user/<name>")
def add_user(name):
    try:
        new_user = User(name=name)
        db.session.add(new_user)
        db.session.commit()
        app.logger.info(f"Usuário {name} adicionado")
        return f"Usuário {name} adicionado com sucesso!"
    except Exception as e:
        app.logger.error(f"Erro ao adicionar usuário: {e}")
        db.session.rollback()
        return "Erro ao adicionar usuário", 500


@app.route("/users")
def users():
    try:
        users_list = User.query.all()
        app.logger.info("Acesso à rota users")
        return render_template("users.html", users=users_list)
    except Exception as e:
        app.logger.error(f"Erro na rota users: {e}")
        return "Erro interno", 500


@app.route("/api/users", methods=["GET"])
@requires_auth
def api_list_users():
    users_list = User.query.all()
    return {"users": [{"id": u.id, "name": u.name} for u in users_list]}, 200


@app.route("/api/users", methods=["POST"])
@requires_auth
def api_create_user():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return {"error": "name is required"}, 400

    new_user = User(name=name)
    db.session.add(new_user)
    db.session.commit()
    app.logger.info(f"Usuário {name} adicionado via API")
    return {"id": new_user.id, "name": new_user.name}, 201


@app.route("/api/users/<int:user_id>", methods=["GET"])
@requires_auth
def api_get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "not found"}, 404
    return {"id": user.id, "name": user.name}, 200


@app.route("/api/users/<int:user_id>", methods=["PUT"])
@requires_auth
def api_update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "not found"}, 404

    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return {"error": "name is required"}, 400

    user.name = name
    db.session.commit()
    return {"id": user.id, "name": user.name}, 200


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
@requires_auth
def api_delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "not found"}, 404

    db.session.delete(user)
    db.session.commit()
    return "", 204


@app.errorhandler(404)
def page_not_found(e):
    app.logger.warning("Página não encontrada: 404")
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(e):
    app.logger.error(f"Erro interno: {e}")
    return render_template("500.html"), 500


if __name__ == "__main__":
    debug = os.getenv("FLASK_ENV", "development") != "production"
    app.run(host="0.0.0.0", debug=debug)
