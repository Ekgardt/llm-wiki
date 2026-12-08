"""A compiled note's `## Evidence` and `## Related` lists are not retrieval chunks.

They name sources and neighbours; they are not what a question is about. On the
installed vault (2026-12-08) the Evidence lists were half the indexed bytes of the
notes, and a Related list won queries on the words of the slugs it lists. The
completion step reads them from the page file (`retrieval._page_reference_lists`).
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import corpus_snapshot  # noqa: E402

REFERENCE = f"daily:2026-12-01 sha256:{'a' * 64} block:10:00:00 bytes:0-5"
NOTE = (
    "---\ntype: decision\n---\n# A decision\n\nOne-sentence summary: we chose a thing.\n\n"
    "## Decision\nWe chose the thing because it was cheaper.\n\n"
    f"## Evidence\n- `{REFERENCE}` — the user chose the thing\n\n"
    "## Related\n- [[another-decision]]\n\n"
    "### Evidence\nA level-three heading of that name is the author's own prose.\n"
)


def _headings(path: str, text: str) -> list[tuple[str, ...]]:
    content = text.encode("utf-8")
    chunks = corpus_snapshot.canonical_retrieval_chunks(
        source_id=f"source:{path}",
        source_path=path,
        source_sha256=hashlib.sha256(content).hexdigest(),
        content=content,
    )
    return [chunk.heading_ancestry[-1] for chunk in chunks]


def test_a_compiled_note_keeps_its_prose_and_drops_its_reference_lists() -> None:
    headings = _headings("knowledge/notes/a-decision.md", NOTE)

    assert "Decision" in headings
    assert headings.count("Evidence") == 1  # the level-three one
    assert "Related" not in headings


def test_any_other_page_keeps_a_section_of_that_name() -> None:
    headings = _headings("docs/a-decision.md", NOTE)

    assert headings.count("Evidence") == 2
    assert "Related" in headings


def test_the_reference_lists_are_still_readable_from_the_page() -> None:
    text = corpus_snapshot.reference_sections_text(NOTE.encode("utf-8"))

    assert REFERENCE in text
    assert "[[another-decision]]" in text
    assert "cheaper" not in text
    assert "author's own prose" not in text
