# What I Need To Build

1. Create a FastAPI project for a Library Management API.
2. Create a SQLite database.
3. Load the provided `dataset.sql` into the database.
4. Implement an endpoint to add a new book.
   - Block adding books where the genre is `Horror`.
5. Implement an endpoint to get all books.
   - Group the books by genre when returning all books.
   - Include the number of books in each genre group.
   - Mask the title of any book where the genre is `18+`.
6. Implement an endpoint to update books.
   - Allow updating multiple books in one request.
7. Implement an endpoint to delete a book by ID.
   - Block deleting a book if it is the last book in its genre.
8. Implement an endpoint to search books by title or author.
   - Exclude books with genre `18+` from search results.
9. Add pytest tests for adding, listing, updating, deleting, and searching books.
10. Add tests for the special rules: block `Horror`, mask `18+`, block last-genre delete, and exclude `18+` from search.
11. Add a README explaining how to install, run, and test the API.
