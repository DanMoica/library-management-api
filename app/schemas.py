from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

CURRENT_YEAR = date.today().year


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, examples=["The Hobbit"])
    author: str = Field(..., min_length=1, examples=["J.R.R. Tolkien"])
    publication_year: int = Field(..., gt=0, le=CURRENT_YEAR, examples=[1937])
    genre: str = Field(..., min_length=1, examples=["Fantasy"])

    @field_validator("title", "author", "genre")
    @classmethod
    def value_must_not_be_blank(cls, value: str) -> str:
        """Strip string fields and reject blank values.

        Args:
            value: Field value to validate.

        Returns:
            str: Stripped field value.

        Raises:
            ValueError: If the value is blank.
        """
        stripped_value = value.strip()
        if not stripped_value:
            raise ValueError("must not be blank")
        return stripped_value


class BookCreate(BookBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "The Hobbit",
                "author": "J.R.R. Tolkien",
                "publication_year": 1937,
                "genre": "Fantasy",
            }
        }
    )


class BookUpdate(BaseModel):
    id: int = Field(..., gt=0)
    title: str | None = Field(default=None, min_length=1)
    author: str | None = Field(default=None, min_length=1)
    publication_year: int | None = Field(default=None, gt=0, le=CURRENT_YEAR)
    genre: str | None = Field(default=None, min_length=1)

    @field_validator("title", "author", "genre")
    @classmethod
    def value_must_not_be_blank(cls, value: str | None) -> str | None:
        """Strip optional string fields and reject blank values.

        Args:
            value: Optional field value to validate.

        Returns:
            str | None: Stripped field value, or None.

        Raises:
            ValueError: If the value is blank.
        """
        if value is None:
            return value

        stripped_value = value.strip()
        if not stripped_value:
            raise ValueError("must not be blank")
        return stripped_value


class BooksUpdateRequest(BaseModel):
    books: list[BookUpdate] = Field(..., min_length=1)


class BooksUpdateResponse(BaseModel):
    books: list["BookRead"]


class BookRead(BookBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BookGroup(BaseModel):
    genre: str
    count: int
    books: list[BookRead]


class BooksGroupedResponse(BaseModel):
    groups: list[BookGroup]


class BookSearchResponse(BaseModel):
    results: list[BookRead]
