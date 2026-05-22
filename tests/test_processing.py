from app.processing import chunk_text


def test_chunk_text_splits_into_chunks() -> None:
    text = " ".join(str(i) for i in range(500))
    chunks = chunk_text(text, chunk_size=100, overlap=20)

    assert len(chunks) > 1
    assert all(len(chunk.split()) <= 100 for chunk in chunks)


def test_chunk_text_preserves_text_order() -> None:
    text = "one two three four five six seven eight nine ten"
    chunks = chunk_text(text, chunk_size=4, overlap=2)

    assert chunks[0].startswith("one two three four")
    assert chunks[1].startswith("three four five six")
