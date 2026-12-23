"""Sentence-aware chunking with overlap. Keeps page + section metadata."""
import re

SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")
HEAD = re.compile(r"^(\d{1,2}\.\d(?:\.\d)?)\s+([A-Za-z].{2,80})$")


def chunk_pages(pages, target_words=140, overlap_words=30):
    chunks, section = [], "Introduction"
    buf, fresh = [], 0  # buf: (sentence, page); fresh: sentences not yet saved

    def size(items):
        return sum(len(s.split()) for s, _ in items)

    def flush():
        nonlocal buf, fresh
        if fresh and size(buf) >= 15:
            chunks.append({"id": f"c{len(chunks):03d}", "text": " ".join(s for s, _ in buf),
                           "pages": sorted({p for _, p in buf}), "section": section})
        tail = []
        for item in reversed(buf):  # carry about overlap_words forward
            if size(tail + [item]) > overlap_words * 2:
                break
            tail.insert(0, item)
            if size(tail) >= overlap_words:
                break
        buf, fresh = tail, 0

    def add(text, page):
        nonlocal fresh
        for s in SENT.split(text):
            words = s.split()
            # very long "sentences" (lists, formulas) are hard-split by words
            for i in range(0, len(words), target_words):
                buf.append((" ".join(words[i:i + target_words]), page))
                fresh += 1
                if size(buf) >= target_words:
                    flush()

    for p in pages:
        para = []
        for line in p["text"].split("\n"):
            if HEAD.match(line):
                add(" ".join(para), p["page"])
                flush()
                para, buf, section = [], [], line
            else:
                para.append(line)
        add(" ".join(para), p["page"])
    flush()
    return chunks
