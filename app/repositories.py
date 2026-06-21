from sqlalchemy.orm import Session

from .models import Book
from .schemas import BookCreate, BookUpdate


def create_book(db: Session, book: BookCreate) -> Book:
    """Persist a new book.

    Args:
        db: Active database session.
        book: Validated book creation payload.

    Returns:
        Book: Created book model.
    """
    db_book = Book(
        title=book.title,
        author=book.author,
        publication_year=book.publication_year,
        genre=book.genre,
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def get_all_books(db: Session) -> list[Book]:
    """Fetch all books ordered by genre and title.

    Args:
        db: Active database session.

    Returns:
        list[Book]: Books from the database.
    """
    return db.query(Book).order_by(Book.genre, Book.title).all()


def get_book_by_id(db: Session, book_id: int) -> Book | None:
    """Fetch one book by ID.

    Args:
        db: Active database session.
        book_id: Book identifier.

    Returns:
        Book | None: Matching book, or None when it does not exist.
    """
    return db.get(Book, book_id)


def get_books_by_ids(db: Session, book_ids: list[int]) -> list[Book]:
    """Fetch books matching the provided IDs.

    Args:
        db: Active database session.
        book_ids: Book identifiers to load.

    Returns:
        list[Book]: Matching books.
    """
    return db.query(Book).filter(Book.id.in_(book_ids)).all()


def count_books_by_genre(db: Session, genre: str) -> int:
    """Count books in a genre.

    Args:
        db: Active database session.
        genre: Genre to count.

    Returns:
        int: Number of books in the genre.
    """
    return db.query(Book).filter(Book.genre == genre).count()


def update_books(
    db: Session,
    books: list[Book],
    updates: list[BookUpdate],
) -> list[Book]:
    """Apply partial updates to existing books.

    Args:
        db: Active database session.
        books: Existing book models to update.
        updates: Validated update payloads.

    Returns:
        list[Book]: Updated book models.
    """
    books_by_id = {book.id: book for book in books}

    for update in updates:
        db_book = books_by_id[update.id]
        update_data = update.model_dump(exclude_unset=True, exclude={"id"})

        for field, value in update_data.items():
            setattr(db_book, field, value)

    db.commit()

    for book in books:
        db.refresh(book)

    return books


def delete_book(db: Session, book: Book) -> None:
    """Delete a book.

    Args:
        db: Active database session.
        book: Existing book model to delete.
    """
    db.delete(book)
    db.commit()


def search_books(db: Session, query: str) -> list[Book]:
    """Search books by title or author, excluding adult books.

    Args:
        db: Active database session.
        query: Case-insensitive search text.

    Returns:
        list[Book]: Matching non-adult books.
    """
    search_pattern = f"%{query}%"
    return (
        db.query(Book)
        .filter(Book.genre != "18+")
        .filter(
            (Book.title.ilike(search_pattern))
            | (Book.author.ilike(search_pattern))
        )
        .order_by(Book.title)
        .all()
    )
