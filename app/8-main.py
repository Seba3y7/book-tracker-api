from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

# creates the tables if they do not exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book Tracker API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/books", response_model=schemas.BookOut, status_code=201)
def create_book(data: schemas.BookCreate, db: Session = Depends(get_db)):
    book = models.Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/books", response_model=List[schemas.BookOut])
def list_books(status: Optional[schemas.Status] = None, db: Session = Depends(get_db)):
    query = db.query(models.Book)
    if status:
        query = query.filter(models.Book.status == status)
    return query.order_by(models.Book.id).all()


@app.get("/books/{book_id}", response_model=schemas.BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(models.Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.put("/books/{book_id}", response_model=schemas.BookOut)
def update_book(book_id: int, data: schemas.BookUpdate, db: Session = Depends(get_db)):
    book = db.get(models.Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.get(models.Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
