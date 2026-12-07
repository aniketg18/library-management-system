from datetime import date, datetime, time, timedelta
from math import ceil

from library.book import Book
from library.member import Member
from library.money import Money
from library.payment import Payment, PaymentMethod, PaymentStatus


class LibraryError(Exception):
    """Base exception for library operations."""


class RecordNotFoundError(LibraryError):
    """Raised when a book or member does not exist."""


class BookUnavailableError(LibraryError):
    """Raised when a book cannot be borrowed."""


class InvalidReturnError(LibraryError):
    """Raised when a member tries to return a book they did not borrow."""


class FinePaymentError(LibraryError):
    """Raised when a fine payment is invalid."""


class Library:
    """Manage books, members, loans, fines, and payments."""

    BORROWING_DAYS = 14
    DEMO_BORROWING_SECONDS = 15
    FINE_PER_DAY = Money("5.00")
    FINE_PER_DEMO_INTERVAL = Money("5.00")
    DEMO_FINE_INTERVAL_SECONDS = 15

    def __init__(self, demo_mode: bool = False) -> None:
        self._demo_mode = demo_mode
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._outstanding_fines: dict[tuple[str, str], Money] = {}
        self._payments: list[Payment] = []

    def add_book(self, book: Book) -> None:
        if book.book_id in self._books:
            raise ValueError(f"Book ID already exists: {book.book_id}")
        self._books[book.book_id] = book

    def register_member(self, member: Member) -> None:
        if member.member_id in self._members:
            raise ValueError(f"Member ID already exists: {member.member_id}")
        self._members[member.member_id] = member

    def _get_book(self, book_id: str) -> Book:
        book = self._books.get(book_id)
        if book is None:
            raise RecordNotFoundError(f"Book not found: {book_id}")
        return book

    def _get_member(self, member_id: str) -> Member:
        member = self._members.get(member_id)
        if member is None:
            raise RecordNotFoundError(f"Member not found: {member_id}")
        return member

    def borrow_book(
        self,
        member_id: str,
        book_id: str,
        borrowed_on: date | datetime | None = None,
    ) -> date | datetime:
        member = self._get_member(member_id)
        book = self._get_book(book_id)

        if not book.available:
            raise BookUnavailableError(f"Book is not available: {book_id}")

        if book_id in member.borrowed_book_ids:
            raise BookUnavailableError("This member already borrowed this book.")

        borrow_time: date | datetime
        due_date: date | datetime

        if self._demo_mode:
            borrow_time = (
                borrowed_on if isinstance(borrowed_on, datetime) else datetime.now()
            )
            due_date = borrow_time + timedelta(seconds=self.DEMO_BORROWING_SECONDS)
        else:
            if isinstance(borrowed_on, datetime):
                borrow_time = borrowed_on
                due_date = borrow_time + timedelta(days=self.BORROWING_DAYS)
            else:
                borrow_date = borrowed_on or date.today()
                due_date = borrow_date + timedelta(days=self.BORROWING_DAYS)
                borrow_time = borrow_date

        book._mark_borrowed()
        member._record_borrow(book_id, due_date, borrow_time)
        return due_date

    def return_book(
        self,
        member_id: str,
        book_id: str,
        returned_on: date | datetime | None = None,
    ) -> Money:
        member = self._get_member(member_id)
        book = self._get_book(book_id)
        due_date = member.due_date_for(book_id)

        if due_date is None:
            raise InvalidReturnError(
                f"Member {member_id} has not borrowed book {book_id}."
            )

        if isinstance(due_date, datetime):
            return_time = (
                returned_on
                if isinstance(returned_on, datetime)
                else datetime.now()
                if returned_on is None
                else datetime.combine(returned_on, time.min)
            )
            overdue_seconds = max(0, (return_time - due_date).total_seconds())

            if self._demo_mode:
                intervals = ceil(overdue_seconds / self.DEMO_FINE_INTERVAL_SECONDS)
                fine = Money(self.FINE_PER_DEMO_INTERVAL.amount * intervals)
            else:
                overdue_days = ceil(overdue_seconds / 86400)
                fine = Money(self.FINE_PER_DAY.amount * overdue_days)
        else:
            return_date = (
                returned_on.date()
                if isinstance(returned_on, datetime)
                else returned_on or date.today()
            )

            if return_date < due_date - timedelta(days=self.BORROWING_DAYS):
                raise InvalidReturnError("Return date cannot precede the borrow date.")

            overdue_days = max(0, (return_date - due_date).days)
            fine = Money(self.FINE_PER_DAY.amount * overdue_days)

        fine_key = (member_id, book_id)
        previous_fine = self._outstanding_fines.get(fine_key, Money("0.00"))
        self._outstanding_fines[fine_key] = previous_fine + fine

        member._record_return(book_id)
        book._mark_returned()
        return fine

    def get_outstanding_fine(self, member_id: str, book_id: str) -> Money:
        self._get_member(member_id)
        self._get_book(book_id)
        return self._outstanding_fines.get((member_id, book_id), Money("0.00"))

    def pay_fine(
        self,
        member_id: str,
        book_id: str,
        amount: Money,
        method: PaymentMethod,
        paid_on: date | None = None,
    ) -> Payment:
        self._get_member(member_id)
        self._get_book(book_id)

        fine_key = (member_id, book_id)
        outstanding = self._outstanding_fines.get(fine_key, Money("0.00"))

        if amount.amount <= 0:
            raise FinePaymentError("Payment must be greater than zero.")
        if amount.amount > outstanding.amount:
            raise FinePaymentError("Payment cannot exceed the outstanding fine.")

        payment = Payment(
            payment_id=f"P{len(self._payments) + 1:03d}",
            member_id=member_id,
            book_id=book_id,
            amount=amount,
            method=method,
            status=PaymentStatus.SUCCESSFUL,
            payment_date=paid_on or date.today(),
        )

        self._outstanding_fines[fine_key] = Money(outstanding.amount - amount.amount)
        self._payments.append(payment)
        return payment

    @property
    def books(self) -> tuple[Book, ...]:
        return tuple(self._books.values())

    @property
    def members(self) -> tuple[Member, ...]:
        return tuple(self._members.values())

    @property
    def payment_history(self) -> tuple[Payment, ...]:
        return tuple(self._payments)
