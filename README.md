# AI Builds

Games and 3D scenes that Claude Code built from plain-English prompts, one folder per YouTube Short on the MadeInMinutes channel. Each folder has `index.html` (prompt 1), `v2.html` (prompt 2) and `v3.html` (prompt 3). Every file is a single page using three.js from a CDN (or plain canvas). No build step.

| # | Folder | What it is | Build times |
|---|---|---|---|
| 1 | `01-bird` | One-button bird game | 24 s, 36 s, 31 s |
| 2 | `02-city` | 3D city driving game | 8 min 48 s, 5 min 26 s, about 2 min |
| 3 | `03-solar-system` | 3D solar system | 59 s, 1 min 59 s, 50 s |
| 4 | `04-football` | 3D penalty shootout | 4 min 50 s, 2 min 43 s, 1 min 43 s |
| 5 | `05-gold-tracker` | Live gold price tracker with dashboard and Telegram alert (AI Works #1) | 3 min 44 s, 40 s, 30 s |
| 6 | `06-ai-receptionist` | AI receptionist chat with bookings and Telegram alert (AI Works #2) | 3 min 41 s, 3 min 17 s, 51 s (+ one fix) |
| 7 | `07-one-agent-vs-three` | One agent vs three helper agents, same job (AI Works test) | 1 min 14 s vs 1 min 53 s, both 11/11 |

## Run one

Open a terminal in a folder and run `python -m http.server 8000`, then open `http://localhost:8000/v3.html`. Press **P** for the autopilot, **Shift** to boost where the game has it.

The exact prompts are in each Short's description (and in `PROMPTS.md` / `prompts.json` where present). These are the files exactly as Claude Code produced them, apart from the city game, where v2 and v3 include the fix for a black-box bug described in Short #2.

Channel: MadeInMinutes on YouTube (@MadeInMinutesAI). MIT licence.
