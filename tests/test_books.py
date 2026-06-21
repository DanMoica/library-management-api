def test_add_book(client):
    """Verify that a valid book can be created."""
    response = client.post(
        "/books",
        json={
            "title": "Dune",
            "author": "Frank Herbert",
            "publication_year": 1965,
            "genre": "Science Fiction",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Dune"


def test_add_book_blocks_horror(client):
    """Verify that Horror books cannot be created."""
    response = client.post(
        "/books",
        json={
            "title": "It",
            "author": "Stephen King",
            "publication_year": 1986,
            "genre": "Horror",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Books with genre Horror cannot be added"


def test_list_books_groups_by_genre_and_masks_adult_title(client):
    """Verify that book listing groups by genre and masks adult titles."""
    response = client.get("/books")

    assert response.status_code == 200
    groups = {group["genre"]: group for group in response.json()["groups"]}

    assert groups["Fiction"]["count"] == 2
    assert groups["18+"]["count"] == 1
    assert groups["18+"]["books"][0]["title"] == "*****"


def test_update_multiple_books(client):
    """Verify that multiple books can be updated in one request."""
    response = client.patch(
        "/books",
        json={
            "books": [
                {"id": 1, "author": "F. Scott Fitzgerald"},
                {"id": 2, "genre": "Classic Fiction"},
            ]
        },
    )

    assert response.status_code == 200
    books = {book["id"]: book for book in response.json()["books"]}
    assert books[1]["author"] == "F. Scott Fitzgerald"
    assert books[2]["genre"] == "Classic Fiction"


def test_update_missing_book_returns_404(client):
    """Verify that updating a missing book returns a clear 404 error."""
    response = client.patch(
        "/books",
        json={"books": [{"id": 999, "title": "Missing"}]},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Book IDs not found: [999]"


def test_delete_book(client):
    """Verify that a book can be deleted."""
    response = client.delete("/books/1")

    assert response.status_code == 204


def test_delete_missing_book_returns_404(client):
    """Verify that deleting a missing book returns a clear 404 error."""
    response = client.delete("/books/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Book ID not found: 999"


def test_delete_last_book_in_genre_is_blocked(client):
    """Verify that the last book in a genre cannot be deleted."""
    response = client.delete("/books/4")

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Cannot delete the last remaining book in a genre"
    )


def test_search_books_by_title(client):
    """Verify that search can match books by title."""
    response = client.get("/books/search", params={"query": "hobbit"})

    assert response.status_code == 200
    assert response.json()["results"][0]["title"] == "The Hobbit"


def test_search_books_by_author(client):
    """Verify that search can match books by author."""
    response = client.get("/books/search", params={"query": "Harper"})

    assert response.status_code == 200
    assert response.json()["results"][0]["author"] == "Harper Lee"


def test_search_excludes_adult_books(client):
    """Verify that search excludes adult books."""
    response = client.get("/books/search", params={"query": "Fifty"})

    assert response.status_code == 200
    assert response.json()["results"] == []


def test_validation_error_for_invalid_book_payload(client):
    """Verify that invalid create payloads return validation errors."""
    response = client.post(
        "/books",
        json={
            "title": "",
            "author": "Unknown",
            "publication_year": 0,
            "genre": "Fiction",
        },
    )

    assert response.status_code == 422
