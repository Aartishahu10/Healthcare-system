import pytest
from app import create_app
from app.config import Config
from app.extensions import db


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    JWT_SECRET_KEY = "test-secret-key-that-is-at-least-32-characters"


@pytest.fixture()
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as test_client:
        yield test_client


def register_owner(client, email="owner@example.com"):
    response = client.post("/api/auth/register", json={
        "email": email, "password": "securepass123", "full_name": "Test Owner",
        "role": "owner"
    })
    assert response.status_code == 201


def test_health_and_registration(client):
    assert client.get("/api/health").status_code == 200
    register_owner(client)
    assert client.post("/api/auth/register", json={
        "email": "owner@example.com", "password": "securepass123",
        "full_name": "Duplicate", "role": "owner"
    }).status_code == 409


def test_owner_login_and_pet_workflow(client):
    register_owner(client)
    login = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "securepass123"
    })
    assert login.status_code == 200
    token = login.get_json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    create = client.post("/api/pets", json={
        "name": "Milo", "species": "Dog", "breed": "Beagle"
    }, headers=headers)
    assert create.status_code == 201
    pets = client.get("/api/pets", headers=headers)
    assert pets.status_code == 200
    assert pets.get_json()[0]["name"] == "Milo"


def test_role_access_is_enforced(client):
    register_owner(client)
    login = client.post("/api/auth/login", json={
        "email": "owner@example.com", "password": "securepass123"
    })
    headers = {"Authorization": f"Bearer {login.get_json()['access_token']}"}
    assert client.get("/api/admin/analytics", headers=headers).status_code == 403


def test_doctor_registration_and_directory(client):
    response = client.post("/api/auth/register", json={
        "email": "doctor@example.com", "password": "securepass123",
        "full_name": "Dr. Test", "role": "doctor",
        "specialization": "Small Animal Medicine", "license_number": "LIC-123"
    })
    assert response.status_code == 201
    login = client.post("/api/auth/login", json={
        "email": "doctor@example.com", "password": "securepass123"
    })
    headers = {"Authorization": f"Bearer {login.get_json()['access_token']}"}
    directory = client.get("/api/doctors", headers=headers)
    assert directory.status_code == 200
    assert directory.get_json()[0]["specialization"] == "Small Animal Medicine"
