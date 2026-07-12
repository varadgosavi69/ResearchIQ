from dataclasses import dataclass, field

from services.formatting import build_context, build_citations, format_history
from models.schemas import HistoryMessage


@dataclass
class FakeDoc:
    page_content: str
    metadata: dict = field(default_factory=dict)


def test_build_context_tags_each_chunk_with_source_and_page():
    docs = [
        FakeDoc("Neural nets learn features.", {"source": "paper.pdf", "page": 3}),
        FakeDoc("Attention is all you need.", {"source": "paper.pdf", "page": 7}),
    ]
    ctx = build_context(docs)
    assert "[Source: paper.pdf, Page: 3]" in ctx
    assert "[Source: paper.pdf, Page: 7]" in ctx
    assert "\n\n---\n\n" in ctx  # chunks are separated


def test_build_context_falls_back_for_missing_metadata():
    ctx = build_context([FakeDoc("orphan chunk", {})])
    assert "[Source: Unknown, Page: N/A]" in ctx


def test_build_citations_truncates_long_excerpts():
    long = "x" * 400
    [cite] = build_citations([FakeDoc(long, {"source": "a.pdf", "page": 1})])
    assert cite.document == "a.pdf"
    assert cite.page == 1
    assert cite.excerpt.endswith("...")
    assert len(cite.excerpt) == 253  # 250 chars + "..."


def test_build_citations_keeps_short_excerpts_intact():
    [cite] = build_citations([FakeDoc("short", {"source": "a.txt"})])
    assert cite.excerpt == "short"
    assert cite.page is None


def test_format_history_empty_is_blank():
    assert format_history([]) == ""


def test_format_history_labels_roles_and_keeps_last_six():
    history = [HistoryMessage(role="user" if i % 2 == 0 else "assistant", content=f"m{i}") for i in range(10)]
    rendered = format_history(history)
    assert rendered.startswith("Previous conversation:\n")
    assert "m0" not in rendered  # trimmed to the last 6
    assert "m9" in rendered
    assert "User: m8" in rendered
    assert "Assistant: m9" in rendered
