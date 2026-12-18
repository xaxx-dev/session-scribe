---
name: feature
description: Build a feature or fix in session-scribe end to end - branch, plan, test first, implement, verify, open a PR. Use when asked to implement something, e.g. "/feature add the recap step" or "/feature #3".
---

# Feature workflow

The request: $ARGUMENTS

1. **Understand.** If the request is a GitHub issue number, read it with `gh issue view <n>`. Read `CLAUDE.md`
   and the files you will touch. If the request is ambiguous in a way that changes the design, ask before coding.
2. **Branch.** `git switch -c feat/<short-name>` (or `fix/...`) from an up-to-date `main`.
3. **Plan.** In 3-6 bullets: which scripts change, what data flows where, and which tests.
   If anything new leaves the machine (an API call, a download), the plan must say exactly what is sent and
   confirm it fits the privacy rules in `CLAUDE.md`.
4. **Test first.** Write or extend tests that describe the new behaviour and confirm they fail. Tests must not
   need the Whisper model, real audio or the network.
5. **Implement** the smallest change that makes them pass.
6. **Verify.** Run `.venv\Scripts\ruff check .`, `.venv\Scripts\ruff format --check .` and
   `.venv\Scripts\python -m pytest`. For transcription changes, also run `transcribe.py` on
   `recordings/test-session.wav` if it exists. Fix failures - never weaken or delete a test just to make it pass.
7. **Commit and open a PR** (ask the user before pushing). PR description: what & why, how it was tested,
   any new dependency and why, and `Closes #<n>` if there is an issue.
