from app.services.chunker import build_summary, chunk_pages, extract_pages_from_text, tokenize
from app.services.rag import build_extractive_answer, cosine_similarity, rank_chunks


def test_turkish_tokenization_and_stopwords():
    tokens = tokenize("Büyük İŞLEM sistemleri ve RAG mimarisi nedir?")
    assert "işlem" in tokens
    assert "rag" in tokens
    assert "ve" not in tokens
    assert "nedir" not in tokens


def test_chunk_pages_creates_overlapping_chunks():
    long_para = " ".join([f"Sentence {i} explains RAG chunking and indexing." for i in range(60)])
    pages = [(1, long_para)]
    chunks = chunk_pages(pages, max_chars=400, overlap=80)
    assert len(chunks) >= 3
    assert chunks[0]["page_number"] == 1
    assert chunks[0]["chunk_index"] == 0
    assert chunks[1]["chunk_index"] == 1
    assert len(chunks[0]["tokens"]) > 0


def test_extract_pages_from_markdown_sections():
    md = "# Section One\nFirst content.\n\n# Section Two\nSecond content."
    pages = extract_pages_from_text(md)
    assert len(pages) == 2
    assert pages[0][0] == 1
    assert "First content" in pages[0][1]
    assert pages[1][0] == 2


def test_build_summary_truncates_cleanly():
    summary = build_summary("word " * 100, limit=80)
    assert len(summary) <= 84
    assert summary.endswith("...")


def test_cosine_similarity_bounds():
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) > 0.99
    assert cosine_similarity([1.0, 0.0], [-1.0, 0.0]) < 0.01
    assert cosine_similarity([], [1.0]) == 0.0


def test_rank_chunks_bm25_and_extractive_answer():
    chunks = [
        {
            "id": "c1",
            "document_id": "d1",
            "document_title": "Database Notes",
            "page_number": 1,
            "content": "PostgreSQL provides ACID transactions and JSONB indexing for reliable storage.",
            "tokens": tokenize("PostgreSQL provides ACID transactions and JSONB indexing for reliable storage."),
            "embedding": None,
        },
        {
            "id": "c2",
            "document_id": "d1",
            "document_title": "Database Notes",
            "page_number": 2,
            "content": "Hybrid retrieval combines BM25 keyword search with dense vector similarity.",
            "tokens": tokenize("Hybrid retrieval combines BM25 keyword search with dense vector similarity."),
            "embedding": None,
        },
    ]
    ranked, method = rank_chunks("How does PostgreSQL ACID work?", chunks, top_k=2)
    assert method == "bm25"
    assert ranked[0]["chunk_id"] == "c1"
    assert ranked[0]["score"] > ranked[1]["score"]

    answer = build_extractive_answer("PostgreSQL ACID", ranked, lang="en")
    assert "[1]" in answer
    assert "ACID" in answer


def test_rank_chunks_hybrid_with_embeddings():
    chunks = [
        {
            "id": "c1",
            "document_id": "d1",
            "document_title": "AI Notes",
            "page_number": 1,
            "content": "Semantic embeddings capture meaning across synonyms.",
            "tokens": tokenize("Semantic embeddings capture meaning across synonyms."),
            "embedding": [0.9, 0.1, 0.0],
        },
        {
            "id": "c2",
            "document_id": "d1",
            "document_title": "AI Notes",
            "page_number": 2,
            "content": "Relational normalization removes update anomalies.",
            "tokens": tokenize("Relational normalization removes update anomalies."),
            "embedding": [0.0, 0.1, 0.9],
        },
    ]
    ranked, method = rank_chunks("meaning similarity", chunks, query_embedding=[0.95, 0.05, 0.0], top_k=2)
    assert method == "hybrid"
    assert ranked[0]["chunk_id"] == "c1"
