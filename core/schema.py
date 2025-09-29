from typing import List, Optional
from pydantic import BaseModel

class Author(BaseModel):
    name: str
    affiliation: Optional[str] = ""
    email: Optional[str] = ""

class Section(BaseModel):
    heading: str
    level: int
    content: str

class Reference(BaseModel):
    id: Optional[str] = ""
    text: str

class Paper(BaseModel):
    title: str
    authors: List[Author]
    abstract: str
    keywords: List[str] = []
    sections: List[Section]
    references: List[Reference]
