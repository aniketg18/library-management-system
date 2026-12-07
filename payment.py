from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

from library.money import Money


class PaymentMethod(Enum):
    CASH = "Cash"
    UPI = "UPI"
    CARD = "Card"


class PaymentStatus(Enum):
    SUCCESSFUL = "Successful"
    FAILED = "Failed"


@dataclass(frozen=True)
class Payment:
    payment_id: str
    member_id: str
    book_id: str
    amount: Money
    method: PaymentMethod
    status: PaymentStatus
    payment_date: date

    def __post_init__(self) -> None:
        if not self.payment_id.strip():
            raise ValueError("Payment ID cannot be empty.")

        if not self.member_id.strip():
            raise ValueError("Member ID cannot be empty.")

        if not self.book_id.strip():
            raise ValueError("Book ID cannot be empty.")

        if self.amount.amount <= Decimal("0.00"):
            raise ValueError("Payment amount must be greater than zero.")
