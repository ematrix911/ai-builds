# One agent or three helper agents? (AI Works test)

The same job, given twice to Claude Code. Run A used one agent. Run B had one extra sentence telling it to split the work between helper agents (sub-agents). Both runs were recorded for real.

| | Run A: one agent | Run B: 3 helper agents |
|---|---|---|
| Claude Code's own timer | 1 min 14 s | 1 min 53 s |
| Checks passed (of 11) | 11 | 11 |

On this small job the helpers added time, not quality.

## Limits (please read)
- One job, one run each. Bigger projects, or other runs of the same job, may give different results.
- No cost or token comparison is claimed.
- The judge was written before the runs and is the same for both.

## Files
- `PROMPT.md`: the job given to both runs (Run B added: "Split the work between helper agents (sub-agents) that work at the same time, for example one for the parser and rules, one for the report and HTML output, one for the tests, then combine the pieces and make sure everything passes.")
- `judge/`: the 11 checks. Run `python judge/check.py run-a-one-agent` or `run-b-three-helpers` from this folder.
- `run-a-one-agent/`, `run-b-three-helpers/`: the files exactly as Claude Code produced them.

Channel: MadeInMinutes on YouTube (@MadeInMinutesAI). MIT licence.
