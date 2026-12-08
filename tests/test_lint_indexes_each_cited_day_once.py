"""The lint indexes each cited day once, however its pages interleave the days.

Measured on the installed vault on 2026-12-08: the nightly's structural lint
resolved 1 926 distinct parts of days that grew after they were compiled, each
search rehashing the slices of up to 43 starts. It took 116 s on an idle machine
and outran its 300 s bound on every nightly from 2026-12-04. Indexing each day
once took it to 10 s with the same report.
"""

from __future__ import annotations

from pathlib import Path

from reliable_memory import sha256_bytes


def _entry(block: str, text: str) -> bytes:
    return f"## [{block}] event\n{text}\n".encode()


def _day(tmp_path: Path, day: str, block: str, quote: str) -> str:
    """A day compiled with one entry and grown by another since; cite the first."""
    compiled = _entry(block, quote)
    path = tmp_path / "knowledge" / "daily" / f"{day}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(compiled + _entry(f"{block}-later", "appended after the compile"))
    start = compiled.index(quote.encode())
    return (
        f"daily:{day} sha256:{sha256_bytes(compiled)} "
        f"block:{block} bytes:{start}-{start + len(quote)}"
    )


def _page(tmp_path: Path, name: str, *references: str) -> Path:
    path = tmp_path / "knowledge" / "notes" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = "".join(f"- `{reference}`\n" for reference in references)
    path.write_text(f"# {name}\n\n## Evidence\n{lines}", encoding="utf-8")
    return path


def test_interleaved_citations_index_each_day_once_and_keep_page_order(
    tmp_path: Path, monkeypatch
) -> None:
    import evidence_resolver
    import lint_memory

    first = _day(tmp_path, "2026-01-01", "a1", "what the first day said")
    second = _day(tmp_path, "2026-01-02", "b1", "what the second day said")
    broken_first = first.split(" sha256:")[0] + " sha256:" + "0" * 64 + " " + first.split(" ", 2)[2]
    broken_second = second.split(" sha256:")[0] + " sha256:" + "0" * 64 + " " + second.split(" ", 2)[2]
    pages = [
        _page(tmp_path, "alpha", first, broken_second),
        _page(tmp_path, "beta", second, broken_first),
        _page(tmp_path, "gamma", first, second),
    ]
    monkeypatch.setattr(lint_memory, "ROOT", tmp_path)
    monkeypatch.setattr(evidence_resolver, "_SLICE_INDEX", type(evidence_resolver._SLICE_INDEX)())
    monkeypatch.setattr(evidence_resolver, "_SLICE_INDEX_DAYS", 1)
    monkeypatch.setattr(evidence_resolver, "_PART_SLICE_MEMO", type(evidence_resolver._PART_SLICE_MEMO)())
    built: list[bytes] = []
    index_slices = evidence_resolver._index_slices

    def counted(content: bytes) -> dict[bytes, int]:
        built.append(content)
        return index_slices(content)

    monkeypatch.setattr(evidence_resolver, "_index_slices", counted)

    findings = lint_memory.check_evidence_references(pages)

    assert len(built) == 2
    assert [finding.split(":", 1)[0] for finding in findings] == [
        "knowledge/notes/alpha.md",
        "knowledge/notes/beta.md",
    ]
