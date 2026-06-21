import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import Book


@pytest.fixture
def client(tmp_path):
    """Create a test client with an isolated SQLite database.

    Args:
        tmp_path: Temporary directory provided by pytest.

    Yields:
        TestClient: FastAPI test client.
    """
    database_url = f"sqlite:///{tmp_path / 'test.db'}"
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )
    testing_session_local = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    with testing_session_local() as db:
        db.add_all(
            [
                Book(
                    id=1,
                    title="The Great Gatsby",
                    author="F. Scott",
                    publication_year=1925,
                    genre="Fiction",
                ),
                Book(
                    id=2,
                    title="To Kill a Mockingbird",
                    author="Harper Lee",
                    publication_year=1960,
                    genre="Fiction",
                ),
                Book(
                    id=3,
                    title="Fifty Shades of Grey",
                    author="E.L. James",
                    publication_year=2011,
                    genre="18+",
                ),
                Book(
                    id=4,
                    title="The Hobbit",
                    author="J.R.R. Tolkien",
                    publication_year=1937,
                    genre="Fantasy",
                ),
            ]
        )
        db.commit()

    def override_get_db():
        """Provide a test database session for request handlers.

        Yields:
            Session: SQLAlchemy session bound to the test database.
        """
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
