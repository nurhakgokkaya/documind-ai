"""Document extraction, Turkish/English tokenization, and overlapping chunking."""

from io import BytesIO
import re

from pypdf import PdfReader

_TR_LOWER_MAP = str.maketrans({"İ": "i", "I": "ı"})

_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

_STOPWORDS = frozenset(
    {
        # English
        "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "this", "that", "these",
        "those", "it", "its", "into", "about", "what", "which", "who", "when", "where",
        "why", "how", "can", "could", "would", "should", "will", "not", "no", "also",
        "such", "than", "then", "their", "there", "they", "we", "you", "your", "our",
        "more", "most", "some", "any", "all", "each", "both", "very", "just", "over",
        # Turkish
        "ve", "veya", "ile", "bir", "bu", "şu", "o", "da", "de", "mi", "mı", "mu", "mü",
        "için", "gibi", "kadar", "olarak", "daha", "en", "çok", "az", "her", "hiç",
        "ama", "fakat", "ancak", "çünkü", "hem", "ne", "ya", "ise", "ki", "göre",
        "sonra", "önce", "üzere", "var", "yok", "olan", "olur", "olup", "etti", "eden",
        "bunun", "şunun", "onun", "biz", "siz", "ben", "sen", "hangi", "nasıl", "neden",
        "nedir", "neler", "nelerdir", "kısaca", "hakkında", "üzerine", "tarafından",
    }
)


def tr_lower(text: str) -> str:
    """Lowercase text with Turkish dotted/dotless I preservation."""
    return text.translate(_TR_LOWER_MAP).lower()


def tokenize(text: str, max_tokens: int = 250) -> list[str]:
    """Extract normalized alphanumeric tokens preserving Turkish characters."""
    lowered = tr_lower(text)
    tokens: list[str] = []
    for match in _WORD_RE.finditer(lowered):
        tok = match.group(0)
        if len(tok) < 2 or tok in _STOPWORDS:
            continue
        tokens.append(tok)
        if len(tokens) >= max_tokens:
            break
    return tokens


def clean_text(text: str) -> str:
    """Normalize excessive whitespace while keeping paragraph breaks."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"[ \t]+", " ", normalized)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized.strip()


def extract_pages_from_pdf(data: bytes) -> list[tuple[int, str]]:
    """Extract non-empty (page_number, text) tuples from PDF bytes."""
    reader = PdfReader(BytesIO(data))
    pages: list[tuple[int, str]] = []
    for idx, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        cleaned = clean_text(raw)
        if cleaned:
            pages.append((idx, cleaned))
    return pages


def extract_pages_from_text(text: str) -> list[tuple[int, str]]:
    """Split plain text or Markdown into logical page sections."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if "\f" in normalized:
        raw_parts = normalized.split("\f")
    else:
        raw_parts = re.split(r"\n(?=---+\s*\n)|(?=\n#{1,2}\s+)", normalized)

    pages: list[tuple[int, str]] = []
    page_num = 1
    for part in raw_parts:
        cleaned = clean_text(re.sub(r"^---+\s*\n?", "", part.strip()))
        if not cleaned:
            continue
        pages.append((page_num, cleaned))
        page_num += 1

    if not pages:
        cleaned = clean_text(normalized)
        if cleaned:
            pages.append((1, cleaned))
    return pages


def chunk_pages(
    pages: list[tuple[int, str]],
    max_chars: int = 850,
    overlap: int = 140,
    max_chunks: int = 60,
) -> list[dict]:
    """Split extracted pages into overlapping semantic chunks."""
    chunks: list[dict] = []
    chunk_index = 0

    for page_number, page_text in pages:
        if not page_text:
            continue
        paragraphs = [p.strip() for p in page_text.split("\n\n") if p.strip()]
        buffer = ""

        def _flush(text_block: str) -> None:
            nonlocal chunk_index
            content = text_block.strip()
            if not content or len(chunks) >= max_chunks:
                return
            chunks.append(
                {
                    "chunk_index": chunk_index,
                    "page_number": page_number,
                    "content": content,
                    "tokens": tokenize(content),
                }
            )
            chunk_index += 1

        for para in paragraphs:
            if len(chunks) >= max_chunks:
                break
            if len(para) > max_chars:
                if buffer:
                    _flush(buffer)
                    buffer = ""
                start = 0
                step = max(max_chars - overlap, 200)
                while start < len(para) and len(chunks) < max_chunks:
                    piece = para[start : start + max_chars].strip()
                    if start + max_chars < len(para):
                        last_space = piece.rfind(" ")
                        if last_space > int(max_chars * 0.65):
                            piece = piece[:last_space].strip()
                    _flush(piece)
                    if start + max_chars >= len(para):
                        break
                    start += step
                continue

            candidate = f"{buffer}\n\n{para}" if buffer else para
            if len(candidate) <= max_chars:
                buffer = candidate
            else:
                _flush(buffer)
                tail = buffer[-overlap:].strip() if overlap > 0 and len(buffer) > overlap else ""
                if tail:
                    space_idx = tail.find(" ")
                    if 0 <= space_idx < len(tail) - 10:
                        tail = tail[space_idx + 1 :]
                buffer = f"{tail}\n\n{para}".strip() if tail and len(tail) + len(para) + 2 <= max_chars else para

        if buffer and len(chunks) < max_chunks:
            _flush(buffer)

        if len(chunks) >= max_chunks:
            break

    return chunks


def build_summary(text: str, limit: int = 280) -> str:
    """Create a concise single-line preview summary from document text."""
    single_line = re.sub(r"\s+", " ", text).strip()
    if len(single_line) <= limit:
        return single_line
    truncated = single_line[:limit]
    last_space = truncated.rfind(" ")
    if last_space > int(limit * 0.7):
        truncated = truncated[:last_space]
    return f"{truncated.rstrip('.,;: ')}..."
