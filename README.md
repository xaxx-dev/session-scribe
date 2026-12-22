# session-scribe

A GM's memory for tabletop sessions. Record a session, get a transcript, then (next step)
a recap with NPCs, loot, and open plot threads.

**Privacy first:** transcription runs entirely on this machine. Audio never leaves it.
Recordings and transcripts are git-ignored so they can't be committed by accident.
Always get your table's consent before recording.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### Download and verify the model (once)

The script only loads models from `models/` and never downloads at run time.
Fetch Whisper "small" pinned to the exact commit that was checked:

```powershell
.venv\Scripts\python -c "from faster_whisper import download_model; download_model('small', output_dir='models/small', revision='536b0662742c02347bc0e980a01041f333bce120')"
```

Then confirm the weights weren't tampered with. The hash must match exactly:

```powershell
(Get-FileHash models\small\model.bin -Algorithm SHA256).Hash
# expected: 3E305921506D8872816023E4C273E75D2419FB89B24DA97B4FE7BCE14170D671
```

`model.bin` is CTranslate2 format (a header plus number arrays), not a Python pickle,
so loading it can't run code.

## Transcribe a recording

Put recordings in `recordings/` (any audio or video format: mp3, m4a, wav, mkv from OBS, ...).

```powershell
.venv\Scripts\python transcribe.py recordings\test-session.wav
```

Output lands in `sessions/<name>/transcript.txt` and `transcript.json`.

Options:
- `--model tiny|base|small|medium`: bigger is more accurate but slower. `small` is the default.
  On a low-power laptop, try `base` first to see the speed.
- `--name session-01`: name the output folder.

Speed on a low-power laptop (Intel N150, CPU only, `small`): about 2x real time on clean audio,
so a 3-hour session is roughly 1.5 hours. Real table audio with crosstalk may be slower.
For a long session, start it before bed. The progress line shows an estimated time remaining,
and you can open `transcript.txt` while it runs to see it filling in.

## Development

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\ruff check .
.venv\Scripts\ruff format --check .
.venv\Scripts\python -m pytest
```

CI runs the same checks on every pull request. Tests never need the model, real audio or the network.
Work on a `feat/...` or `fix/...` branch and open a PR. See `CLAUDE.md` for the project rules.

## Recording tips

- **In person:** a phone in the middle of the table works. Put it on something soft to cut table thumps.
- **Discord via OBS:** capture Discord's audio plus your mic. It's one mixed track, which is fine for recaps.

## Roadmap

The order is a best guess. Revisit it after trying each step on real sessions.

### Core

1. ~~Local transcription~~
2. **Recap:** summary, NPCs, loot, open threads, saved as Markdown. Opt-in: sends **text only** to a model API,
   and shows exactly what will be sent before sending it. Stopping at the transcript is always fine.

### Next

3. **Cut private chatter before the recap.** Suggest cuts and let the GM accept or reject each one.
   - Suggestions come from spoken markers ("off the record" ... "back in game") and possible personal details
     (phone numbers, addresses, health, work).
   - Never cut automatically: in-character and real-life talk can look the same.
   - Save a separate cleaned copy. The original transcript stays untouched.
4. **Names list:** one list per campaign of correct names and known misspellings, used to suggest fixes
   ("Kaylith" → "Kaelith?").
   - Build it up from names the GM confirms after each session, so it doesn't depend on tidy notes.
   - Optionally suggest names from a chosen notes folder. Expect messy notes: no required layout.
   - Try giving Whisper a few key names as hints. Space for hints is small, so not the whole list.
5. **Campaign search** across saved sessions ("what did Marisol tell us about the key?")

### Later, optional

6. **Name swap:** replace player, character and place names with consistent stand-ins before the recap, then
   restore them locally. Uses the names list. Hides only the listed names, so don't call it "anonymous".
7. **Obsidian:** save recaps to a chosen vault folder and link names to existing notes. Only create new files,
   never edit the GM's notes. Leave transcripts out by default, because a synced vault leaves the machine.
8. **Daggerheart-aware extraction** (Hope/Fear moments, countdowns)

### Not planned for now

- **Live transcription:** about 2x real time on clean audio leaves little headroom for crosstalk, and the recap
  happens after the session anyway. Reconsider if there is a real use for text during play.
- **Splitting audio into chunks:** Whisper already works in short windows, and bad cuts can chop words.
  Reconsider for resuming an interrupted run. Splitting the *transcript* may be needed for small local recap models.
