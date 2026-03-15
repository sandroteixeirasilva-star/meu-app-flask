import pytest
from app import app, db, User

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_home(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b'Bem-vindo' in rv.data

def test_health(client):
    rv = client.get('/health')
    assert rv.status_code == 200
    assert rv.get_json() == {"status": "OK"}

def test_add_user(client):
    rv = client.get('/add_user/TestUser')
    assert rv.status_code == 200
    assert b'adicionado' in rv.data

def test_users(client):
    client.get('/add_user/TestUser')
    rv = client.get('/users')
    assert rv.status_code == 200
    assert b'TestUser' in rv.data