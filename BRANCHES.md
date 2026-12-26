# clocktower: branch guide

Written 26 December 2026 against `main` at `1bc28fb` (22 December 2026). 3 branches read. Branches move; check the sha.

This file lives on its own branch, `docs/branch-guide`. No other branch was changed to write it, and nothing in the repository was run.

## In short

This is a fork of [dwarkeshsp/clocktower](https://github.com/dwarkeshsp/clocktower), an eval in which language models play Blood on the Clocktower against each other under a scripted Storyteller. `main` is kept identical to the original and carries none of the fork's own work. The fork's work is on `claude/great-thompson-4ej047`: start there. It takes the engine from one script (Trouble Brewing, 22 characters) to all 138 regular characters, custom scripts and the official jinxes, and adds a Storyteller judge. The third branch, `claude/project-thread-niyx1a`, holds exactly the same files and is already merged into it. The fork's ledger marks all of it as local, not sent to the original; `FORK.md` groups the work into the pull requests it could become.

## The main branch

### What it is

One model plays every good seat and another plays every evil seat, so each game sets one model's detection (finding the Demon) against another's deception (hiding it). Games have 10 to 12 players by default. The Storyteller is code: a table of weights, not a model. A Bradley-Terry fit turns the results into one rating per model. The README reports 1,052 games between the 16 models released in 2026. The rules of the eval are frozen as protocol v17.

`main` is the original's history up to `1bc28fb`. By the fork's own rule it stays identical to the original's `main`. I had no copy of the original to compare it with, so check with `git fetch upstream`.

### How it fits together

| Path | What it holds |
|---|---|
| `clocktower/characters.py` | The Trouble Brewing characters, setups by table size, night order |
| `clocktower/state.py` | The Grimoire: registration, deaths, victory; the Storyteller's choices and their weights (`POLICY`) |
| `clocktower/game.py` | Setup, nights, days, nominations, votes |
| `clocktower/prompts.py`, `schema.py` | The player prompt and the fixed output format |
| `clocktower/llm.py`, `agents.py`, `probe.py` | Model conversations, prices and the spend ledger; seats; belief probes |
| `clocktower/tournament.py`, `supervise.py`, `allocate.py` | Plans, the parallel launcher, batch health, where to spend extra games |
| `clocktower/ratings.py`, `analyze.py`, `report.py` | The rating fit, win rates and probe scores, batch reports |
| `clocktower/web.py`, `table/`, `watch.py`, `viewer/`, `export.py` | The table for human players, the spectator app, the leaderboard site |
| `experiments/`, `games/` | Experiment plans; each game's `config.json` and `result.json` (full logs are in a public dataset) |
| `docs/` | `PROTOCOL.md` (v17), protocol history, findings, rating data |
| `tests/` | Unit tests, no paid calls |

### How to run and test it

Taken from the README. Not run for this guide.

```sh
python -m venv .venv && . .venv/bin/activate     # Python 3.11+
pip install -e '.[dev]'
python -m unittest discover -s tests             # rules, Storyteller and engine tests; no API calls
python -m clocktower run --model random --seed 1 --out games/demo/random   # a free game with random bots
python -m clocktower replay games/demo/random
python -m clocktower watch                       # spectator app on port 8800
python -m clocktower play                        # a table for people and bots on port 8765
```

Games between real models need `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` and cost money. Spend is capped by `--budget`.

### State

A published, working benchmark, for Trouble Brewing only. A change to how it plays needs a proposal and a version bump, as `CONTRIBUTING.md` explains.

## Live branches

### `claude/great-thompson-4ej047`

**Live.** Last commit 26 December 2026, 02:06 UTC (`67355b3`). 92 ahead of `main`, 0 behind. Forked from the original at `9fa9773` (5 November 2026) and brought up to `1bc28fb` on 26 December. 115 files changed: about 375,000 lines added, of which about 330,000 are recorded replay fingerprints.

**What it adds**

- **Scripts.** A game plays a script in the official JSON format, chosen with `--script`; the default is still Trouble Brewing. Real custom scripts load, including odd spellings of ids. Homebrew characters are reported as not built. Travellers, Fabled and Loric are listed but not played.
- **All 138 regular characters.** Each character is now an entry with hooks; the branch's own rule is that the game loop never tests a character's name. They live in `characters.py` (Trouble Brewing), `bmr.py` (Bad Moon Rising), `snv.py` (Sects & Violets), and `carousel.py`, `carousel2.py` to `carousel6.py` and `carousel_extra.py` (the experimental characters, called "carousel" throughout). The official jinxes between them are declared there too.
- **Five characters that can be taken out.** Lil' Monsta, the Atheist, the Wizard, Legion and Riot are in `carousel_extra.py`. Switch any of them off with `CLOCKTOWER_WITHOUT=<id>` or `--without <id>`, or delete its section and listed files.
- **A Storyteller judge** (`judge.py`, `--judge`). Code lists the legal choices, the judge ranks them, code picks. Modes are `scripted` (the default, as before), `rules` (free and deterministic), `dry-run` and `model` (paid, opt-in). It reads notes on each script in `clocktower/data/storyteller/`.
- **Replay fingerprints** (`fingerprint.py`). 1,100 recorded random-bot games per script, replayed to show that a change left play alone.
- **A fuzzer** (`fuzz.py`). It plays random scripts and checks the game's invariants after each step.
- **Pinned official data** in `clocktower/data/official/`: roles, night order and jinxes from the publisher's files for toolmakers, with the source and terms in `SOURCE.md`.
- **The official worked examples as tests** in `tests/examples/`.

**Where to read about it**

| File | What it is |
|---|---|
| `FORK.md` | The ledger: every group of changes, its commits, its evidence, and the pull request it could become |
| `docs/readiness.md` | What each batch built, and what is still missing |
| `docs/open-decisions.md` | Design questions that are not settled |
| `docs/bmr-rulings.md`, `snv-rulings.md`, `carousel-rulings.md` | Every place the official text left a question open, and the reading the engine uses |
| `docs/examples-findings.md` | Where the engine and the official examples differ |
| `docs/interaction-findings.md`, `fuzz-matrix.md`, `state-machines.md` | What the fuzzer found, its coverage, and an audit of state that moves through phases |
| `docs/review/` | The open rulings rewritten to be gone through by voice |

**State.** The branch records that every script made only of official characters plays to the end with random bots: all 13 of the Carousel Script Collection and 13 of the 16 World Championship 2025 scripts. It also records that all 1,100 Trouble Brewing fingerprints stay identical, so the published protocol should play as before. `docs/readiness.md` lists test counts of about 1,400 from November. I did not run anything.

Extra commands on this branch, not run for this guide:

```sh
python -m clocktower fingerprint --check             # does play still match the recorded games?
python -m clocktower smoke --script bmr              # random-bot games of one script
python -m clocktower fuzz run --games 10000 --out /tmp/fuzz
python -m unittest discover -s tests/examples        # the official examples only
```

**What the branch says is left**

- How to score a game in which a seat changes team (the Goon, the Snake Charmer and others). It has to be settled before the first rated game beyond Trouble Brewing.
- Which model judges, and whether a judge may help the weaker team in rated games.
- The browser table, the ratings and the analysis know only Trouble Brewing.
- The rulings documents are written for review: the readings are the engine's choices until confirmed.
- Tests where the engine differs from an official example are skipped on purpose, each with a written finding.
- Travellers, Fabled, Loric and homebrew are not played.

**Before merging.** It does not belong in `main`, which mirrors the original. `FORK.md` plans it as nine pull requests, says which need an issue first, and marks all of them "Local".

## Skipped branches

| Branch | Why skipped | Where its work is now |
|---|---|---|
| `claude/project-thread-niyx1a` | **Merged.** 91 ahead of `main`, 0 behind, tip `32fb8fb` (26 December). It added one thing: the merge of the original's latest 89 commits into the fork | All of it is in `claude/great-thompson-4ej047`, through pull request 1. The two branches have identical files; great-thompson has one more commit, the merge itself |

## Worth a look

- **The default branch hides the fork.** A visitor sees the original's README and nothing about the extra characters. `FORK.md` and `docs/readiness.md` are the pages to link to.
- **The README on the work branch is mostly the original's.** It still introduces the project as Trouble Brewing only. It got a new repository map but no mention of `--script`, `--judge`, the fuzzer or the added scripts.
- **`docs/readiness.md` has old text.** The heading "Custom scripts" keeps each batch's notes as written, so early sections call characters missing that later sections build. Read it from the end.
- **`claude/project-thread-niyx1a` can go** whenever convenient. Nothing is only there.
