"""Google Gemini 4 Interactions API & Embeddings integration via google-genai SDK."""

import logging

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

_SYSTEM_INSTRUCTION_TR = (
    "Sen DocuMind AI adlı akademik ve kurumsal doküman asistanısın. "
    "Soruları YALNIZCA sana verilen numaralı kaynak pasajlarına ([1], [2], ...) dayanarak yanıtla. "
    "Her önemli bilginin sonuna ilgili kaynak numarasını [1] biçiminde ekle. "
    "Kaynaklarda bulunmayan bilgileri uydurma; yetersizse bunu açıkça belirt. "
    "Yanıtını net, düzenli ve kullanıcının diliyle (Türkçe) yaz."
)

_SYSTEM_INSTRUCTION_EN = (
    "You are DocuMind AI, an academic and enterprise document research assistant. "
    "Answer questions STRICTLY using the provided numbered source passages ([1], [2], ...). "
    "Cite sources inline immediately after supported claims using [1] notation. "
    "Do not fabricate facts outside the provided passages; if the sources do not contain "
    "enough information, clearly state that limitation. Write a clear, concise answer in English."
)


def embed_texts(
    texts: list[str],
    api_key: str | None,
    model: str = "gemini-embedding-001",
    batch_size: int = 24,
) -> list[list[float]] | None:
    """Compute embeddings for document chunks using Gemini Embeddings API.

    Returns None when no API key is configured or if embedding fails,
    allowing graceful fallback to BM25 lexical retrieval.
    """
    if not api_key or not texts:
        return None
    try:
        client = genai.Client(api_key=api_key)
        vectors: list[list[float]] = []
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            response = client.models.embed_content(
                model=model,
                contents=batch,
                config=types.EmbedContentConfig(output_dimensionality=768),
            )
            for emb in response.embeddings or []:
                vectors.append([float(v) for v in emb.values])
        if len(vectors) != len(texts):
            logger.warning("Embedding count mismatch: expected %d, got %d", len(texts), len(vectors))
            return None
        return vectors
    except Exception as exc:
        logger.warning("Gemini embeddings unavailable, falling back to BM25: %s", exc)
        return None


def embed_query(
    query: str,
    api_key: str | None,
    model: str = "gemini-embedding-001",
) -> list[float] | None:
    """Embed a single user question for hybrid vector retrieval."""
    result = embed_texts([query], api_key=api_key, model=model, batch_size=1)
    return result[0] if result else None


def generate_grounded_answer(
    question: str,
    ranked_chunks: list[dict],
    history: list[dict],
    api_key: str,
    model: str = "gemini-4-hydrogen",
    lang: str = "tr",
) -> str:
    """Generate a source-cited answer using Gemini 4 Interactions API."""
    client = genai.Client(api_key=api_key)

    sources_block = "\n\n".join(
        f"[{item['index']}] {item['document_title']} (Page {item['page_number']}):\n{item['content']}"
        for item in ranked_chunks
    )

    history_lines: list[str] = []
    for msg in history[-6:]:
        role_label = "User" if msg["role"] == "user" else "Assistant"
        history_lines.append(f"{role_label}: {msg['content'][:500]}")
    history_block = "\n".join(history_lines)

    if lang == "tr":
        prompt_parts = [f"KAYNAK PASAJLAR:\n{sources_block}"]
        if history_block:
            prompt_parts.append(f"ÖNCEKİ SOHBET BAĞLAMI:\n{history_block}")
        prompt_parts.append(f"KULLANICI SORUSU:\n{question}")
        system_instruction = _SYSTEM_INSTRUCTION_TR
    else:
        prompt_parts = [f"SOURCE PASSAGES:\n{sources_block}"]
        if history_block:
            prompt_parts.append(f"RECENT CONVERSATION:\n{history_block}")
        prompt_parts.append(f"USER QUESTION:\n{question}")
        system_instruction = _SYSTEM_INSTRUCTION_EN

    interaction = client.interactions.create(
        model=model,
        system_instruction=system_instruction,
        input="\n\n---\n\n".join(prompt_parts),
        store=False,
    )
    return (interaction.output_text or "").strip()
