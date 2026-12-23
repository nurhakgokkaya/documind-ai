"""DocuMind AI — FastAPI backend for grounded RAG document & study note Q&A."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
import logging
import sys

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db, init_db
from app.models import Chunk, Document, Message, Notebook
from app.schemas import (
    AskRequest,
    AskResponse,
    ChunkOut,
    DocumentOut,
    DocumentTextCreate,
    HealthOut,
    MessageOut,
    NotebookCreate,
    NotebookOut,
    NotebookUpdate,
    SampleImportRequest,
    SampleInfo,
)
from app.services.chunker import (
    build_summary,
    chunk_pages,
    extract_pages_from_pdf,
    extract_pages_from_text,
)
from app.services.gemini import embed_query, embed_texts, generate_grounded_answer
from app.services.rag import build_extractive_answer, rank_chunks
from app.services.samples import get_sample_by_id, get_sample_metadata

logger = logging.getLogger(__name__)
settings = get_settings()

_ALLOWED_EXTENSIONS = {".pdf", ".md", ".txt"}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="DocuMind AI API",
    description="Grounded RAG Document & Lecture Notes Assistant powered by FastAPI, PostgreSQL, and Gemini 4.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _resolve_api_key(header_key: str | None) -> str | None:
    cleaned = (header_key or "").strip()
    if cleaned:
        return cleaned
    return (settings.gemini_api_key or "").strip() or None


def _ensure_notebook_exists(db: Session, notebook_id: str | None) -> None:
    if notebook_id is None:
        return
    if db.get(Notebook, notebook_id) is None:
        raise HTTPException(status_code=404, detail="Notebook not found.")


def _ingest_pages(
    db: Session,
    *,
    title: str,
    file_name: str,
    mime_type: str,
    pages: list[tuple[int, str]],
    notebook_id: str | None,
    api_key: str | None,
) -> Document:
    chunks_data = chunk_pages(pages)
    if not chunks_data:
        raise HTTPException(status_code=400, detail="No readable text could be extracted from this document.")

    full_text = "\n\n".join(text for _, text in pages)
    embeddings = embed_texts(
        [c["content"] for c in chunks_data],
        api_key=api_key,
        model=settings.gemini_embedding_model,
    )

    doc = Document(
        notebook_id=notebook_id,
        title=title.strip()[:200],
        file_name=file_name.strip()[:255],
        mime_type=mime_type[:100],
        char_count=len(full_text),
        chunk_count=len(chunks_data),
        page_count=len(pages),
        summary=build_summary(full_text),
        embedding_model=settings.gemini_embedding_model if embeddings else None,
    )
    db.add(doc)
    db.flush()

    for idx, chunk_item in enumerate(chunks_data):
        db.add(
            Chunk(
                document_id=doc.id,
                chunk_index=chunk_item["chunk_index"],
                page_number=chunk_item["page_number"],
                content=chunk_item["content"],
                tokens=chunk_item["tokens"],
                embedding=embeddings[idx] if embeddings else None,
            )
        )

    db.commit()
    db.refresh(doc)
    return doc


@app.get("/api/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(
        status="ok",
        database_backend=settings.database_backend,
        has_server_gemini_key=bool(settings.gemini_api_key),
        model=settings.gemini_model,
        embedding_model=settings.gemini_embedding_model,
    )


@app.get("/api/samples", response_model=list[SampleInfo])
def list_samples() -> list[SampleInfo]:
    return [SampleInfo(**item) for item in get_sample_metadata()]


@app.get("/api/notebooks", response_model=list[NotebookOut])
def list_notebooks(db: Session = Depends(get_db)) -> list[NotebookOut]:
    notebooks = db.scalars(select(Notebook).order_by(Notebook.created_at.desc())).all()
    counts = dict(
        db.execute(
            select(Document.notebook_id, func.count(Document.id))
            .where(Document.notebook_id.is_not(None))
            .group_by(Document.notebook_id)
        ).all()
    )
    return [
        NotebookOut(
            id=nb.id,
            title=nb.title,
            description=nb.description,
            color=nb.color,
            document_count=counts.get(nb.id, 0),
            created_at=nb.created_at,
            updated_at=nb.updated_at,
        )
        for nb in notebooks
    ]


@app.post("/api/notebooks", response_model=NotebookOut, status_code=status.HTTP_201_CREATED)
def create_notebook(payload: NotebookCreate, db: Session = Depends(get_db)) -> NotebookOut:
    nb = Notebook(
        title=payload.title.strip(),
        description=payload.description.strip(),
        color=payload.color,
    )
    db.add(nb)
    db.commit()
    db.refresh(nb)
    return NotebookOut(
        id=nb.id,
        title=nb.title,
        description=nb.description,
        color=nb.color,
        document_count=0,
        created_at=nb.created_at,
        updated_at=nb.updated_at,
    )


@app.patch("/api/notebooks/{notebook_id}", response_model=NotebookOut)
def update_notebook(
    notebook_id: str, payload: NotebookUpdate, db: Session = Depends(get_db)
) -> NotebookOut:
    nb = db.get(Notebook, notebook_id)
    if nb is None:
        raise HTTPException(status_code=404, detail="Notebook not found.")
    if payload.title is not None:
        nb.title = payload.title.strip()
    if payload.description is not None:
        nb.description = payload.description.strip()
    if payload.color is not None:
        nb.color = payload.color
    db.commit()
    db.refresh(nb)
    doc_count = db.scalar(
        select(func.count(Document.id)).where(Document.notebook_id == nb.id)
    ) or 0
    return NotebookOut(
        id=nb.id,
        title=nb.title,
        description=nb.description,
        color=nb.color,
        document_count=doc_count,
        created_at=nb.created_at,
        updated_at=nb.updated_at,
    )


@app.delete("/api/notebooks/{notebook_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notebook(notebook_id: str, db: Session = Depends(get_db)) -> None:
    nb = db.get(Notebook, notebook_id)
    if nb is None:
        raise HTTPException(status_code=404, detail="Notebook not found.")
    db.delete(nb)
    db.commit()


@app.get("/api/documents", response_model=list[DocumentOut])
def list_documents(
    notebook_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> list[DocumentOut]:
    stmt = select(Document).order_by(Document.created_at.desc())
    if notebook_id:
        stmt = stmt.where(Document.notebook_id == notebook_id)
    docs = db.scalars(stmt).all()
    return [DocumentOut.model_validate(doc) for doc in docs]


@app.post("/api/documents/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(default=None),
    notebook_id: Optional[str] = Form(default=None),
    x_gemini_api_key: Optional[str] = Header(default=None, alias="X-Gemini-Api-Key"),
    db: Session = Depends(get_db),
) -> DocumentOut:
    cleaned_notebook = (notebook_id or "").strip() or None
    _ensure_notebook_exists(db, cleaned_notebook)

    file_name = Path(file.filename or "document.txt").name
    ext = Path(file_name).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload a .pdf, .md, or .txt file.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(raw_bytes) > settings.max_upload_bytes:
        raise HTTPException(status_code=400, detail="File exceeds the 10 MB size limit.")

    if ext == ".pdf":
        try:
            pages = extract_pages_from_pdf(raw_bytes)
        except Exception as exc:
            logger.warning("PDF extraction failed: %s", exc)
            raise HTTPException(status_code=400, detail="Could not parse this PDF file.") from exc
        mime_type = "application/pdf"
    else:
        text = raw_bytes.decode("utf-8", errors="replace")
        pages = extract_pages_from_text(text)
        mime_type = "text/markdown" if ext == ".md" else "text/plain"

    doc_title = (title or "").strip() or Path(file_name).stem.replace("_", " ").replace("-", " ")
    doc = _ingest_pages(
        db,
        title=doc_title,
        file_name=file_name,
        mime_type=mime_type,
        pages=pages,
        notebook_id=cleaned_notebook,
        api_key=_resolve_api_key(x_gemini_api_key),
    )
    return DocumentOut.model_validate(doc)


@app.post("/api/documents/text", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def create_text_document(
    payload: DocumentTextCreate,
    x_gemini_api_key: Optional[str] = Header(default=None, alias="X-Gemini-Api-Key"),
    db: Session = Depends(get_db),
) -> DocumentOut:
    cleaned_notebook = (payload.notebook_id or "").strip() or None
    _ensure_notebook_exists(db, cleaned_notebook)

    pages = extract_pages_from_text(payload.content)
    safe_slug = "".join(ch if ch.isalnum() else "_" for ch in payload.title.lower()).strip("_")[:60]
    doc = _ingest_pages(
        db,
        title=payload.title,
        file_name=f"{safe_slug or 'note'}.md",
        mime_type="text/markdown",
        pages=pages,
        notebook_id=cleaned_notebook,
        api_key=_resolve_api_key(x_gemini_api_key),
    )
    return DocumentOut.model_validate(doc)


@app.post("/api/documents/sample", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def import_sample_document(
    payload: SampleImportRequest,
    x_gemini_api_key: Optional[str] = Header(default=None, alias="X-Gemini-Api-Key"),
    db: Session = Depends(get_db),
) -> DocumentOut:
    sample = get_sample_by_id(payload.sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample document not found.")

    cleaned_notebook = (payload.notebook_id or "").strip() or None
    _ensure_notebook_exists(db, cleaned_notebook)

    pages = [(idx, content) for idx, content in enumerate(sample["pages"], start=1)]
    doc = _ingest_pages(
        db,
        title=sample["title"],
        file_name=sample["file_name"],
        mime_type="text/markdown",
        pages=pages,
        notebook_id=cleaned_notebook,
        api_key=_resolve_api_key(x_gemini_api_key),
    )
    return DocumentOut.model_validate(doc)


@app.get("/api/documents/{document_id}/chunks", response_model=list[ChunkOut])
def get_document_chunks(document_id: str, db: Session = Depends(get_db)) -> list[ChunkOut]:
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    chunks = db.scalars(
        select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.chunk_index.asc())
    ).all()
    return [
        ChunkOut(
            id=c.id,
            document_id=c.document_id,
            document_title=doc.title,
            chunk_index=c.chunk_index,
            page_number=c.page_number,
            content=c.content,
            has_embedding=bool(c.embedding),
            created_at=c.created_at,
        )
        for c in chunks
    ]


@app.delete("/api/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, db: Session = Depends(get_db)) -> None:
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    db.delete(doc)
    db.commit()


@app.get("/api/chunks/{chunk_id}", response_model=ChunkOut)
def get_chunk(chunk_id: str, db: Session = Depends(get_db)) -> ChunkOut:
    chunk = db.get(Chunk, chunk_id)
    if chunk is None:
        raise HTTPException(status_code=404, detail="Chunk not found.")
    doc = db.get(Document, chunk.document_id)
    return ChunkOut(
        id=chunk.id,
        document_id=chunk.document_id,
        document_title=doc.title if doc else "Document",
        chunk_index=chunk.chunk_index,
        page_number=chunk.page_number,
        content=chunk.content,
        has_embedding=bool(chunk.embedding),
        created_at=chunk.created_at,
    )


@app.get("/api/messages", response_model=list[MessageOut])
def list_messages(
    notebook_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> list[MessageOut]:
    stmt = select(Message).order_by(Message.created_at.asc())
    if notebook_id:
        stmt = stmt.where(Message.notebook_id == notebook_id)
    msgs = db.scalars(stmt).all()
    return [MessageOut.model_validate(m) for m in msgs]


@app.delete("/api/messages", status_code=status.HTTP_204_NO_CONTENT)
def clear_messages(
    notebook_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> None:
    stmt = select(Message)
    if notebook_id:
        stmt = stmt.where(Message.notebook_id == notebook_id)
    for msg in db.scalars(stmt).all():
        db.delete(msg)
    db.commit()


@app.post("/api/ask", response_model=AskResponse)
def ask_question(
    payload: AskRequest,
    x_gemini_api_key: Optional[str] = Header(default=None, alias="X-Gemini-Api-Key"),
    db: Session = Depends(get_db),
) -> AskResponse:
    cleaned_notebook = (payload.notebook_id or "").strip() or None
    _ensure_notebook_exists(db, cleaned_notebook)

    doc_stmt = select(Document)
    if payload.document_ids:
        doc_stmt = doc_stmt.where(Document.id.in_(payload.document_ids))
    elif cleaned_notebook:
        doc_stmt = doc_stmt.where(Document.notebook_id == cleaned_notebook)

    scoped_docs = db.scalars(doc_stmt).all()
    if not scoped_docs:
        raise HTTPException(
            status_code=400,
            detail="No documents available in the current scope. Upload or select a document first.",
        )

    doc_title_map = {doc.id: doc.title for doc in scoped_docs}
    chunk_rows = db.scalars(
        select(Chunk).where(Chunk.document_id.in_(list(doc_title_map.keys())))
    ).all()

    chunk_dicts = [
        {
            "id": row.id,
            "document_id": row.document_id,
            "document_title": doc_title_map.get(row.document_id, "Document"),
            "page_number": row.page_number,
            "content": row.content,
            "tokens": row.tokens,
            "embedding": row.embedding,
        }
        for row in chunk_rows
    ]

    api_key = _resolve_api_key(x_gemini_api_key)
    query_vec = (
        embed_query(payload.question, api_key=api_key, model=settings.gemini_embedding_model)
        if api_key and any(c["embedding"] for c in chunk_dicts)
        else None
    )

    ranked, retrieval_method = rank_chunks(
        payload.question,
        chunk_dicts,
        query_embedding=query_vec,
        top_k=payload.top_k,
    )

    hist_stmt = select(Message).order_by(Message.created_at.desc()).limit(6)
    if cleaned_notebook:
        hist_stmt = hist_stmt.where(Message.notebook_id == cleaned_notebook)
    recent_msgs = list(reversed(db.scalars(hist_stmt).all()))
    history = [{"role": m.role, "content": m.content} for m in recent_msgs]

    if api_key:
        try:
            answer_text = generate_grounded_answer(
                question=payload.question,
                ranked_chunks=ranked,
                history=history,
                api_key=api_key,
                model=settings.gemini_model,
                lang=payload.lang,
            )
            mode = settings.gemini_model
        except Exception as exc:
            logger.warning("Gemini generation failed: %s", exc)
            raise HTTPException(
                status_code=400,
                detail=f"Gemini API request failed: {exc}",
            ) from exc
    else:
        answer_text = build_extractive_answer(payload.question, ranked, lang=payload.lang)
        mode = "extractive"

    citations = [
        {
            "index": item["index"],
            "chunk_id": item["chunk_id"],
            "document_id": item["document_id"],
            "document_title": item["document_title"],
            "page_number": item["page_number"],
            "score": item["score"],
            "excerpt": item["excerpt"],
            "retrieval_method": item["retrieval_method"],
        }
        for item in ranked
    ]

    user_msg = Message(
        notebook_id=cleaned_notebook,
        role="user",
        content=payload.question.strip(),
        mode=mode,
        citations=[],
    )
    assistant_msg = Message(
        notebook_id=cleaned_notebook,
        role="assistant",
        content=answer_text,
        mode=mode,
        citations=citations,
    )
    db.add(user_msg)
    db.add(assistant_msg)
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return AskResponse(
        user_message=MessageOut.model_validate(user_msg),
        assistant_message=MessageOut.model_validate(assistant_msg),
        retrieval_method=retrieval_method,
    )


def _resolve_frontend_dist() -> Path:
    """Resolve frontend build directory in both source and PyInstaller frozen modes."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return (Path(sys._MEIPASS) / "frontend_dist").resolve()
    return (Path(__file__).resolve().parents[2] / "frontend" / "dist").resolve()


# Optional SPA static hosting when running locally or as a standalone desktop executable.
_FRONTEND_DIST = _resolve_frontend_dist()
if _FRONTEND_DIST.is_dir():
    if (_FRONTEND_DIST / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=_FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="Not Found")
        if full_path:
            candidate = (_FRONTEND_DIST / full_path).resolve()
            if candidate.is_file() and candidate.is_relative_to(_FRONTEND_DIST):
                return FileResponse(candidate)
        return FileResponse(_FRONTEND_DIST / "index.html")
