import os
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

_TMP_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TMP_DB.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DB.name}"

from app.database import Base, engine, init_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    init_db()
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def _make_minimal_pdf(text: str) -> bytes:
    """Build a valid single-page PDF containing plain ASCII text for upload testing."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >> endobj\n",
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        f"5 0 obj << /Length {len(stream)} >> stream\n".encode("latin-1") + stream + b"\nendstream endobj\n",
    ]
    buf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(buf))
        buf.extend(obj)
    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    buf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.extend(
        f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return bytes(buf)


def test_health_and_samples(client: TestClient):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["model"] == "gemini-4-hydrogen"

    samples = client.get("/api/samples")
    assert samples.status_code == 200
    assert len(samples.json()) == 2


def test_notebook_and_document_lifecycle(client: TestClient):
    nb_resp = client.post(
        "/api/notebooks",
        json={"title": "Yönetim Bilişim Sistemleri", "description": "Ders notları", "color": "#0F766E"},
    )
    assert nb_resp.status_code == 201
    nb_id = nb_resp.json()["id"]

    sample_resp = client.post(
        "/api/documents/sample",
        json={"sample_id": "ai-rag-notes-tr", "notebook_id": nb_id},
    )
    assert sample_resp.status_code == 201
    doc = sample_resp.json()
    assert doc["chunk_count"] >= 3
    assert doc["notebook_id"] == nb_id

    notebooks = client.get("/api/notebooks").json()
    assert notebooks[0]["document_count"] == 1

    chunks = client.get(f"/api/documents/{doc['id']}/chunks").json()
    assert len(chunks) == doc["chunk_count"]

    chunk_detail = client.get(f"/api/chunks/{chunks[0]['id']}")
    assert chunk_detail.status_code == 200
    assert chunk_detail.json()["document_title"] == doc["title"]

    ask_resp = client.post(
        "/api/ask",
        json={"question": "Hibrit arama neden önemlidir?", "notebook_id": nb_id, "lang": "tr"},
    )
    assert ask_resp.status_code == 200
    body = ask_resp.json()
    assert body["assistant_message"]["mode"] == "extractive"
    assert len(body["assistant_message"]["citations"]) >= 1
    assert "[1]" in body["assistant_message"]["content"]

    messages = client.get(f"/api/messages?notebook_id={nb_id}").json()
    assert len(messages) == 2

    clear_resp = client.delete(f"/api/messages?notebook_id={nb_id}")
    assert clear_resp.status_code == 204
    assert client.get(f"/api/messages?notebook_id={nb_id}").json() == []

    del_doc = client.delete(f"/api/documents/{doc['id']}")
    assert del_doc.status_code == 204
    assert client.get(f"/api/chunks/{chunks[0]['id']}").status_code == 404


def test_pdf_upload_and_mocked_gemini_answer(client: TestClient):
    pdf_bytes = _make_minimal_pdf("Enterprise RAG architecture improves answer grounding with citations.")
    upload_resp = client.post(
        "/api/documents/upload",
        files={"file": ("rag_overview.pdf", pdf_bytes, "application/pdf")},
        data={"title": "RAG Overview PDF"},
    )
    assert upload_resp.status_code == 201
    doc_id = upload_resp.json()["id"]

    with patch("app.main.generate_grounded_answer", return_value="RAG grounds answers with citations [1].") as mock_gen:
        ask_resp = client.post(
            "/api/ask",
            json={"question": "How does RAG improve answers?", "document_ids": [doc_id], "lang": "en"},
            headers={"X-Gemini-Api-Key": "test-session-key"},
        )
        assert ask_resp.status_code == 200
        data = ask_resp.json()
        assert data["assistant_message"]["mode"] == "gemini-4-hydrogen"
        assert data["assistant_message"]["content"] == "RAG grounds answers with citations [1]."
        mock_gen.assert_called_once()
