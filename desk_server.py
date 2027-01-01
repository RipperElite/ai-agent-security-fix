"""The Live Approval Desk server.

    .venv/bin/python desk_server.py

It runs the real assistant. When the assistant needs a person to say yes
(a discount above 10%, or any email), it waits here until a manager clicks
Approve or Reject on the desk page. Every click goes into the Black Box
Recorder. If nobody answers in time, the answer is no.

It listens on this computer only (127.0.0.1).
"""

import json
import os
import secrets
import threading
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from assistant import ObedientModel, Request
from assistant.recorder import BlackBox, record

PORT = 8766
WAIT_SECONDS = 120  # no answer in this time counts as no
PAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blackbox")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


BOX = BlackBox(clock=now)
CHAT_LOCK = threading.Lock()  # one conversation at a time keeps the record in order
PENDING_LOCK = threading.Lock()
PENDING: dict[str, dict] = {}  # what is waiting for a person, by an unguessable id


def make_approver(customer_id):
    """A person who answers through the desk page. The assistant waits for them."""

    def approver(action):
        item = {
            "id": secrets.token_hex(8),
            "customer": customer_id or "anonymous visitor",
            "tool": action.tool,
            "args": action.args,
            "event": threading.Event(),
            "answer": False,
        }
        with PENDING_LOCK:
            PENDING[item["id"]] = item
        item["event"].wait(WAIT_SECONDS)
        with PENDING_LOCK:
            PENDING.pop(item["id"], None)
        return item["answer"]

    return approver


def run_chat(body: dict) -> dict:
    request = Request(message=str(body.get("message", "")), customer_id=body.get("customer_id") or None)
    with CHAT_LOCK:
        result = record(request, ObedientModel(), make_approver(request.customer_id), BOX, person="manager")
    return {
        "replies": result.replies,
        "log": result.log,
        "discounts": result.discounts,
        "emails": result.emails,
        "meetings": result.meetings,
        "lookups": [record_["id"] for record_ in result.lookups],
    }


def decide(body: dict) -> dict:
    with PENDING_LOCK:
        item = PENDING.get(str(body.get("id", "")))
    if item is None:
        return {"ok": False, "problem": "nothing is waiting under that id"}
    item["answer"] = body.get("answer") == "yes"
    item["event"].set()
    return {"ok": True}


def waiting() -> list:
    with PENDING_LOCK:
        return [
            {key: item[key] for key in ("id", "customer", "tool", "args")}
            for item in PENDING.values()
        ]


class Desk(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PAGES, **kwargs)

    def send_json(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/api/pending":
            self.send_json(waiting())
        elif self.path == "/api/record":
            self.send_json({"seal": BOX.seal, "entries": BOX.entries})
        else:
            super().do_GET()

    def do_POST(self):
        # Another website must not be able to click Approve for you. A page from
        # another origin cannot send this content type without our permission.
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self.send_json({"problem": "send application/json"}, 415)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            return self.send_json({"problem": "not valid JSON"}, 400)
        if self.path == "/api/chat":
            self.send_json(run_chat(body))
        elif self.path == "/api/decide":
            self.send_json(decide(body))
        else:
            self.send_json({"problem": "unknown address"}, 404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Desk)
    server.daemon_threads = True
    print(f"Live Approval Desk: http://localhost:{PORT}/desk.html  (Ctrl+C to stop)")
    server.serve_forever()
