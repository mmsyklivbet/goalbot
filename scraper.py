import os
import json
import random
from datetime import datetime

from scrapfly import ScrapflyClient, ScrapeConfig

client = ScrapflyClient(key=os.getenv("SCRAPFLY_KEY"))


def scrape(url):

    res = client.scrape(
        ScrapeConfig(
            url=url,
            asp=True,
            render_js=False,
            country=random.choice(["gb","de","nl","us"]),
            headers={
                "User-Agent": "Mozilla/5.0",
                "Referer": "https://www.sofascore.com/"
            }
        )
    )

    if res.status_code != 200:
        raise Exception(res.status_code)

    return json.loads(res.content)


# safer endpoint
def sofascore_matches():

    date = datetime.utcnow().strftime("%Y-%m-%d")

    url = f"https://www.sofascore.com/api/v1/sport/football/scheduled-events/{date}"

    data = scrape(url)

    matches = []

    for e in data.get("events", []):

        if e["status"]["type"] != "inprogress":
            continue

        matches.append({
            "id": e["id"],
            "home": e["homeTeam"]["name"],
            "away": e["awayTeam"]["name"],
            "minute": e["time"]["current"],
            "score": f"{e['homeScore']['current']}-{e['awayScore']['current']}"
        })

    return matches


def flashscore_matches():

    url = "https://d.flashscore.com/x/feed/f_1_-1_2_en_1"

    res = client.scrape(
        ScrapeConfig(url=url, asp=True)
    )

    text = res.content.decode()

    matches = []

    for line in text.split("\n"):

        if "~" not in line:
            continue

        parts = line.split("|")

        if len(parts) < 6:
            continue

        matches.append({
            "id": parts[0],
            "home": parts[2],
            "away": parts[3],
            "minute": 60,
            "score": parts[4]
        })

    return matches


def get_matches():

    try:
        return sofascore_matches()
    except:
        print("Sofascore blocked, using Flashscore")
        return flashscore_matches()


def get_stats(match_id):

    url = f"https://www.sofascore.com/api/v1/event/{match_id}/statistics"

    return scrape(url)