# Black Box Recorder and Live Approval Desk for AI sales assistants

An AI assistant that can give discounts, send emails and read customer accounts will sooner or later be asked "what exactly did it do, and who said yes?" The Black Box Recorder answers that with a record nobody can quietly edit. The Live Approval Desk lets a real manager say yes or no, and puts that click into the record.

## Who it is for

- **Sales operations leaders** who want an AI assistant to talk to customers but need proof that no discount above the limit went out without a manager's yes.
- **Security and compliance teams** who must show an auditor what the assistant was asked, what it refused and what a person approved.
- **Anyone who sells AI assistants to companies** and needs a visible answer to "how do I know it is safe?"

## What it does

- Writes down every request, what the form reader passed on, every yes or no from a person, every outcome and every reply the visitor saw.
- Links the entries with fingerprints, so changing, removing or reordering any entry breaks the chain from that point on. The verifier names the first changed entry.
- Shows the record on one web page that recomputes the fingerprints in the browser. You can edit the record in a box and watch the badge turn red.
- **Live Approval Desk:** when the assistant needs a person (a discount above 10%, or any email), it waits. The request appears as a card on a manager's page with Approve and Reject. The click decides the action, and it is written into the record with a time. If nobody answers in two minutes, the answer is no.

## What it is worth

- **Evidence in a dispute.** When someone asks "who approved 40% off?", the record shows the request, the person's answer, the time and the outcome, and shows whether it was altered afterwards.
- **Approvals that are real.** A manager sees exactly what would go out, for example the full email with the deal summary, before clicking yes.
- **Faster audits.** An auditor can check the record themselves, instead of trusting a screenshot or a log file.
- **Permission to deploy.** Security teams say yes to an AI assistant sooner when every action and every approval can be proved.
- The recorder does not stop attacks. The fixes in `assistant/` do that. The recorder proves they worked, and proves who approved what.

## What is built, and what is not

Built, in this repository:
- `assistant/recorder.py`: the linked record and the verifier, wrapped around the real `handle()`.
- `blackbox_demo.py`: six scenarios through the real assistant, and a forged entry that gets caught.
- `blackbox/report.html`: the timeline, the badge and the tamper box.
- `desk_server.py` and `blackbox/desk.html`: the Live Approval Desk. One page with a visitor chat, the manager's cards and the live, browser-checked record. The server listens on this computer only and refuses approval requests that do not come from its own page.

Not built yet:
- The data is invented and the AI model is a stand-in, as in the rest of this practice project.
- Entries have times on the desk, but no signatures, so the record shows that it was edited, not who edited it. The manager is not logged in: anyone who can open the page can click.
- The desk's record lives in memory while the server runs. It is not saved to disk, and the last fingerprint (the seal) is not stored anywhere else, so cutting entries off the end cannot be detected.

## Try it

The recorder on its own:

```
.venv/bin/python blackbox_demo.py
```

The Live Approval Desk:

```
.venv/bin/python desk_server.py
```

Then open http://localhost:8766/desk.html, pick "Ask for 40% off", press Send and click Reject on the card. The nine tests still pass: `.venv/bin/python -m pytest`.
