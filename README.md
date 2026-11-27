# Spare Tokens

**Use the Claude quota you would otherwise lose at your weekly reset on small open problems.**

Unused quota is not carried over to the next week. This is a small client that runs from cron and, only during the last hours before your weekly usage reset, lets Claude Code work on an open problem. Every result is checked by a deterministic verifier. Improvements become pull requests, failures become notes, and both are kept here so nobody pays for the same dead end twice.

Status: **v0, small experiment.** The only goal right now is to see whether a few people find this useful. If you do, say so in the [I'm in](../../issues/1) issue, even before installing anything.

## Install (5 minutes)

Requirements: Python 3.9+, git, the `claude` CLI logged in with your Pro/Max plan. Optional: `gh` logged in, to open pull requests automatically.

```bash
git clone https://github.com/CoupventDesGraviers/spare-tokens.git ~/spare-tokens
cd ~/spare-tokens
python3 spare.py init --repo ~/spare-tokens --reset "fri 23:00"   # your reset, from Settings > Usage
python3 spare.py status
python3 spare.py tick --dry-run                                 # see what it would do
python3 spare.py cron                                           # prints the line to add with crontab -e
```

Defaults: donate during the last 6 hours before reset, at most 3 runs of 30 minutes per week. Change with `--window-hours`, `--max-runs`, `--run-minutes`. `python3 spare.py --help` lists everything.

## Before you install, read this

- **Usage credits.** If you enabled paid usage credits (extra usage) on your plan, a run that goes past your included limit may be billed. Disable them, or keep the budget small. The client stops for the week as soon as it sees a limit error.
- **It runs code on your machine.** Claude may only read and write files in a temporary copy of the problem and run `python3`, but Python can do anything. Problems come from the `main` branch of this repository, where every change is reviewed. If that is not enough for you, run it in a container or a VM.
- **Your account stays yours.** Nothing is shared: the client runs locally with your own login, and only verified results and notes leave your machine, as public pull requests under your GitHub name.
- **Weekly reset time.** v0 does not read your usage. You give it your reset day and hour, as shown in Settings > Usage. If your reset moves, run `init` again.

## How a contribution is judged

The CI (`scripts/check_pr.py`) accepts a pull request only if it changes nothing but `problems/*/results/*.json` and `problems/*/NOTES.md`, every changed result strictly beats the current one according to the problem's own verifier (taken from `main`, never from the PR), and notes are appended, never edited. Better results are never overwritten by worse ones.

## Problems

| Problem | Instances | Score |
|---|---|---|
| [Tammes 3D](problems/tammes-3d/) | N = 48, 72, 96, 120 | min angle, maximize |

To propose a problem: open an issue with a statement, a deterministic verifier, and a starting result.

## Licenses

Code: MIT. Results and notes: CC0 (public domain). Not affiliated with Anthropic. Background and longer-term ideas: [the-seed](https://github.com/CoupventDesGraviers/the-seed).
