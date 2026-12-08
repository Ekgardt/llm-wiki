"""Keep the session itself, not only what a classifier thought of it.

Measured on this vault's own sessions, the classifier answered "nothing worth
keeping" 39 times out of 40. The fix is not a better classifier: a 2026 ablation
that varied only the stored representation found verbatim conversation beating
extracted artifacts by 15.9 points on LoCoMo and 22.0 on LongMemEval-S, because
extraction commits to relevance before the question exists. So every captured
session now leaves a redacted, searchable copy of itself, and the classifier
decides only whether the session also deserves a compiled page.

The record keeps the conversation and drops the tool traffic to one line per
call — the studied setting is dialogue, and tool output is exactly the noise that
drowns the signal.

See knowledge/notes/session-evidence-retention-decision.md.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path

SESSION_EVIDENCE_DIR = "knowledge/raw/sessions"
MAX_EVIDENCE_BYTES = 512 * 1024
MAX_TOOL_LINE_CHARS = 200
TRUNCATION_NOTE = "\n\n_(record truncated at the size limit)_\n"
# No dots: a session id needs none, and a name that cannot contain `..` is one
# less thing to reason about when it becomes a path.
_SAFE_NAME = re.compile(r"[^A-Za-z0-9_-]+")
_TOOL_INPUT_FIELDS = ("command", "file_path", "path", "pattern", "query", "url")
# Every record is redacted where it is written, one line per header value; the body is
# cut to the bound plus this much first, so a secret at the final cut was whole when
# it was redacted. See `docs/research/2026-09-14-every-session-record-is-redacted.md`.
REDACTION_SLACK_CHARS = 64 * 1024
_LINE_BREAKING = re.compile(r"[\x00-\x1f\x7f\u0085\u2028\u2029]+")


_NAME_LIMIT = 64
_NAME_DIGEST_CHARS = 12


def _safe_component(value: str, fallback: str) -> str:
    cleaned = _SAFE_NAME.sub("-", str(value or "")).strip("-")
    return cleaned[:_NAME_LIMIT] or fallback


def _session_component(session_id: str, document: bytes) -> str:
    """The session's own id when it is a safe name, else a name that cannot collide.

    Replacing characters, cutting at 64 or falling back for a missing id maps
    many sessions to one name, and the write replaces the file: the second
    session's record took the first one's place. Such a name carries a digest
    of the raw id (of the record itself when there is no id); an id that is
    already safe keeps its name (research
    2026-09-11-the-seven-questions-the-audits-left-open.md, memory Q3).
    """
    safe = _safe_component(session_id, "")
    if safe and safe == session_id:
        return safe
    source = session_id.encode("utf-8") if session_id else document
    digest = hashlib.sha256(source).hexdigest()[:_NAME_DIGEST_CHARS]
    stem = (safe or "unknown-session")[: _NAME_LIMIT - _NAME_DIGEST_CHARS - 1]
    return f"{stem}-{digest}"


def evidence_relative_path(day: str, session_id: str, document: bytes = b"") -> str:
    """`knowledge/raw/sessions/<day>/<session>.md`, always inside the vault."""
    return (
        f"{SESSION_EVIDENCE_DIR}/{_safe_component(day, 'undated')}"
        f"/{_session_component(str(session_id or ''), document)}.md"
    )


def _blocks_of(content: object) -> list[object]:
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    if isinstance(content, list):
        return content
    return []


def _content_blocks(message: object) -> list[object]:
    if not isinstance(message, Mapping):
        return []
    return _blocks_of(message.get("content"))


def _tool_target(block: Mapping[str, object]) -> str:
    payload = block.get("input")
    if not isinstance(payload, Mapping):
        return ""
    for field in _TOOL_INPUT_FIELDS:
        value = payload.get(field)
        if isinstance(value, str) and value:
            return value
    return ""


def _tool_line(block: Mapping[str, object]) -> str:
    name = str(block.get("name") or "tool")
    target = " ".join(_tool_target(block).split())[:MAX_TOOL_LINE_CHARS]
    if not target:
        return f"- tool `{name}`"
    return f"- tool `{name}`: {target}"


def _text_of(block: Mapping[str, object]) -> str:
    value = block.get("text")
    if not isinstance(value, str):
        return ""
    return value.strip()


def _rendered_text(block: Mapping[str, object], role: str) -> str | None:
    text = _text_of(block)
    if not text:
        return None
    return f"**{role}:** {text}"


def _rendered_kind(block: Mapping[str, object], role: str) -> str | None:
    kind = str(block.get("type") or "")
    if kind == "tool_use":
        return _tool_line(block)
    if kind == "text":
        return _rendered_text(block, role)
    return None


def _rendered_block(block: object, role: str) -> str | None:
    """One line for a tool call, the text itself for a turn, nothing for output."""
    if not isinstance(block, Mapping):
        return None
    return _rendered_kind(block, role)


def _entry_role(entry: Mapping[str, object]) -> str:
    role = entry.get("type")
    if role in {"user", "assistant"}:
        return str(role)
    return ""


_ANTIGRAVITY_ROLES = {"USER_INPUT": "user", "PLANNER_RESPONSE": "assistant"}
_ANTIGRAVITY_TOOL_ARGS = ("CommandLine", "Path", "TargetFile", "AbsolutePath", "Url", "Query")


def _antigravity_tool_line(call: object) -> str | None:
    if not isinstance(call, Mapping):
        return None
    args = call.get("args")
    args = args if isinstance(args, Mapping) else {}
    target = next(
        (args[name] for name in _ANTIGRAVITY_TOOL_ARGS if isinstance(args.get(name), str)), ""
    )
    return _tool_line({"name": call.get("name"), "input": {"command": target}})


def _rendered_antigravity_step(entry: Mapping[str, object]) -> list[str]:
    """Antigravity's `transcript_full.jsonl`: one step per line, tool output dropped.

    A `USER_INPUT` step is the user's turn, a `PLANNER_RESPONSE` is the model's text
    and the tool calls it made; every other step type is what a tool returned.
    """
    role = _ANTIGRAVITY_ROLES.get(str(entry.get("type")))
    if role is None:
        return []
    lines = [_rendered_text({"text": entry.get("content")}, role)]
    calls = entry.get("tool_calls")
    lines.extend(map(_antigravity_tool_line, calls if isinstance(calls, list) else []))
    return [line for line in lines if line]


def _rendered_entry(entry: Mapping[str, object]) -> list[str]:
    if entry.get("type") == "response_item":
        return _rendered_codex_message(entry.get("payload"))
    if "step_index" in entry:
        return _rendered_antigravity_step(entry)
    role = _entry_role(entry)
    if not role:
        return []
    blocks = _content_blocks(entry.get("message"))
    lines = [_rendered_block(block, role) for block in blocks]
    return [line for line in lines if line]


def _rendered_codex_message(payload: object) -> list[str]:
    """Read Codex's canonical messages; event_msg repeats the same dialogue."""
    if not isinstance(payload, Mapping) or payload.get("type") != "message":
        return []
    role = payload.get("role")
    if role not in {"user", "assistant"} or payload.get("channel") == "analysis":
        return []
    lines = []
    for block in _content_blocks(payload):
        if not isinstance(block, Mapping):
            continue
        if block.get("type") not in {"input_text", "output_text", "text"}:
            continue
        line = _rendered_text(block, str(role))
        if line:
            lines.append(line)
    return lines


def _decoded_entry(line: str) -> Mapping[str, object] | None:
    try:
        value = json.loads(line)
    except (ValueError, TypeError):
        return None
    if not isinstance(value, Mapping):
        return None
    return value


CAPTURE_GAP_TYPE = "capture_gap"


def capture_gap_line(dropped_bytes: int) -> str:
    """The line that says, in the transcript's own format, what was not captured.

    A plain sentence between two halves of a JSONL transcript was dropped by the
    renderer below, so the stored record of a cut session read as if it were whole.
    See `docs/research/2026-09-17-the-evidence-fits-its-record-and-says-what-it-dropped.md`.
    """
    note = (
        f"_({dropped_bytes} bytes of this transcript were not captured; "
        "the durable record keeps the beginning and the end.)_"
    )
    entry = {"type": CAPTURE_GAP_TYPE, "dropped_bytes": dropped_bytes, "note": note}
    return json.dumps(entry, ensure_ascii=False)


def _gap_note(entry: Mapping[str, object] | None) -> str | None:
    if entry is None or entry.get("type") != CAPTURE_GAP_TYPE:
        return None
    return str(entry.get("note") or "")


def _is_conversation(entry: Mapping[str, object] | None) -> bool:
    return entry is not None and _gap_note(entry) is None


def _verbatim_line(line: str) -> str:
    note = _gap_note(_decoded_entry(line))
    return line if note is None else note


def _conversation_lines(entry: Mapping[str, object] | None) -> list[str]:
    if entry is None:
        return []
    note = _gap_note(entry)
    if note is not None:
        return [note]
    return _rendered_entry(entry)


def render_transcript(text: str) -> str:
    """Render a JSONL transcript as conversation; keep anything else verbatim."""
    lines = text.splitlines()
    entries = list(map(_decoded_entry, lines))
    if not any(map(_is_conversation, entries)):
        return "\n".join(map(_verbatim_line, lines)).strip()
    rendered: list[str] = []
    for entry in entries:
        rendered.extend(_conversation_lines(entry))
    return "\n\n".join(rendered)


def _frontmatter(fields: Mapping[str, object]) -> str:
    lines = ["---", "type: raw-source", "status: active", "confidence: high"]
    # Not `user`: these are the user's words, but raw and unreviewed, so a page
    # compiled from them must still outrank them in retrieval.
    lines.append("source_authority: session")
    for key in ("session", "project", "host", "event", "captured_at", "source_event_id"):
        value = fields.get(key)
        if value:
            lines.append(f"{key}: {_header_value(value)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def _bounded(body: str) -> str:
    encoded = body.encode("utf-8")
    if len(encoded) <= MAX_EVIDENCE_BYTES:
        return body
    kept = encoded[:MAX_EVIDENCE_BYTES].decode("utf-8", errors="ignore")
    return kept + TRUNCATION_NOTE


def render_session_document(fields: Mapping[str, object], transcript: str) -> str:
    """The whole page: frontmatter, a title that names the session, the turns."""
    return _document_from_body(fields, render_transcript(transcript).strip())


def _header_value(value: object) -> str:
    """One redacted line: a line break in a value would write a header of its own."""
    from secret_redact import redact_secrets

    return redact_secrets(_LINE_BREAKING.sub(" ", str(value)).strip())


def _redacted_body(body: str) -> str:
    from secret_redact import redact_secrets

    return redact_secrets(body[: MAX_EVIDENCE_BYTES + REDACTION_SLACK_CHARS])


def _document_from_body(fields: Mapping[str, object], body: str) -> str:
    session = _header_value(fields.get("session") or "unknown session")
    title = f"# Session {session}"
    return _bounded(f"{_frontmatter(fields)}\n{title}\n\n{_redacted_body(body)}\n")


def _part_text(part: object) -> str | None:
    if not isinstance(part, Mapping):
        return None
    value = part.get("text")
    if not isinstance(value, str):
        return None
    return value


def _item_texts(item: object) -> list[str]:
    if not isinstance(item, Mapping):
        return []
    texts = [_part_text(part) for part in item.get("parts", [])]
    return [text for text in texts if text is not None]


def evidence_text(evidence: Sequence[object]) -> str:
    """The transcript text carried by a capture intent's evidence list."""
    parts: list[str] = []
    for item in evidence:
        parts.extend(_item_texts(item))
    return "\n".join(parts)


def _capture_day(fields: Mapping[str, object]) -> str:
    captured = str(fields.get("captured_at") or "")
    return captured[:10] or "undated"


def intent_fields(record: Mapping[str, object], captured_at: str) -> dict[str, object]:
    return {
        "session": record.get("session") or "unknown-session",
        "project": record.get("project_slug"),
        "host": record.get("host"),
        "event": record.get("event"),
        "captured_at": captured_at,
        "source_event_id": record.get("source_event_id"),
    }


def write_session_evidence(
    vault: Path,
    fields: Mapping[str, object],
    transcript: str,
    *,
    coordinator: object | None = None,
    owner: object | None = None,
) -> Path | None:
    """Write the session record; returns the path, or None when there is nothing.

    Never raises: losing the record is bad, but breaking capture is worse, and the
    tier decision that follows must not depend on this write. A lost record is
    written to the capture-failure trail, so it is never silent (audit H5,
    `docs/research/2026-09-10-a-lost-session-record-is-written-down.md`).
    """
    from markdown_transaction import TransactionDriftError, stable_operation_id

    body = render_transcript(transcript).strip()
    if not body:
        return None
    document = _document_from_body(fields, body)
    encoded = document.encode("utf-8")
    relative = evidence_relative_path(
        _capture_day(fields), str(fields.get("session") or ""), encoded
    )
    path = Path(vault) / relative
    try:
        _write_record(
            stable_operation_id("session-evidence", relative, encoded),
            {path: encoded},
            coordinator,
            owner,
        )
    except TransactionDriftError as exc:
        # This exact text was committed once already and a later copy replaced
        # it: a capture intent drained after the detached path wrote a newer
        # record. The record is on disk and newer, so nothing was lost.
        if exc.paths == (relative,):
            return path
        _record_lost_record(exc, str(fields.get("session") or ""))
        return None
    except Exception as exc:  # noqa: BLE001 - recorded, never raised
        _record_lost_record(exc, str(fields.get("session") or ""))
        return None
    return path


def _record_lost_record(error: BaseException, session_id: str) -> None:
    from capture_diagnostics import record_capture_failure

    record_capture_failure(
        "session_evidence",
        f"{type(error).__name__}: {error}",
        error=error,
        session_id=session_id or None,
    )


def _write_record(
    operation_id: str,
    changes: Mapping[Path, bytes],
    coordinator: object | None,
    owner: object | None,
) -> None:
    """Write through the caller's gate when it holds one, else claim our own.

    The capture worker already owns a writer lease, and claiming a second one
    raises `owner_identity_conflict` — swallowed above, which is why no queued
    session reached disk between the 2026-08-24 backfill and 2026-08-26.
    """
    from markdown_transaction import mutate_knowledge, mutate_owned_knowledge

    if coordinator is None or owner is None:
        mutate_knowledge(operation_id, changes)
        return
    mutate_owned_knowledge(coordinator, owner, operation_id, changes)
