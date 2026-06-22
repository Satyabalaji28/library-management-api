from sqlalchemy import Column, Integer, String
from app.database import Base
from sqlalchemy.orm import relationship


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    author = Column(String)

    borrow_records = relationship("BorrowRecord", back_populates="book")
    reservations = relationship("Reservation", back_populates="book")