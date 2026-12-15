# AI Works #2: AI receptionist

Build times (Claude Code): prompt 1 = 3 min 41 s, prompt 2 = 3 min 17 s, prompt 3 = 51 s. Then one fix prompt (under a minute): the model named in prompt 1 (gemini-2.5-flash) had been retired, so I pasted Google's error and Claude Code switched `server.py` to gemini-3.5-flash-lite.

## Prompt 1

Build an AI receptionist chat page for a small dental clinic. The file clinic.json in this folder has the clinic's hours, services and prices. Write server.py using only the Python standard library: it serves index.html, a clean chat page that looks good on a phone, and a /chat endpoint that sends the conversation and the contents of clinic.json to the Gemini API (model gemini-2.5-flash, key from the GEMINI_API_KEY environment variable, never print it). The receptionist must answer only from clinic.json. If the answer is not in clinic.json it must say the team will call back, and never invent prices or hours. Don't open a browser, I will test it myself.

## Prompt 2

Now add booking. When a customer wants an appointment, the receptionist asks for their name, phone number and preferred day and time, then confirms. Save every booking to bookings.json with a timestamp, and add admin.html that lists all bookings, newest first. Don't open a browser, I will test it myself.

## Prompt 3

Add Telegram notifications to server.py: when a new booking is saved, send me a Telegram message with the customer's name, phone number and requested time. Read TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from environment variables and never print the token.

## Fix prompt

The chat fails. Google's API returns this error: models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite. Fix it.

