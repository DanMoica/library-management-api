# Library Management API

Small FastAPI assessment project for managing books in a SQLite database.

## API

- `POST /books` - add a book
- `GET /books` - list books grouped by genre
- `PATCH /books` - update multiple books
- `DELETE /books/{book_id}` - delete a book
- `GET /books/search?query=...` - search by title or author
- `GET /health` - health check

## Run

```powershell
pip install -r requirements.txt
python scripts/load_dataset.py
uvicorn app.main:app --reload
```

## Test

```powershell
pytest
```
