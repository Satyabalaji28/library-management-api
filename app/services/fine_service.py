from datetime import datetime

from app.models.borrow_record import BorrowRecord


FINE_PER_DAY = 10


def calculate_fine(borrow_record: BorrowRecord):
    if borrow_record.return_date is None:
        return_date = datetime.utcnow()
    else:
        return_date = borrow_record.return_date

    if return_date <= borrow_record.due_date:
        return 0

    overdue_days = (
        return_date.date() -
        borrow_record.due_date.date()
    ).days

    return overdue_days * FINE_PER_DAY