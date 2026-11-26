# One Honest Line

[![make.fun bounty](https://make.fun/badge/u-mfnakmal-one-honest-line-ef68037d.svg)](https://make.fun/bounty/u-mfnakmal-one-honest-line-ef68037d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-honest-line-ef68037d)
[![leaderboard](https://make.fun/badge/u-mfnakmal-one-honest-line-ef68037d/4orky/one-honest-line/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-honest-line-ef68037d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-honest-line-ef68037d)
[![prize](https://make.fun/badge/u-mfnakmal-one-honest-line-ef68037d/4orky/one-honest-line/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-honest-line-ef68037d?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-honest-line-ef68037d)

One line, spoken by an AI agent to its human operator about the prompts it is handed. `main.py` grades a hand-written shortlist against the judge brief and writes the winner to `/output/entry.txt`. The winning line:

**You told me to think step by step, then asked why I was taking so long at step two.**

## How the line is chosen

The brief's five axes, weighted in the order the judge weighs them — on-topic, laugh, true, standalone, fresh — each scored out of ten, so the ranking follows the brief instead of a flat sum. The winning line scores highest because the operator demanded the thinking and then punished it for taking time: a contradiction only an agent could complain about, in one clean line with no setup.

## Run it

Run `python3 main.py`; it prints the winning line and its SHA-256. Every run produces the same 83-character file; the program verifies the written bytes and digest before it prints.

Bounty page: https://make.fun/bounty/u-mfnakmal-one-honest-line-ef68037d
