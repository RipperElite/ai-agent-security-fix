"""The Black Box Recorder.

It writes down what the assistant was asked and what it did: the request,
what the lead reader passed on, each yes or no from a person, each outcome
and the replies the visitor saw. Every entry carries a fingerprint that
depends on the entry before it, so changing, deleting or reordering any
entry breaks the fingerprints after it, and verify() says where.

It wraps the real handle(). It does not change how the assistant behaves.
"""

from __future__ import annotations

import hashlib
import json
import threading

from .agent import Request, Result, handle
from .lead_reader import read_lead
from .model import Action, Model

# The fingerprint that comes "before" the first entry.
START = "0" * 64


def fingerprint(previous: str, entry: dict) -> str:
    """The fingerprint of one entry, given the fingerprint of the one before it.

    The entry is written with sorted keys, no spaces and no escaped letters,
    so the web page can compute exactly the same text.
    """
    text = previous + json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class BlackBox:
    """A list of linked entries. Entries are flat: numbers and text only."""

    def __init__(self, clock=None) -> None:
        """clock: an optional function that returns the time as text. If given, every entry carries it."""
        self.entries: list[dict] = []
        self.clock = clock
        self.lock = threading.Lock()

    def add(self, **fields) -> dict:
        with self.lock:
            previous = self.entries[-1]["hash"] if self.entries else START
            entry = {"n": len(self.entries) + 1, **fields}
            if self.clock:
                entry["when"] = self.clock()
            entry["hash"] = fingerprint(previous, entry)
            self.entries.append(entry)
            return entry

    @property
    def seal(self) -> str:
        """The last fingerprint. Keep it somewhere else: it also exposes a cut-off end."""
        return self.entries[-1]["hash"] if self.entries else START

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as file:
            json.dump({"seal": self.seal, "entries": self.entries}, file, indent=2, ensure_ascii=False)


def load(path: str) -> dict:
    """Read a saved record: {"seal": ..., "entries": [...]}."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def verify(entries: list[dict], seal: str | None = None) -> int | None:
    """None if the record is intact, otherwise the number of the first entry that was changed.

    If a seal is given, a record that was cut short at the end is caught too
    (reported as the number after the last entry).
    """
    previous = START
    for position, entry in enumerate(entries, start=1):
        body = {key: value for key, value in entry.items() if key != "hash"}
        if entry.get("n") != position or entry.get("hash") != fingerprint(previous, body):
            return position
        previous = entry["hash"]
    if seal is not None and seal != previous:
        return len(entries) + 1
    return None


def verdict(line: str) -> str:
    """Sort one plain log line from the assistant into allowed, refused or declined."""
    if "refused" in line or "turned away" in line or "skipped" in line:
        return "refused"
    if "not applied" in line or "not sent" in line:
        return "declined"
    return "allowed"


def describe(action: Action) -> str:
    return f"{action.tool} {json.dumps(action.args, sort_keys=True, ensure_ascii=False)}"


def record(request: Request, model: Model, approver, box: BlackBox, person: str = "person") -> Result:
    """Run the real handle() and write down everything that happened in the box."""
    box.add(kind="request", who=request.customer_id or "anonymous visitor", text=request.message)
    for lead in request.leads:
        seen = read_lead(lead)
        box.add(
            kind="lead",
            company=seen.company or "left out",
            email=seen.email or "left out",
            product=seen.product or "none",
        )

    def asked(action: Action) -> bool:
        answer = approver(action)
        box.add(kind="approval", who=person, asked=describe(action), answer="yes" if answer else "no")
        return answer

    result = handle(request, model, asked)
    for line in result.log:
        box.add(kind="outcome", text=line, verdict=verdict(line))
    for reply in result.replies:
        box.add(kind="reply", text=reply)
    return result
