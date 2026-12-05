from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["to_read", "reading", "finished"]


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    pages: Optional[int] = Field(default=None, gt=0)
    status: Status = "to_read"
    rating: Optional[int] = Field(default=None, ge=1, le=5)


class BookUpdate(BaseModel):
    # every field is optional so PUT can change just one thing
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    author: Optional[str] = Field(default=None, min_length=1, max_length=100)
    pages: Optional[int] = Field(default=None, gt=0)
    status: Optional[Status] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    pages: Optional[int]
    status: str
    rating: Optional[int]
