import time
import os
import random
from datetime import datetime
import pytz

from scraper import get_matches, get_stats
from model import goal_model
from telegram_bot import send

tz = pytz.timezone("Africa/Nairobi")

START_HOUR = int(os.getenv("START_HOUR", 7))
END_HOUR = int(os.getenv("END_HOUR", 12))

ALERTED = set()


def within_window():
    now = datetime.now(tz)
    return START_HOUR <= now.hour < END_HOUR


while True:

    if not within_window():
        print("Outside run window")
        time.sleep(300)
        continue

    print("Scanning matches")

    matches = get_matches()

    print("Matches:", len(matches))

    for m in matches:

        minute = m.get("minute", 0)

        if minute < 50 or minute > 75:
            continue

        match_id = m["id"]

        if match_id in ALERTED:
            continue

        stats = get_stats(match_id)

        score = goal_model(stats)

        if score > 0.75:

            msg = f"""
Goal Pressure {score:.2f}

{m['home']} vs {m['away']}
Minute {minute}
Score {m['score']}
"""

            print("ALERT")

            send(msg)

            ALERTED.add(match_id)

        time.sleep(random.randint(2,5))

    time.sleep(random.randint(90,150))