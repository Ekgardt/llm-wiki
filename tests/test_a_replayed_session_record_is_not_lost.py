"""An older copy of a session record arriving late is not a lost capture.

Two capture paths write the same record: the queue path renders the evidence frozen
in a capture intent, the detached path renders the transcript as it is now. When the
queue drains an intent after a newer copy has landed, it renders a text that was
already committed once, under the same operation id, and the transaction refuses it
as "target drift". Nothing was lost: the newer copy is on disk. On 2026-12-08 this
counted six records as lost, each a few seconds after a newer copy was written.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

REPLAY = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import capture_diagnostics, session_evidence
from pathlib import Path

failures = []
capture_diagnostics.record_capture_failure = (
    lambda kind, reason, **fields: failures.append(reason)
)

def turn(text):
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})

vault = Path(sys.argv[2])
fields = {"session": "s1", "captured_at": "2026-12-08T12:00:00"}
older = turn("first question")
newer = older + "\n" + turn("second question")
paths = [
    session_evidence.write_session_evidence(vault, fields, older),
    session_evidence.write_session_evidence(vault, fields, newer),
    session_evidence.write_session_evidence(vault, fields, older),
]
print(json.dumps({
    "paths": [str(path) if path else None for path in paths],
    "failures": failures,
    "record": paths[1].read_text(encoding="utf-8"),
}))
"""


def test_an_older_copy_replayed_after_a_newer_one_is_not_counted_as_lost(tmp_path):
    vault = tmp_path / "vault"
    (vault / "knowledge").mkdir(parents=True)
    (tmp_path / "state/run").mkdir(parents=True)
    environment = {
        **os.environ,
        "LLM_WIKI_ROOT": str(vault),
        "LLM_WIKI_STATE_ROOT": str(tmp_path / "state"),
        "MEMORY_LLM_PROVIDER": "fake",
    }

    done = subprocess.run(
        [sys.executable, "-c", REPLAY, str(SCRIPTS), str(vault)],
        env=environment,
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    run = json.loads(done.stdout.strip().splitlines()[-1])

    assert run["failures"] == []
    assert len(set(run["paths"])) == 1 and run["paths"][0] is not None
    assert "second question" in run["record"]
