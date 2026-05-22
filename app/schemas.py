from datetime import datetime
from typing import List
from pydantic import BaseModel

class QueryRequest(BaseModel):
    query: str

class SourceItem(BaseModel):
    document_id: str
    chunk_index: int
    snippet: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceItem]

class DocumentRead(BaseModel):
    id: int
    filename: str
    upload_date: datetime
    num_pages: int
    chunk_count: int
    source: str
