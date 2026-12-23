from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class HealthOut(BaseModel):
    status: str
    database_backend: str
    has_server_gemini_key: bool
    model: str
    embedding_model: str


class SampleInfo(BaseModel):
    id: str
    title: str
    language: Literal["en", "tr"]
    description: str
    page_count: int


class NotebookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=400)
    color: str = Field(default="#0F766E", pattern=r"^#[0-9a-fA-F]{6}$")


class NotebookUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=400)
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9a-fA-F]{6}$")


class NotebookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str
    color: str
    document_count: int = 0
    created_at: datetime
    updated_at: datetime


class DocumentTextCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=10, max_length=300_000)
    notebook_id: Optional[str] = None


class SampleImportRequest(BaseModel):
    sample_id: str = Field(..., min_length=1, max_length=64)
    notebook_id: Optional[str] = None


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    notebook_id: Optional[str]
    title: str
    file_name: str
    mime_type: str
    char_count: int
    chunk_count: int
    page_count: int
    summary: str
    embedding_model: Optional[str]
    created_at: datetime


class ChunkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    document_title: str = ""
    chunk_index: int
    page_number: int
    content: str
    has_embedding: bool = False
    created_at: datetime


class CitationOut(BaseModel):
    index: int
    chunk_id: str
    document_id: str
    document_title: str
    page_number: int
    score: float
    excerpt: str
    retrieval_method: str = "bm25"


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    notebook_id: Optional[str] = None
    document_ids: Optional[list[str]] = None
    lang: Literal["tr", "en"] = "tr"
    top_k: int = Field(default=4, ge=1, le=8)


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    notebook_id: Optional[str]
    role: Literal["user", "assistant"]
    content: str
    mode: str
    citations: list[CitationOut] = Field(default_factory=list)
    created_at: datetime


class AskResponse(BaseModel):
    user_message: MessageOut
    assistant_message: MessageOut
    retrieval_method: str
