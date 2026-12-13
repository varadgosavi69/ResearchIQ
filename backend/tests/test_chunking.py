from services.chunking_service import chunk_page


def test_long_text_produces_multiple_chunks_with_overlap():
    # 600 words: with chunk_size=500 and overlap=50 we expect 2 chunks
    words = [f"word{i}" for i in range(600)]
    text = " ".join(words)
    chunks = chunk_page(text, paper_id=1, filename="doc.pdf", page_number=3,
                        chunk_size=500, overlap=50)

    assert len(chunks) == 2

    # First chunk covers words 0-499
    first_words = chunks[0]["text"].split()
    assert first_words[0] == "word0"
    assert first_words[-1] == "word499"
    assert len(first_words) == 500

    # Second chunk starts at word 450 (500 - 50 overlap)
    second_words = chunks[1]["text"].split()
    assert second_words[0] == "word450"
    assert second_words[-1] == "word599"
    assert len(second_words) == 150


def test_empty_string_returns_empty_list():
    assert chunk_page("", paper_id=1, filename="a.pdf", page_number=1) == []
    assert chunk_page("   ", paper_id=1, filename="a.pdf", page_number=1) == []


def test_metadata_preserved_on_each_chunk():
    words = [f"w{i}" for i in range(600)]
    text = " ".join(words)
    chunks = chunk_page(text, paper_id=42, filename="paper.pdf", page_number=7,
                        chunk_size=500, overlap=50)

    for chunk in chunks:
        assert chunk["paper_id"] == 42
        assert chunk["filename"] == "paper.pdf"
        assert chunk["page_number"] == 7
        assert "text" in chunk
        assert len(chunk["text"]) > 0
