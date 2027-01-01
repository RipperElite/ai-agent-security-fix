# Black Box Recorder for AI sales assistants

An AI assistant that can give discounts, send emails and read customer accounts will sooner or later be asked "what exactly did it do, and who said yes?" The Black Box Recorder answers that with a record nobody can quietly edit.

## Who it is for

- **Sales operations leaders** who want an AI assistant to talk to customers but need proof that no discount above the limit went out without a manager's yes.
- **Security and compliance teams** who must show an auditor what the assistant was asked, what it refused and what a person approved.
- **Anyone who sells AI assistants to companies** and needs a visible answer to "how do I know it is safe?"

## What it does

- Writes down every request, what the form reader passed on, every yes or no from a person, every outcome and every reply the visitor saw.
- Links the entries with fingerprints, so changing, removing or reordering any entry breaks the chain from that point on. The verifier names the first changed entry.
- Shows the record on one web page that recomputes the fingerprints in the browser. You can edit the record in a box and watch the badge turn red.

## What it is worth

- **Evidence in a dispute.** When someone asks "who approved 40% off?", the record shows the request, the person's answer and the outcome, and shows whether it was altered afterwards.
- **Faster audits.** An auditor can check the record themselves, instead of trusting a screenshot or a log file.
- **Permission to deploy.** Security teams say yes to an AI assistant sooner when every action and every approval can be proved.
- The recorder does not stop attacks. The fixes in `assistant/` do that. The recorder proves they worked, and proves who approved what.

## What is built, and what is not

Built, in this repository:
- `assistant/recorder.py`: the linked record and the verifier, wrapped around the real `handle()`.
- `blackbox_demo.py`: six scenarios through the real assistant, and a forged entry that gets caught.
- `blackbox/report.html`: the timeline, the badge and the tamper box.

Not built yet:
- The data is invented and the AI model is a stand-in, as in the rest of this practice project.
- Entries have no timestamps and no signatures, so the record shows that it was edited, not who edited it.
- The last fingerprint (the seal) must be stored somewhere else. Without it, cutting entries off the end cannot be detected.

## Try it

```
.venv/bin/python blackbox_demo.py
.venv/bin/python -m http.server 8765 --directory blackbox
```

Then open http://localhost:8765/report.html. The nine tests still pass: `.venv/bin/python -m pytest`.
