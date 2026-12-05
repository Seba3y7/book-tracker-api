# Book Tracker API

A small REST API to keep track of books I want to read, am reading, or finished. I built it to practice backend basics: a real database, Docker, and tests.

It is made with Python, FastAPI, SQLAlchemy and PostgreSQL.

## Run it with Docker

```
cp .env.example .env
```

Open `.env` and change the password. Then:

```
docker compose up --build
```

The API runs on http://localhost:8000. FastAPI also makes a page where you can try every endpoint at http://localhost:8000/docs.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | /health | check that the API is up |
| POST | /books | add a book |
| GET | /books | list books, optional `?status=reading` |
| GET | /books/{id} | get one book |
| PUT | /books/{id} | change a book (send only the fields you want to change) |
| DELETE | /books/{id} | delete a book |

A book has a title, an author, pages (optional), a status (`to_read`, `reading` or `finished`) and a rating from 1 to 5 (optional).

Example:

```
curl -X POST http://localhost:8000/books -H "Content-Type: application/json" \
  -d '{"title": "Clean Code", "author": "Robert Martin", "pages": 464}'

curl -X PUT http://localhost:8000/books/1 -H "Content-Type: application/json" \
  -d '{"status": "finished", "rating": 5}'
```

## Tests

```
pip install -r requirements.txt
pytest
```

The tests use a temporary SQLite database in memory, so they do not need Postgres. Or run them inside the container:

```
docker compose run --rm api pytest
```

## Structure

```
app/
  main.py       the endpoints
  models.py     the books table
  schemas.py    what a request and a response look like, with validation
  database.py   connects to the database
tests/
  test_books.py
Dockerfile
docker-compose.yml
```

## What I learned

- How a request goes from the endpoint to the database and back.
- Validating input with Pydantic, so a wrong rating or status gives a 422 error and not bad data in the table.
- Using an environment variable for the database address and password instead of writing them in the code.
- Overriding the database in tests so they run fast and do not touch real data.
- Making the api container wait for Postgres to be ready.

## Next

Login with users, pagination, and Alembic for migrations. Right now the table is created when the app starts.
