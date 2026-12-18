# session-scribe

A GM's memory for tabletop RPG sessions. Records → local transcript (Whisper via faster-whisper) → recap with
NPCs, loot and open threads (planned). Python 3.14, command-line scripts, no server. Primary machine is a
low-power Windows laptop (Intel N150, 8 GB RAM, no GPU): keep things CPU-friendly and memory-light.

## Privacy rules (the point of the project)

- **Audio never leaves the machine.** Transcription is local only.
- Only transcript **text** may be sent to a model API, and only when the user opts in. Keep a local option possible.
- **No downloads at run time.** Models load from `models/` with `local_files_only=True`. A new model must be pinned
  to a full commit hash in `PINNED_REVISIONS`, with its SHA-256 checked and noted, before use.
- Recordings, transcripts (`sessions/`), `models/` and `.env` stay git-ignored. Never commit table audio or text.
- The TTRPG community is wary of AI: the tool works only from what the table said. It never generates art,
  adventures or content presented as the GM's own.

## Commands (Windows; use the project venv)

- `.venv\Scripts\python transcribe.py recordings\<file>` – transcribe locally
- `.venv\Scripts\python -m pytest` – tests (no model or network needed)
- `.venv\Scripts\ruff check .` and `.venv\Scripts\ruff format .` – lint and format
- **Before saying work is done:** `ruff check .`, `ruff format --check .`, and `pytest` must all pass.

Setup: `python -m venv .venv` then `.venv\Scripts\python -m pip install -r requirements-dev.txt`.

## Architecture

- `transcribe.py` – audio/video file → `sessions/<name>/transcript.txt` (timestamped) + `transcript.json`
  (segments). The JSON is the input for later steps.
- `tests/` – pytest. Tests must not need the Whisper model, real audio or the network: stub `WhisperModel` and
  point `MODELS_DIR` / `SESSIONS_DIR` at `tmp_path`.
- `requirements.txt` pins `av<17`: faster-whisper 1.2.1 passes an argument newer PyAV removed.

## Rules

- Every behaviour change needs a test.
- Don't hard-code rules from one game system. System-specific features (e.g. Daggerheart Hope/Fear) are optional
  layers on top.
- Don't add a dependency without explaining why in the PR description.
- Keep changes focused: one feature/fix per branch and PR.
- If a request is ambiguous, ask before writing code (on GitHub: reply with the question and stop).

## Git workflow

- Never commit directly to `main`. Branch as `feat/<short-name>` or `fix/<short-name>`, then open a PR.
- CI (Ruff lint, format check, pytest) must pass before merge. Claude reviews every PR automatically.
- Put `.github/workflows/` changes in their own PR and merge it first. The Claude review skips itself on a PR
  where `claude-review.yml` differs from `main`, so feature code in that PR would go unreviewed.
- A green check doesn't prove the work ran: a skipped review still shows green. Confirm the review comment exists.
- Commit messages: short, imperative ("Add recap step", not "Added stuff").
