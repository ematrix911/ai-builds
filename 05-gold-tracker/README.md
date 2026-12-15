# 05 Gold tracker (AI Works #1)

A live gold price tracker that Claude Code built from three prompts (`PROMPTS.md`). Python standard library only.

- `gold.py` fetches gold in US dollars per ounce and the dollar to rupee rate, works out rupees per gram (24 carat and 22 carat) and saves each reading to `history.json` and `history.js`.
- `dashboard.html` is a dark phone-friendly dashboard with a chart. Open it with a local server (`python -m http.server 8000`) after running `python gold.py` at least once.
- `python gold.py --loop` checks every 60 seconds and sends a Telegram alert when the 24 carat price is below your level. Set the environment variables `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` and `ALERT_BELOW` first. The token is never printed.

**Honest note:** this is the international spot price converted to rupees. Your jeweller's rate also includes import duty, GST and margin, so it will be higher. It is not financial advice.

Files are exactly as Claude Code produced them. Run it yourself and check the numbers.
