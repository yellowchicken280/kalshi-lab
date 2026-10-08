# gemini_logs/

Full prompt/response transcripts of substantive conversations with Gemini,
kept as a durable record. Vinny asked for this on 2026-10-08: "i think its
just good to have a record of everything."

## What lands here

- **Automatic:** every `second_opinion.py` call (`fair`, `redteam`, `weekly`)
  saves a transcript via `save_transcript()` — filename
  `<timestamp>_<mode>-<thesis>[-<ticker>].md`.
- **Manual:** ad-hoc design reviews / brainstorming sessions run through
  `gemini_ask.py` get saved here by hand with a descriptive name:
  `YYYY-MM-DD_<topic>.md`.

## Format

Each file: date, model, thinking level, then the full prompt and the full
response. Nothing is trimmed — the point is a complete record.

Note: transcripts can be long. The JSONL summary in
`scanner/results/second_opinion.jsonl` stays the queryable index; these
files are the receipts.
