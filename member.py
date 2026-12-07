from datetime import date, datetime, timedelta


class Member:
    """Represent a registered library member."""

    def __init__(self, member_id: str, name: str) -> None:
        if not member_id.strip():
            raise ValueError("Member ID cannot be empty.")
        if not name.strip():
            raise ValueError("Member name cannot be empty.")

        self._member_id = member_id
        self._name = name
        self._borrowed_books: dict[str, tuple[date | datetime, date | datetime]] = {}

    @property
    def member_id(self) -> str:
        return self._member_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def borrowed_book_ids(self) -> tuple[str, ...]:
        return tuple(self._borrowed_books.keys())

    def due_date_for(self, book_id: str) -> date | datetime | None:
        loan = self._borrowed_books.get(book_id)
        return loan[1] if loan is not None else None

    def borrowed_on_for(self, book_id: str) -> date | datetime | None:
        loan = self._borrowed_books.get(book_id)
        return loan[0] if loan is not None else None

    def _record_borrow(
        self,
        book_id: str,
        due_date: date | datetime,
        borrowed_on: date | datetime | None = None,
    ) -> None:
        if borrowed_on is None:
            if isinstance(due_date, datetime):
                borrowed_on = due_date
            else:
                borrowed_on = due_date - timedelta(days=14)

        self._borrowed_books[book_id] = (borrowed_on, due_date)

    def _record_return(self, book_id: str) -> None:
        self._borrowed_books.pop(book_id, None)

    def __repr__(self) -> str:
        return (
            f"Member(member_id={self.member_id!r}, "
            f"name={self.name!r}, "
            f"borrowed_books={len(self._borrowed_books)})"
        )
