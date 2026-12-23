"""Hybrid BM25 + Cosine Similarity RAG retrieval and grounded extractive fallback."""

from collections import Counter
import math
import re

from app.services.chunker import tokenize

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Compute cosine similarity mapped cleanly into [0, 1]."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, (dot / (norm_a * norm_b) + 1.0) / 2.0))


def bm25_scores(
    query_tokens: list[str],
    docs_tokens: list[list[str]],
    k1: float = 1.5,
    b: float = 0.75,
) -> list[float]:
    """Compute Okapi BM25 scores for each chunk."""
    num_docs = len(docs_tokens)
    if num_docs == 0 or not query_tokens:
        return [0.0] * num_docs

    doc_freqs: Counter[str] = Counter()
    doc_lens: list[int] = []
    term_freqs: list[Counter[str]] = []

    for tokens in docs_tokens:
        doc_lens.append(len(tokens))
        tf = Counter(tokens)
        term_freqs.append(tf)
        for term in tf:
            doc_freqs[term] += 1

    avgdl = sum(doc_lens) / num_docs if num_docs else 1.0
    if avgdl == 0.0:
        avgdl = 1.0

    scores: list[float] = []
    for tf, dl in zip(term_freqs, doc_lens):
        score = 0.0
        for q in query_tokens:
            freq = tf.get(q, 0)
            if freq == 0:
                continue
            df = doc_freqs.get(q, 0)
            idf = math.log((num_docs - df + 0.5) / (df + 0.5) + 1.0)
            denom = freq + k1 * (1.0 - b + b * (dl / avgdl))
            score += idf * ((freq * (k1 + 1.0)) / denom)
        scores.append(score)
    return scores


def make_excerpt(text: str, query_tokens: list[str], max_len: int = 260) -> str:
    """Extract the most relevant snippet centered around matching terms."""
    single_line = re.sub(r"\s+", " ", text).strip()
    if len(single_line) <= max_len:
        return single_line

    lower = single_line.lower()
    best_pos = 0
    for tok in query_tokens:
        idx = lower.find(tok)
        if idx != -1:
            best_pos = max(0, idx - 60)
            break

    snippet = single_line[best_pos : best_pos + max_len].strip()
    prefix = "..." if best_pos > 0 else ""
    suffix = "..." if best_pos + max_len < len(single_line) else ""
    return f"{prefix}{snippet}{suffix}"


def rank_chunks(
    query: str,
    chunks: list[dict],
    query_embedding: list[float] | None = None,
    top_k: int = 4,
) -> tuple[list[dict], str]:
    """Rank chunks with hybrid vector + BM25 scoring when embeddings are available."""
    if not chunks:
        return [], "bm25"

    query_tokens = tokenize(query)
    docs_tokens = [c.get("tokens") or tokenize(c["content"]) for c in chunks]
    raw_bm25 = bm25_scores(query_tokens, docs_tokens)
    max_bm25 = max(raw_bm25) if raw_bm25 else 0.0
    norm_bm25 = [s / max_bm25 if max_bm25 > 0 else 0.0 for s in raw_bm25]

    has_hybrid = bool(
        query_embedding
        and any(isinstance(c.get("embedding"), list) and len(c["embedding"]) == len(query_embedding) for c in chunks)
    )
    method = "hybrid" if has_hybrid else "bm25"

    scored: list[tuple[float, dict]] = []
    for chunk, b_norm in zip(chunks, norm_bm25):
        if has_hybrid and isinstance(chunk.get("embedding"), list) and len(chunk["embedding"]) == len(query_embedding):
            vec_score = cosine_similarity(query_embedding, chunk["embedding"])
            final_score = 0.7 * vec_score + 0.3 * b_norm
        else:
            final_score = b_norm
        scored.append((round(final_score, 4), chunk))

    scored.sort(key=lambda item: item[0], reverse=True)
    selected = scored[:top_k]

    # If lexical query had zero overlap (e.g. generic summary prompt), still surface first chunks.
    if not has_hybrid and max_bm25 == 0.0:
        selected = [(0.15, c) for c in chunks[:top_k]]

    ranked: list[dict] = []
    for idx, (score, chunk) in enumerate(selected, start=1):
        ranked.append(
            {
                "index": idx,
                "chunk_id": chunk["id"],
                "document_id": chunk["document_id"],
                "document_title": chunk["document_title"],
                "page_number": chunk["page_number"],
                "content": chunk["content"],
                "score": score,
                "excerpt": make_excerpt(chunk["content"], query_tokens),
                "retrieval_method": method,
            }
        )
    return ranked, method


def build_extractive_answer(
    question: str,
    ranked_chunks: list[dict],
    lang: str = "tr",
) -> str:
    """Produce a grounded extractive answer with inline [1] citations without an API key."""
    if not ranked_chunks:
        if lang == "tr":
            return (
                "Seçili belgelerde bu soruyu yanıtlayacak pasaj bulunamadı. "
                "Lütfen önce bir PDF veya ders notu yükleyip tekrar deneyin."
            )
        return (
            "No passages were found in the selected documents to answer this question. "
            "Please upload a PDF or lecture note and try again."
        )

    query_tokens = set(tokenize(question))
    candidate_sentences: list[tuple[float, int, str]] = []

    for item in ranked_chunks:
        parts = _SENTENCE_SPLIT_RE.split(item["content"])
        for sent in parts:
            cleaned = sent.strip()
            if len(cleaned) < 25:
                continue
            sent_tokens = set(tokenize(cleaned))
            overlap = len(query_tokens & sent_tokens)
            # Favor sentences with lexical overlap while keeping top-ranked context visible.
            score = overlap * 2.0 + item["score"]
            candidate_sentences.append((score, item["index"], cleaned))

    candidate_sentences.sort(key=lambda s: s[0], reverse=True)

    picked: list[tuple[int, str]] = []
    seen_norm: set[str] = set()
    for _, cite_idx, sent in candidate_sentences:
        norm = sent[:80].lower()
        if norm in seen_norm:
            continue
        seen_norm.add(norm)
        picked.append((cite_idx, sent))
        if len(picked) >= 4:
            break

    if not picked:
        picked = [(item["index"], item["excerpt"]) for item in ranked_chunks[:3]]

    bullets = "\n".join(f"- {sent} [{cite_idx}]" for cite_idx, sent in picked)
    if lang == "tr":
        return (
            "Kaynak belgelerden çıkarılan en ilgili bilgiler aşağıdadır:\n\n"
            f"{bullets}\n\n"
            "*(Çıkarımsal kaynak modu etkin — sentezlenmiş yanıtlar için Ayarlar menüsünden "
            "isteğe bağlı Gemini API anahtarı ekleyebilirsiniz.)*"
        )
    return (
        "Here are the most relevant grounded excerpts from your documents:\n\n"
        f"{bullets}\n\n"
        "*(Extractive citation mode active — add an optional Gemini API key in Settings "
        "for synthesized Gemini 4 answers.)*"
    )
