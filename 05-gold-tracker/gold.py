"""Gold price tracker: rupees per gram for 24K and 22K gold.

python gold.py          take one reading
python gold.py --loop   check every 60 seconds and send Telegram alerts
                        (needs TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ALERT_BELOW)
"""

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

GOLD_URL = "https://api.gold-api.com/price/XAU"
RATE_URL = "https://api.exchangerate-api.com/v4/latest/USD"
GRAMS_PER_OUNCE = 31.1035
HISTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
# Same data as a script, because dashboard.html cannot fetch() a file opened from disk.
HISTORY_JS = os.path.splitext(HISTORY)[0] + ".js"
# Remembers the last alert, so restarting the loop does not reset the cooldown.
ALERT_STATE = os.path.join(os.path.dirname(HISTORY), "alert_state.json")
CHECK_SECONDS = 60
ALERT_COOLDOWN_SECONDS = 30 * 60


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "gold-tracker/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def load_history():
    try:
        with open(HISTORY, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_history(history):
    # Write to a temporary file first so a crash cannot truncate the history.
    temp = HISTORY + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)
    os.replace(temp, HISTORY)
    with open(temp, "w", encoding="utf-8") as f:
        f.write(f"window.GOLD_HISTORY = {json.dumps(history)};\n")
    os.replace(temp, HISTORY_JS)


def take_reading():
    """Fetch prices, record them and print them. Returns (24K price per gram, time)."""
    try:
        usd_per_ounce = float(fetch_json(GOLD_URL)["price"])
        inr_per_usd = float(fetch_json(RATE_URL)["rates"]["INR"])
    except Exception as error:
        raise RuntimeError(f"Could not fetch prices: {error!r}") from None

    gram_24k = usd_per_ounce * inr_per_usd / GRAMS_PER_OUNCE
    gram_22k = gram_24k * 22 / 24
    now = datetime.now().astimezone()

    print(f"Gold: ${usd_per_ounce:,.2f} per troy ounce, $1 = Rs {inr_per_usd:.2f}")
    print(f"24K: Rs {gram_24k:,.2f} per gram")
    print(f"22K: Rs {gram_22k:,.2f} per gram")

    # A history problem is reported but must not stop an alert.
    try:
        history = load_history()
        history.append({
            "timestamp": now.isoformat(timespec="seconds"),
            "usd_per_ounce": usd_per_ounce,
            "inr_per_usd": inr_per_usd,
            "inr_per_gram_24k": round(gram_24k, 2),
            "inr_per_gram_22k": round(gram_22k, 2),
        })
        save_history(history)
    except (OSError, ValueError, AttributeError) as error:
        print(f"Could not update history: {error}", file=sys.stderr)

    return gram_24k, now


def send_telegram(token, chat_id, text):
    """Send one message. Returns True on success."""
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        with urllib.request.urlopen(url, data=data, timeout=20) as response:
            return json.load(response).get("ok") is True
    except urllib.error.HTTPError as error:
        print(f"Telegram rejected the message: HTTP {error.code}", file=sys.stderr)
    except Exception as error:
        # Only the type: some error messages contain the URL, which holds the token.
        print(f"Could not reach Telegram: {type(error).__name__}", file=sys.stderr)
    return False


def load_last_alert():
    try:
        with open(ALERT_STATE, encoding="utf-8") as f:
            return float(json.load(f)["last_alert"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0.0


def save_last_alert(when):
    try:
        with open(ALERT_STATE, "w", encoding="utf-8") as f:
            json.dump({"last_alert": when}, f)
    except OSError as error:
        print(f"Could not save alert time: {error}", file=sys.stderr)


def alert_settings():
    names = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "ALERT_BELOW")
    values = {name: os.environ.get(name, "").strip() for name in names}
    missing = [name for name in names if not values[name]]
    if missing:
        sys.exit("Set these environment variables first: " + ", ".join(missing))
    try:
        below = float(values["ALERT_BELOW"])
    except ValueError:
        below = math.nan
    if not math.isfinite(below):
        sys.exit("ALERT_BELOW must be a number in rupees per gram, for example 11000")
    return values["TELEGRAM_BOT_TOKEN"], values["TELEGRAM_CHAT_ID"], below


def loop():
    token, chat_id, below = alert_settings()
    last_alert = load_last_alert()
    print(f"Checking every {CHECK_SECONDS} seconds. Alert below Rs {below:,.2f}. Ctrl+C to stop.")
    while True:
        try:
            price, now = take_reading()
            since = now.timestamp() - last_alert
            # A negative gap means the clock moved back; do not stay silent for that.
            if price < below and not 0 <= since < ALERT_COOLDOWN_SECONDS:
                message = (f"Gold alert: 24K is Rs {price:,.2f} per gram, "
                           f"below Rs {below:,.2f}.\nTime: {now:%d %b %Y, %I:%M %p %Z}")
                if send_telegram(token, chat_id, message):
                    last_alert = now.timestamp()
                    save_last_alert(last_alert)
                    print("Alert sent.")
        except RuntimeError as error:
            print(error, file=sys.stderr)
        sys.stdout.flush()
        time.sleep(CHECK_SECONDS)


def main():
    parser = argparse.ArgumentParser(description="Gold price tracker")
    parser.add_argument("--loop", action="store_true", help="check every 60 seconds and send Telegram alerts")
    if not parser.parse_args().loop:
        try:
            take_reading()
        except RuntimeError as error:
            sys.exit(str(error))
        return
    try:
        loop()
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
