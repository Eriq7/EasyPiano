# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

EasyPiano is a single-page, no-build, no-backend web app: a jianpu (简谱/numbered notation) sight-reading "blind typing" trainer. It shows a jianpu symbol, the user finds and plays the matching key on a real MIDI keyboard (Casio CT-S200), and Web MIDI verifies the note-on event and times the response. All logic — HTML, CSS, JS — lives in one file: `index.html`. There is no package.json, build step, linter, or test runner.

Full product rationale and every locked design decision (with the reasoning behind it) is in `PLAN.md`; the question-by-question design negotiation that produced those decisions is in `grill_me_process/midi_flashcard_trainer_design.md`. Read `PLAN.md` before changing behavior — several things that look like arbitrary constants (80/20 octave weighting, 90/10 white/black key ratio, no direction hints on a wrong note, soft timer that never auto-advances) are deliberate, already-debated product decisions, not defaults to "improve."

## Running / testing

- **No build, no install.** Just open `index.html` in desktop Chrome (`file://` counts as a secure context, so Web MIDI works without a server).
- **Deploy target is Vercel**, static-only (no `vercel.json` needed unless routing requirements change).
- **Web MIDI only works in desktop Chromium** — the connect button explicitly detects and rejects browsers without `navigator.requestMIDIAccess`.
- There is no automated test suite. Manual verification against real hardware (Casio CT-S200 over USB-MIDI) is required for anything touching connection, note judging, or timing — see the checkpoint list in `PLAN.md` for the exact acceptance steps.
- For logic that doesn't need real hardware (sampling weights, jianpu rendering, stats bucketing/scaling, chart rendering), use the debug hooks exposed on `window.__ep` (bottom of the script in `index.html`) from the Chrome DevTools console, e.g. `window.__ep.sampleMidiNote()`, `window.__ep.buildCard(midi)`, `window.__ep.onNoteOn(midi)`, `window.__ep.bucketize(entries)`, `window.__ep.getState()`. These hooks are intentionally left in for this kind of inline verification.

## Architecture (all inside `index.html`, in this order)

1. **Decorative keyboard strip** — purely visual black/white key texture at the bottom of the screen; not interactive, not the judging surface.
2. **Note sampling & jianpu mapping** (`sampleMidiNote`, `buildCard`, `drawMidiAvoidingRepeat`) — weighted-random MIDI note selection (80% middle three octave zones / 20% outer zones, 90% white / 10% black keys among MIDI 36–96), then maps a MIDI number to a jianpu card: scale degree (1–7), accidental (`#`/`b`, chosen randomly between enharmonic spellings for black keys), and octave dots. Judging is always done on the raw MIDI number (`card.midi`), so enharmonic spellings and accidentals are display-only.
3. **Daily stats persistence** (`localStorage`, key `easypiano.dailyStats.v1`) — one aggregated `{date, totalMs, count}` entry per calendar day; `recordCardResult` folds every correct card (including the time lost on wrong attempts before it) into today's entry. This is the only historical data model — there is no per-note or per-session breakdown stored.
4. **DOM refs / rendering** — idle state, card rendering (digit + accidental + octave dots), correct/wrong flash animations.
5. **Session & timing state machine** — `startSession`/`endSession`/`drawNextCard`/`handleCorrect`/`handleWrong`. A card's timer starts on draw and only stops on a correct note-on; the on-screen ring is a soft visual target (`getTargetMs`, default 3s, user-adjustable) and **never** auto-advances the card — this is a locked decision, not a missing feature.
6. **Pause/resume via MIDI connectivity** (`pausePractice`/`resumePractice`) — driven by `MIDIAccess.onstatechange`; a mid-session disconnect pauses timing (excluded via `pausedAccum`) and shows a banner rather than losing progress.
7. **Web MIDI wiring** (`onNoteOn`, `attachDevice`, `refreshInputs`) — auto-selects the first connected input with no device-picker UI, since the target use case is a single always-plugged-in keyboard.
8. **Stats screen** — range filtering (`filterRange`: 7/30/90/all) → `bucketize` (auto-downsamples day → week → month once a range exceeds ~50 points, so the chart never gets overcrowded) → a hand-rolled SVG line chart (`renderStats`, no charting library) with hover tooltip and an optional table view.

State is entirely in-memory plus `localStorage`; there is no routing, no framework, no module system — everything is one IIFE in a single `<script>` tag.
