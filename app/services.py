from sqlalchemy.orm import Session

from . import repositories
from .exceptions import BookNotFoundError, BookRuleError
from .models import Book
from .schemas import (
    BookCreate,
    BookGroup,
    BookRead,
    BookSearchResponse,
    BooksGroupedResponse,
    BooksUpdateRequest,
)


def add_book(db: Session, book: BookCreate) -> Book:
    """Create a book after applying business rules.

    Args:
        db: Active database session.
        book: Validated book creation payload.

    Returns:
        Book: Created book model.

    Raises:
        BookRuleError: If the genre is Horror.
    """
    if book.genre.casefold() == "horror":
        raise BookRuleError("Books with genre Horror cannot be added")

    return repositories.create_book(db, book)


def get_books_grouped_by_genre(db: Session) -> BooksGroupedResponse:
    """Group books by genre and mask adult titles.

    Args:
        db: Active database session.

    Returns:
        BooksGroupedResponse: Grouped books with counts.
    """
    books = repositories.get_all_books(db)
    groups_by_genre: dict[str, list[BookRead]] = {}

    for book in books:
        title = "*****" if book.genre == "18+" else book.title
        book_response = BookRead(
            id=book.id,
            title=title,
            author=book.author,
            publication_year=book.publication_year,
            genre=book.genre,
        )
        groups_by_genre.setdefault(book.genre, []).append(book_response)

    groups = [
        BookGroup(genre=genre, count=len(group_books), books=group_books)
        for genre, group_books in groups_by_genre.items()
    ]

    return BooksGroupedResponse(groups=groups)


def update_books(db: Session, request: BooksUpdateRequest) -> list[Book]:
    """Update multiple books atomically.

    Args:
        db: Active database session.
        request: Batch update payload.

    Returns:
        list[Book]: Updated books.

    Raises:
        BookNotFoundError: If any requested book does not exist.
    """
    book_ids = [book.id for book in request.books]
    existing_books = repositories.get_books_by_ids(db, book_ids)
    existing_ids = {book.id for book in existing_books}
    missing_ids = sorted(set(book_ids) - existing_ids)

    if missing_ids:
        raise BookNotFoundError(f"Book IDs not found: {missing_ids}")

    return repositories.update_books(db, existing_books, request.books)


def delete_book(db: Session, book_id: int) -> None:
    """Delete a book if it is not the last book in its genre.

    Args:
        db: Active database session.
        book_id: Book identifier.

    Raises:
        BookNotFoundError: If the book does not exist.
        BookRuleError: If deleting the book would empty its genre.
    """
    book = repositories.get_book_by_id(db, book_id)

    if book is None:
        raise BookNotFoundError(f"Book ID not found: {book_id}")

    books_in_genre = repositories.count_books_by_genre(db, book.genre)
    if books_in_genre <= 1:
        raise BookRuleError("Cannot delete the last remaining book in a genre")

    repositories.delete_book(db, book)


def search_books(db: Session, query: str) -> BookSearchResponse:
    """Search books by title or author.

    Args:
        db: Active database session.
        query: Search text.

    Returns:
        BookSearchResponse: Matching books, excluding adult books.
    """
    books = repositories.search_books(db, query.strip())
    return BookSearchResponse(results=books)
