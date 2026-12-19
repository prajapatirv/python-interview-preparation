---
name: run-interview-coach
description: Run, start, stop, smoke-test and screenshot the Interview Coach (FastAPI + static page on :8100). Use when asked to launch the coach, verify a change works in the running app, hit its /api endpoints, or capture a screenshot of a question card.
---

# Run the Interview Coach

FastAPI app plus one static page, serving the Java, Python and AWS banks. Driven with `curl` / the smoke
driver for the API and headless Chrome/Edge for screenshots. Paths are relative to `interview-coach/`.
Verified on Windows (Git Bash, Python 3.14, Chrome); `chromium-cli` is not installed here.

## Prerequisites
Python 3.10+ (`py` on this machine). Nothing else: `start.sh` creates `.venv` and installs
`requirements-dev.txt` on first run (about a minute). No API key needed.

## Run (agent path)
```bash
./start.sh                      # background server on http://127.0.0.1:8100 (logs .run/app.log)
py .claude/skills/run-interview-coach/driver.py --shot "$TEMP/coach.png"
./stop.sh
```
The driver checks `/api/status`, a Kafka round, one question, search and the offline answer comparison, then
screenshots that question's deep link (`#/java/q/<id>`) with headless Chrome (falls back to Edge). It exits 1
on the first failing step. Read the PNG to confirm the card rendered.

Useful endpoints by hand: `curl -s http://127.0.0.1:8100/api/status`,
`/api/round/java?n=1&topics=kafka`, `/api/questions/search?q=rebalance&scope=java`, `/api/question/<id>`.

## Tests
```bash
.venv/Scripts/python.exe -m pytest -q     # includes tests/test_real_repo.py
```

## Gotchas
- `/api/ai`, `/api/check`, `/api/evals/run` call Claude when credentials exist. `/api/status` showed
  `provider: claude` here (an `ant auth login` profile), so the driver sticks to offline endpoints. To force
  the mock for manual runs, put `AI_MODE=mock` in `.env` and restart.
- `start.sh` says "Already running" if `.run/app.pid` is live; run `./stop.sh` first to restart after code edits.
- The page is a hash-routed SPA: screenshot `/#/<stack>/q/<id>`, and give Chrome `--virtual-time-budget` or it
  captures before the JS fetch finishes.
- Content edits (banks, skills) need `POST /api/reload` or a restart to show up.

## Troubleshooting
- Driver step "browser found" fails: neither Chrome nor Edge is at its default Program Files path; edit the list in `driver.py`.
- Connection refused: server not up; check `.run/app.log` / `.run/app.err.log`.
