from sqlalchemy.orm import Session
from app.models import borrow_record
from app.models.book import Book
from app.routes import books
from app.schemas.book import BookCreate, BookUpdate
from fastapi import BackgroundTasks, HTTPException
from app.models.borrow_record import BorrowRecord
from datetime import datetime
from app.models.user import User
from sqlalchemy import or_
from app.core.constants import MAX_BORROW_LIMIT
from app.services.email_service import send_email
from app.services.fine_service import calculate_fine
from app.models.reservations import Reservation
from datetime import timedelta
from app.models.borrow_record import BorrowRecord
from app.models.reservations import Reservation

def get_book_or_404(db: Session, book_id: int):
    book = db.query(Book).filter(Book.id == book_id).first()

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book


def create_book(db: Session, book: BookCreate):
    new_book = Book(
        title=book.title,
        author=book.author
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book

def get_all_books(
    db: Session,
    search: str = "",
    skip: int = 0,
    limit: int = 10
):
    books = (
        db.query(Book)
        .filter(
            or_(
                Book.title.ilike(f"%{search}%"),
                Book.author.ilike(f"%{search}%")
            )
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return books

def get_book_by_id(db : Session, book_id : int):
    book = get_book_or_404(db, book_id)
    return book

def update_book(db : Session, book_id : int, book : BookUpdate):
    db_book = get_book_or_404(db, book_id)
    db_book.title = book.title
    db_book.author = book.author
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = get_book_or_404(db, book_id)

    db.delete(db_book)
    db.commit()

def borrow_book(db: Session, book_id : int, current_user : User):
    book = get_book_or_404(db, book_id)

    active_borrows = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.return_date.is_(None)
        )
        .count()
    )

    if active_borrows >= MAX_BORROW_LIMIT:
        raise HTTPException(
            status_code=400,
            detail=f"You can borrow at most {MAX_BORROW_LIMIT} books."
        )

    existing_record = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.book_id == book_id,
            BorrowRecord.return_date.is_(None)
        )
        .first()
    )

    if existing_record:
        raise HTTPException(
            status_code=409,
            detail="Book is already borrowed."
        )

    borrow_record = BorrowRecord(
        user_id=current_user.id,
        book_id=book_id,
        borrow_date=datetime.utcnow()
    )

    db.add(borrow_record)
    db.commit()
    db.refresh(borrow_record)

    return {"message": "Book borrowed successfully"}

def return_book(db: Session, book_id: int, current_user: User, background_tasks: BackgroundTasks):
    book = get_book_or_404(db, book_id)
    
    existing_record = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.book_id == book_id,
            BorrowRecord.return_date.is_(None)
        )
        .first()
    )

    if existing_record is None :
        raise HTTPException(
            status_code=404,
            detail="Book is not currently borrowed."
        )
    
    if existing_record.user_id != current_user.id :
        raise HTTPException(
            status_code=403,
            detail="You did not borrow this book."
        )
    
    existing_record.return_date = datetime.utcnow()
    fine = calculate_fine(existing_record)


    next_reservation = (
        db.query(Reservation)
        .filter(
            Reservation.book_id == book_id
        )
        .order_by(Reservation.reserved_at)
        .first()
    )
    if next_reservation:
        now = datetime.utcnow()

        new_borrow = BorrowRecord(
            user_id=next_reservation.user_id,
            book_id=book_id,
            borrow_date=now,
            due_date=now + timedelta(days=14)
        )

        db.add(new_borrow)

        background_tasks.add_task(
            send_email,
            recipient=next_reservation.user.email,
            subject = "Library Notification",
            body = f"The book '{book.title}' you reserved is now available and has been automatically borrowed for you. Book id: {book.id}"
        )
        db.delete(next_reservation)

    db.commit()
    return {"message": "Book returned successfully", "fine": fine}

def get_my_borrowed_books(db: Session,current_user: User):
    borrow_records = (db.query(BorrowRecord).filter(BorrowRecord.user_id == current_user.id, BorrowRecord.return_date.is_(None)).all())

    books = []

    for record in borrow_records:
        books.append(record.book)

    return books

def get_overdue_books(db: Session):
    overdue_books = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.return_date == None,
            BorrowRecord.due_date < datetime.utcnow()
        )
        .all()
    )

    return overdue_books

def reserve_book(
    db: Session,
    book_id: int,
    current_user: User
):
    get_book_or_404(db, book_id)

    active_borrow = (
        db.query(BorrowRecord)
        .filter(
            BorrowRecord.book_id == book_id,
            BorrowRecord.return_date == None
        )
        .first()
    )

    if active_borrow is None:
        raise HTTPException(
            status_code=400,
            detail="Book is available. Borrow it instead."
        )

    existing_reservation = (
        db.query(Reservation)
        .filter(
            Reservation.book_id == book_id,
            Reservation.user_id == current_user.id
        )
        .first()
    )

    if existing_reservation:
        raise HTTPException(
            status_code=400,
            detail="You have already reserved this book."
        )

    reservation = Reservation(
        user_id=current_user.id,
        book_id=book_id
    )

    db.add(reservation)
    db.commit()

    return {
        "message": "Book reserved successfully."
    }