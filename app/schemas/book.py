from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BookBase(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    author: str = Field(min_length=2, max_length=50)


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass


class BookResponse(BookBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class BorrowResponse(BaseModel):
    message: str

class BorrowedBookResponse(BaseModel):
    id: int
    title: str
    author: str

    model_config = {
        "from_attributes": True
    }

class OverdueBookResponse(BaseModel):
    user_id: int
    book_id: int
    borrow_date: datetime
    due_date: datetime

    model_config = {
        "from_attributes": True
    }

class ReservationResponse(BaseModel):
    message: str