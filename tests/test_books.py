import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# tests use a throwaway in-memory SQLite database, not the real Postgres one
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return TestClient(app)


def add_book(client, **extra):
    body = {"title": "Clean Code", "author": "Robert Martin"}
    body.update(extra)
    return client.post("/books", json=body)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_book(client):
    res = add_book(client, pages=464)
    assert res.status_code == 201
    data = res.json()
    assert data["id"] == 1
    assert data["title"] == "Clean Code"
    assert data["status"] == "to_read"
    assert data["pages"] == 464


def test_create_rejects_missing_title(client):
    res = client.post("/books", json={"author": "Someone"})
    assert res.status_code == 422


def test_create_rejects_bad_rating(client):
    assert add_book(client, rating=9).status_code == 422


def test_create_rejects_bad_status(client):
    assert add_book(client, status="maybe").status_code == 422


def test_list_books(client):
    add_book(client)
    add_book(client, title="Python Crash Course", author="Eric Matthes")
    res = client.get("/books")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_list_filter_by_status(client):
    add_book(client, status="reading")
    add_book(client, title="Other", status="finished")
    res = client.get("/books", params={"status": "finished"})
    assert [b["title"] for b in res.json()] == ["Other"]


def test_get_one_book(client):
    add_book(client)
    res = client.get("/books/1")
    assert res.status_code == 200
    assert res.json()["author"] == "Robert Martin"


def test_get_missing_book(client):
    assert client.get("/books/99").status_code == 404


def test_update_only_changes_sent_fields(client):
    add_book(client, pages=300)
    res = client.put("/books/1", json={"status": "finished", "rating": 5})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "finished"
    assert data["rating"] == 5
    assert data["title"] == "Clean Code"
    assert data["pages"] == 300


def test_update_missing_book(client):
    assert client.put("/books/99", json={"rating": 3}).status_code == 404


def test_delete_book(client):
    add_book(client)
    assert client.delete("/books/1").status_code == 204
    assert client.get("/books/1").status_code == 404


def test_delete_missing_book(client):
    assert client.delete("/books/99").status_code == 404
