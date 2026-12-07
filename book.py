class Book:
    """Represent one book in the library."""

    def __init__(self, book_id: str, title: str, author: str) -> None:
        if not book_id.strip():
            raise ValueError("Book ID cannot be empty.")

        if not title.strip():
            raise ValueError("Book title cannot be empty.")

        if not author.strip():
            raise ValueError("Book author cannot be empty.")

        self._book_id = book_id
        self._title = title
        self._author = author
        self._available = True

    @property
    def book_id(self) -> str:
        return self._book_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def available(self) -> bool:
        return self._available

    def _mark_borrowed(self) -> None:
        self._available = False

    def _mark_returned(self) -> None:
        self._available = True

    def __repr__(self) -> str:
        return (
            f"Book(book_id={self.book_id!r}, "
            f"title={self.title!r}, available={self.available})"
        )
