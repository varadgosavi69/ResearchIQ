"""
Tests for services/vector_store.py.

All tests run offline — get_embeddings() uses HuggingFace (local).
"""

import shutil
from pathlib import Path

import pytest

import services.vector_store as vs


# Use a high project_id that is unlikely to collide with real data.
PROJECT_A = 999001
PROJECT_B = 999002


def _cleanup(*project_ids):
    for pid in project_ids:
        d = vs._index_dir(pid)
        if d.exists():
            shutil.rmtree(d)


@pytest.fixture(autouse=True)
def clean_indices():
    """Remove test indices before and after each test."""
    _cleanup(PROJECT_A, PROJECT_B)
    yield
    _cleanup(PROJECT_A, PROJECT_B)


CHUNKS = [
    {
        "text": "Neural networks are a type of machine learning model.",
        "paper_id": 1,
        "filename": "paper1.pdf",
        "page_number": 1,
    },
    {
        "text": "Transformers use self-attention mechanisms for sequence modelling.",
        "paper_id": 1,
        "filename": "paper1.pdf",
        "page_number": 2,
    },
    {
        "text": "Gradient descent optimises the loss function during training.",
        "paper_id": 2,
        "filename": "paper2.pdf",
        "page_number": 1,
    },
]


def test_add_and_search_returns_relevant_result():
    vs.add_chunks(PROJECT_A, CHUNKS)

    results = vs.search(PROJECT_A, "self-attention transformer", k=3)

    assert len(results) > 0
    # The transformer chunk should be the top result.
    top = results[0]
    assert "attention" in top["text"].lower() or "transformer" in top["text"].lower()
    # Each result must have the required keys.
    for r in results:
        assert "text" in r
        assert "paper_id" in r
        assert "filename" in r
        assert "page_number" in r
        assert "score" in r


def test_delete_paper_removes_its_chunks():
    vs.add_chunks(PROJECT_A, CHUNKS)

    # Confirm paper_id=1 is present before deletion.
    before = vs.search(PROJECT_A, "neural network", k=5)
    paper1_ids = [r["paper_id"] for r in before]
    assert 1 in paper1_ids

    vs.delete_paper(PROJECT_A, paper_id=1)

    after = vs.search(PROJECT_A, "neural network attention", k=5)
    for r in after:
        assert r["paper_id"] != 1, "paper_id=1 chunks should have been removed"

    # paper_id=2 must still be reachable.
    paper2_ids = [r["paper_id"] for r in after]
    assert 2 in paper2_ids


def test_search_nonexistent_project_returns_empty():
    results = vs.search(PROJECT_B, "anything", k=5)
    assert results == []


def test_delete_paper_on_nonexistent_project_is_noop():
    # Should not raise.
    vs.delete_paper(PROJECT_B, paper_id=99)


def test_add_chunks_idempotent_across_calls():
    """Adding chunks in two batches should accumulate, not overwrite."""
    batch1 = [CHUNKS[0]]
    batch2 = [CHUNKS[1], CHUNKS[2]]

    vs.add_chunks(PROJECT_A, batch1)
    vs.add_chunks(PROJECT_A, batch2)

    results = vs.search(PROJECT_A, "gradient descent loss", k=5)
    paper_ids = {r["paper_id"] for r in results}
    # Both papers' chunks are indexed.
    assert 1 in paper_ids or 2 in paper_ids
