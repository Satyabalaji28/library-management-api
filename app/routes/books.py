from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import status
from app.dependencies.database import get_db
from app.schemas.book import BookCreate, BookResponse, BookUpdate, BorrowResponse, OverdueBookResponse
from app.services.book_service import create_book, delete_book, get_all_books, get_book_by_id, reserve_book, update_book, return_book, get_overdue_books
from app.services.book_service import borrow_book
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.book import BorrowedBookResponse
from app.services.book_service import get_my_borrowed_books
from app.dependencies.roles import require_roles
from app.core.roles import Roles
from app.schemas.book import ReservationResponse
from fastapi import BackgroundTasks

router = APIRouter(prefix="/books",tags=["Books"])


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def add_book(book: BookCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(Roles.ADMIN))):
    return create_book(db, book)

@router.get("/", response_model=list[BookResponse])
def get_books(
    search: str = "",
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    return get_all_books(
        db=db,
        search=search,
        skip=skip,
        limit=limit
    )

@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id : int, db : Session = Depends(get_db)):
    return get_book_by_id(db,book_id)

@router.put("/{book_id}", response_model = BookResponse)
def edit_book(book_id : int, book: BookUpdate, db : Session = Depends(get_db), current_user: User = Depends(require_roles(Roles.ADMIN))):
    return update_book(db,book_id,book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_book(book_id : int, db : Session = Depends(get_db), current_user: User = Depends(require_roles(Roles.ADMIN))):
    return delete_book(db,book_id)

@router.post("/{book_id}/borrow", response_model=BorrowResponse)
def borrow(book_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return borrow_book(db, book_id, current_user)

@router.post("/{book_id}/return", response_model=BorrowResponse)
def return_book_route(
    book_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return return_book(
        db=db,
        book_id=book_id,
        current_user=current_user,
        background_tasks=background_tasks
    )

@router.get(
    "/my/borrowed-books",
    response_model=list[BorrowedBookResponse]
)
def my_borrowed_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_my_borrowed_books(
        db=db,
        current_user=current_user
    )

@router.get(
    "/overdue",
    response_model=list[OverdueBookResponse]
)
def overdue_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(Roles.LIBRARIAN))
):
    return get_overdue_books(db)

@router.post(
    "/{book_id}/reserve",
    response_model=ReservationResponse
)
def reserve(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return reserve_book(
        db=db,
        book_id=book_id,
        current_user=current_user
    )