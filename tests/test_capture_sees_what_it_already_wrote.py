"""A capture is shown what earlier checkpoints of its session already wrote.

A session in a long-lived host ends every few minutes, and each end re-read the
same conversation tail; without this the same rule was captured again each time.
"""

from __future__ import annotations

from datetime import date

import flush_memory

SESSION = "7e282957-1d5d-4711-85f1-e64142950b20"

DAY_BEFORE = f"""# Daily log

## [23:58:01] session-end | {SESSION}
- Trigger: `other`
- Agent: `claude`
- Capture intent: `aaa`
- Tier: `major`

- **Decisions made** — the importer keeps the raw file because replays need it.
"""

DAY = f"""# Daily log

## [09:09:47] session-end | {SESSION}
- Trigger: `other`
- Agent: `claude`
- Transcript: `/x.jsonl`


## [09:09:46] session-end | {SESSION}
- Trigger: `other`
- Agent: `claude`
- Project: `oms`
- Capture intent: `bbb`
- Tier: `minor`

- **Gotchas / debugging** — the send fails when pre-send fixes were skipped.

## [09:20:00] session-end | someone-else
- Trigger: `other`
- Agent: `codex`
- Capture intent: `ccc`
- Tier: `major`

- **Decisions made** — unrelated.

## [09:30:00] session-end | {SESSION}
- Trigger: `other`
- Agent: `claude`
- Capture intent: `ddd`
- Tier: `minor`

- **Gotchas / debugging** — the send fails when pre-send fixes were skipped.
"""


def _logs(tmp_path):
    (tmp_path / "2026-11-26.md").write_text(DAY_BEFORE, encoding="utf-8")
    (tmp_path / "2026-11-27.md").write_text(DAY, encoding="utf-8")
    return tmp_path


def test_the_session_s_earlier_bodies_are_collected_once(tmp_path):
    prior = flush_memory._prior_captures(SESSION, date(2026, 11, 27), directory=_logs(tmp_path))

    assert "the importer keeps the raw file" in prior
    assert prior.count("pre-send fixes were skipped") == 1
    assert "unrelated" not in prior
    assert "Capture intent" not in prior
    assert "Transcript" not in prior


def test_an_unknown_session_sees_nothing(tmp_path):
    assert flush_memory._prior_captures("", date(2026, 11, 27), directory=_logs(tmp_path)) == ""
    assert flush_memory._prior_captures(None, date(2026, 11, 27), directory=_logs(tmp_path)) == ""


def test_a_missing_log_sees_nothing(tmp_path):
    assert flush_memory._prior_captures(SESSION, date(2026, 1, 1), directory=tmp_path) == ""


def test_the_newest_captures_are_kept_when_bounded(tmp_path, monkeypatch):
    monkeypatch.setattr(flush_memory, "MAX_PRIOR_CAPTURE_CHARS", 40)

    prior = flush_memory._prior_captures(SESSION, date(2026, 11, 27), directory=_logs(tmp_path))

    assert len(prior) == 40
    assert prior.endswith("pre-send fixes were skipped.")


def test_the_capture_prompt_carries_the_rules_and_the_prior_captures(tmp_path, monkeypatch):
    monkeypatch.setattr(flush_memory, "DAILY_DIR", _logs(tmp_path))
    record = {
        "event": "session_end",
        "session": SESSION,
        "occurred_at": "2026-11-27T12:00:00+00:00",
        "evidence": "plain notes",
    }

    prompt = flush_memory._capture_prompt(record)

    assert "FLUSH_MAJOR" in prompt
    assert "Write in English" in prompt
    assert "ALREADY CAPTURED FROM THIS SESSION" in prompt
    assert "pre-send fixes were skipped" in prompt
    assert "plain notes" in prompt


def test_a_first_capture_has_no_prior_section(tmp_path, monkeypatch):
    monkeypatch.setattr(flush_memory, "DAILY_DIR", tmp_path)

    prompt = flush_memory._capture_prompt({"event": "session_end", "evidence": "plain notes"})

    assert "ALREADY CAPTURED" not in prompt
