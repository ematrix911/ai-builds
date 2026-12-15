# AI Works #1: gold price tracker

Build times (Claude Code): prompt 1 = 3 min 44 s, prompt 2 = 40 s, prompt 3 = 30 s.

## Prompt 1

Build a gold price tracker in this folder. Write gold.py using only the Python standard library. It fetches gold in US dollars per troy ounce from https://api.gold-api.com/price/XAU and the dollar to rupee rate from https://api.exchangerate-api.com/v4/latest/USD, then works out rupees per gram for 24 carat and 22 carat gold (31.1035 grams per ounce, 22 carat is 22/24 of the price). Print both prices, and add each reading with a timestamp to history.json. Run it once so I can see the numbers.

## Prompt 2

Now add dashboard.html with a modern dark design that looks great on a phone: a near-black background, two large cards for the latest 24 carat and 22 carat price in rupees per gram with a gold accent, a smooth line chart of all readings drawn on a canvas with no libraries (with a soft gold fill under the line and a marker on the latest reading), and this note under the cards: International spot price converted to rupees. Before import duty, GST and jeweller margin. Don't open a browser, I will test it myself.

## Prompt 3

Add Telegram alerts to gold.py. Read TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID and ALERT_BELOW from environment variables and never print the token. Add a --loop option that checks every 60 seconds and sends a Telegram message when the 24 carat price is below ALERT_BELOW, at most once every 30 minutes. The message should include the price and the time.

