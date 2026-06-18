import re
import tiktoken

ENC = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(ENC.encode(text))

def split_by_headers(md: str):
    """Split markdown into sections, keeping the breadcrumb trail of headers."""
    sections, stack, buf = [], [], []

    def flush():
        text = "\n".join(buf).strip()
        if text:
            breadcrumb = " > ".join(h for _, h in stack)
            sections.append({"breadcrumb": breadcrumb, "text": text})

    for line in md.split("\n"):
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush(); buf.clear()
            level, title = len(m.group(1)), m.group(2).strip()
            # Drop headers of equal or deeper level, then push the current one
            stack[:] = [(lv, h) for lv, h in stack if lv < level]
            stack.append((level, title))
        else:
            buf.append(line)
    flush()
    return sections

def _make_chunk(breadcrumb: str, text: str):
    # Prefix the breadcrumb so each chunk is self-contained
    content = f"[{breadcrumb}]\n{text}" if breadcrumb else text
    return {"breadcrumb": breadcrumb, "content": content, "tokens": count_tokens(content)}

def chunk_markdown(md: str, max_tokens: int = 600, overlap: int = 100):
    """Sections that are too long get re-split by token count with overlap."""
    chunks = []
    for sec in split_by_headers(md):
        toks = ENC.encode(sec["text"])
        if len(toks) <= max_tokens:
            chunks.append(_make_chunk(sec["breadcrumb"], sec["text"]))
        else:
            start = 0
            while start < len(toks):
                piece = ENC.decode(toks[start:start + max_tokens])
                chunks.append(_make_chunk(sec["breadcrumb"], piece))
                start += max_tokens - overlap  # keep overlap to preserve context at the seam
    return chunks