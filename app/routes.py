from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from .database import get_db
from .models import Book
from .schemas import (
    BookCreate,
    BookRead,
    BookSearchResponse,
    BooksGroupedResponse,
    BooksUpdateRequest,
    BooksUpdateResponse,
)
from .services import (
    BookNotFoundError,
    BookRuleError,
    add_book,
    delete_book,
    get_books_grouped_by_genre,
    search_books,
    update_books,
)

router = APIRouter(prefix="/books", tags=["books"])


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(
    book: BookCreate,
    db: Session = Depends(get_db),
) -> Book:
    """Create a book.

    Args:
        book: Validated request body.
        db: Active database session.

    Returns:
        Book: Created book.

    Raises:
        HTTPException: If the book violates a business rule.
    """
    try:
        return add_book(db, book)
    except BookRuleError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


@router.get("", response_model=BooksGroupedResponse)
def get_books(db: Session = Depends(get_db)) -> BooksGroupedResponse:
    """Return all books grouped by genre.

    Args:
        db: Active database session.

    Returns:
        BooksGroupedResponse: Grouped books with counts.
    """
    return get_books_grouped_by_genre(db)


@router.get("/search", response_model=BookSearchResponse)
def search_books_by_title_or_author(
    query: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
) -> BookSearchResponse:
    """Search books by title or author.

    Args:
        query: Search text.
        db: Active database session.

    Returns:
        BookSearchResponse: Matching books, excluding adult books.
    """
    return search_books(db, query)


@router.patch("", response_model=BooksUpdateResponse)
def patch_books(
    request: BooksUpdateRequest,
    db: Session = Depends(get_db),
) -> BooksUpdateResponse:
    """Update multiple books in one request.

    Args:
        request: Batch update payload.
        db: Active database session.

    Returns:
        BooksUpdateResponse: Updated books.

    Raises:
        HTTPException: If any requested book does not exist.
    """
    try:
        updated_books = update_books(db, request)
    except BookNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return BooksUpdateResponse(books=updated_books)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_book(book_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a book by ID.

    Args:
        book_id: Book identifier.
        db: Active database session.

    Raises:
        HTTPException: If the book is missing or cannot be deleted.
    """
    try:
        delete_book(db, book_id)
    except BookNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except BookRuleError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
