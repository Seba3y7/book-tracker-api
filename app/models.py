from sqlalchemy import Column, Integer, String

from .database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=False)
    pages = Column(Integer, nullable=True)
    # one of: to_read, reading, finished
    status = Column(String(20), nullable=False, default="to_read")
    rating = Column(Integer, nullable=True)  # 1 to 5
