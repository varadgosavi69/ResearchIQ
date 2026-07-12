import pytest
from pydantic import ValidationError

from models.schemas import QueryRequest


def test_defaults():
    q = QueryRequest(question="What is RAG?")
    assert q.top_k == 5
    assert q.history == []


def test_rejects_empty_question():
    with pytest.raises(ValidationError):
        QueryRequest(question="")


def test_rejects_overlong_question():
    with pytest.raises(ValidationError):
        QueryRequest(question="x" * 2001)


def test_top_k_is_bounded():
    with pytest.raises(ValidationError):
        QueryRequest(question="q", top_k=0)
    with pytest.raises(ValidationError):
        QueryRequest(question="q", top_k=21)


def test_history_length_capped():
    with pytest.raises(ValidationError):
        QueryRequest(
            question="q",
            history=[{"role": "user", "content": "x"} for _ in range(51)],
        )
