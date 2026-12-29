from config import CHUNK_SIZE, CHUNK_OVERLAP


def split_text(text):
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    step = max(1, CHUNK_SIZE - CHUNK_OVERLAP)
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start += step
    return chunks


def create_chunks(documents):
    result = []
    for document in documents:
        for index, chunk in enumerate(split_text(document["text"])):
            result.append({
                "text": chunk,
                "source": document["source"],
                "chunk_id": index,
            })
    return result
