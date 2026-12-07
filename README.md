# Library Management System

## Project Overview

This project is a Python-based library management system designed using object-oriented programming principles. It manages books, members, borrowing and returning operations, overdue fines, and fine payments.

## Key Features

- Add and manage books
- Register library members
- Borrow and return books
- Track borrowing and due dates
- Calculate overdue fines
- Support demo mode with short borrowing intervals
- Process fine payments using cash, UPI, or card
- Maintain payment history
- Validate invalid operations using custom exceptions

## Project Structure

```text
library/
├── book.py       # Book management
├── member.py     # Member and borrowing records
├── money.py      # Monetary value handling
├── payment.py    # Payment models and methods
└── library.py    # Main library operations

tests/
├── test_book.py
├── test_member.py
├── test_money.py
├── test_payment.py
└── test_library.py
```

## Concepts Demonstrated

- Classes and objects
- Encapsulation
- Properties
- Dataclasses
- Enumerations
- Custom exceptions
- Type hints
- Decimal-based currency handling
- Unit testing with pytest

## Technologies Used

- Python
- `dataclasses`
- `datetime`
- `decimal`
- `enum`
- `pytest`
