from decimal import Decimal


class Money:
    """Represent a non-negative monetary amount in Indian rupees."""

    def __init__(self, amount: Decimal | int | str = 0) -> None:
        # Convert inputs safely without introducing float precision errors.
        if isinstance(amount, float):
            raise TypeError("Use Decimal, int, or str instead of float.")

        self._amount = Decimal(str(amount))

        if not self._amount.is_finite():
            raise ValueError("Money amount must be finite.")

        if self._amount < 0:
            raise ValueError("Money amount cannot be negative.")

        # Store amounts to two decimal places.
        self._amount = self._amount.quantize(Decimal("0.01"))

    @property
    def amount(self) -> Decimal:
        return self._amount

    def __add__(self, other: object) -> "Money":
        if not isinstance(other, Money):
            return NotImplemented

        return Money(self.amount + other.amount)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented

        return self.amount == other.amount

    def __repr__(self) -> str:
        return f"Money(₹{self.amount:.2f})"
