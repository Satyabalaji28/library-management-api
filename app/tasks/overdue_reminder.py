from datetime import datetime

from app.database import SessionLocal
from app.models.borrow_record import BorrowRecord
from app.services.email_service import send_email


def send_overdue_reminders():
    db = SessionLocal()

    overdue_records = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.return_date == None,
            BorrowRecord.due_date < datetime.utcnow()
        )
        .all()
    )

    for record in overdue_records:
        send_email(
            recipient=record.user.email,
            subject="Library Overdue Reminder",
            body=f"""
Hello {record.user.username},

The book you borrowed is overdue.

Please return it as soon as possible.

Thank you.
"""
        )

    db.close()