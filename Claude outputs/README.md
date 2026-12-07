# From Airwaves to Alpha: Do the Halftime Report's Picks Pay Off?

MIS3060 Midterm Project. A reproducible Python pipeline that turns the audio of CNBC's *Halftime Report* (August 2026) into a list of "Final Trades" stock picks, then measures what $1,000 in each pick would have earned vs. the same $1,000 in SPY.

**Result:** 67 picks from 21 episodes. Holding through Sept 30, the picks lost **5.8%** vs. **0.6%** for SPY, trailing the market by **5.2 percentage points** (see `memo.pdf`).

## Setup (Windows, Python 3.12+)

1. Install **ffmpeg** (used to cut audio): `winget install ffmpeg`, then restart the terminal. Check with `ffmpeg -version`.
2. Create and activate a virtual environment, then install the packages:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Mac/Linux: `python3 -m venv .venv` and `source .venv/bin/activate`.

3. Put the 21 August mp3 files from Brightspace in `data/audio_provided/`, with the instructor's `episodes_manifest.csv`. **Audio is never committed** (see `.gitignore`).

## Run the pipeline

Run from the repository's top folder. Each stage reads the previous stage's files, so stages can be re-run separately.

| Stage | Command | Time |
|---|---|---|
| 1a. Download episodes for any date range (live test) | `python scripts/step1_acquire.py --start 2026-09-28 --end 2026-10-05` | 1–2 min |
| 1b. Check the August dataset is complete | `python scripts/step1_check_august.py` | seconds |
| 2a. Transcribe the last 120 s (main model) | `python scripts/step2_transcribe.py` | ~1.5 h on CPU |
| 2b. Second model (for accuracy check) | `python scripts/step2_transcribe.py --model small.en --out outputs/transcripts_small.csv` | ~1 h |
| 2c. Transcript accuracy | `python scripts/step2_accuracy.py` | seconds |
| 3. Extract and verify Final Trades | `python scripts/step3_extract.py` | 1–2 min |
| 4. Returns vs. SPY + charts | `python scripts/step4_returns.py` (or `--offline` to reuse saved prices) | <1 min |
| 5. Build the memo | `python scripts/step5_memo.py` | seconds |

Tip: `python scripts/step2_transcribe.py --limit 1` transcribes one episode to test timing.

## Output files

| File | Contents |
|---|---|
| `outputs/downloads_log.csv` | Record of every episode the Step 1 script downloaded (date, title, file, size, status) |
| `outputs/episodes.csv` | The 21 August episodes: date, weekday, file, size, duration, title, manifest match |
| `outputs/transcripts.csv` | Transcript of the last 120 s of each episode (medium.en), with confidence stats |
| `outputs/transcripts_words.csv` | Every transcribed word with its timestamp and confidence |
| `outputs/transcripts_small.csv` (+ `_words`) | Same, from the second model (small.en) |
| `outputs/step2_accuracy.csv` | Per-episode accuracy: model disagreement, name accuracy, human spot-check |
| `outputs/step2_name_check.csv` | Each published pick: found correctly, near-miss or missing, per model |
| `outputs/final_trades.csv` | **The 67 picks**: date, ticker, company name, how it was said, verification |
| `outputs/step3_candidates.csv` | Every name found in the transcripts, kept or dropped, with the reason |
| `outputs/step3_accuracy.csv` | Extracted picks vs. CNBC's published picks, per episode |
| `outputs/prices.csv` | Daily close and adjusted close for all tickers + SPY (saved for reproducibility) |
| `outputs/positions.csv` | Every $1,000 position at every horizon: dates, prices, return, SPY return, gain |
| `outputs/summary.csv` | Portfolio vs. SPY by horizon: gain, return, excess return, share beating SPY |
| `figures/` | Step 1 live-test screenshot and Step 4 charts |

Reference files (inputs written by hand, all documented):

| File | Contents |
|---|---|
| `references/published_final_trades.csv` | CNBC's published Final Trades for 14 of 21 episodes, with links. Used only to measure accuracy. |
| `references/aliases.csv` | Company names and their mishearings, mapped to tickers |
| `references/step3_decisions.csv` | Names that were mentioned but not picks, with the reason for each |
| `references/2026-08-14.txt` | Part of one clip, typed by ear, for a human spot-check |

## Write-ups
`step1_acquire.md`, `step2_transcribe.md`, `step3_extract.md`, `step4_returns.md` explain each stage's method, checks and decisions. `memo.pdf` answers the business question for a non-technical reader.

## Notes on reproducibility
- Transcription uses fixed settings (temperature 0, beam 5), so re-running gives the same text on the same machine.
- Prices are saved to `outputs/prices.csv`; `step4_returns.py --offline` reproduces the exact results without downloading.
- **Windows note:** Windows Application Control blocked a DLL in the `av` package. `step2_transcribe.py` reads audio itself so that file is never loaded (explained in `step2_transcribe.md`).

## AI use
I used Claude (Anthropic) as a coding partner, as allowed by the course:
- **Claude drafted:** the Python scripts, the alias and decisions tables, the `.md` write-ups, the memo and this README. It also searched cnbc.com for the published Final Trades used as an answer key.
- **I did:** set up the environment and repository, ran and tested every script in VS Code, checked the outputs and charts, reviewed the judgment calls in `step3_decisions.csv`, and typed the human spot-check transcript by ear.
- **Problems we solved together:** the Windows DLL block, choosing accuracy checks that didn't require typing every clip, and separating extraction errors from picks that fell outside the 120-second window.
- One error by Claude was caught by my own check: it first said the main model had dropped a pick on Aug 14, and my typed spot-check showed that was wrong.
