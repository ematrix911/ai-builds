# 06 AI receptionist (AI Works #2)

A chat receptionist for a **fictional** dental clinic, built by Claude Code from three prompts plus one fix (`PROMPTS.md`). Python standard library only.

- `clinic.json` is the clinic's facts (made up). The receptionist answers only from this file; if it doesn't know, it says the team will call back.
- `server.py` serves the chat page (`index.html`) and the booking list (`admin.html`, this computer only), calls the Gemini API, saves bookings to `bookings.json` and can send a Telegram message for each booking.
- Run: set `GEMINI_API_KEY` (and optionally `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`), then `python server.py` and open `http://localhost:8000`. Keys are never printed.

**Honest limits:** for services that are not in `clinic.json` (for example implants or braces) it can say "we do not offer" instead of "I don't know". Review the wording and test it before using it for a real business. Gemini model names change; if you see a "model is no longer available" error, update `MODEL` in `server.py`.

Files are exactly as Claude Code produced them. MIT licence.
