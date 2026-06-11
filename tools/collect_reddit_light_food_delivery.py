import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"
OUT.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 MS-AI-course-research/1.0"}
SUBREDDITS = [
    "doordash",
    "UberEATS",
    "grubhub",
    "deliveroo",
    "DoorDashDrivers",
    "UberEatsDrivers",
    "postmates",
    "couriersofreddit",
]


def stable_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="ignore")).hexdigest()[:16]


def clean(text: str) -> str:
    return " ".join((text or "").split())


def fetch(url):
    for attempt in range(4):
        response = requests.get(url, headers=HEADERS, timeout=25)
        if response.status_code == 429:
            time.sleep(20 + attempt * 15)
            continue
        response.raise_for_status()
        return response.text
    response.raise_for_status()


def collect(target=360):
    rows = []
    seen = set()
    per_sub = max(45, target // len(SUBREDDITS))
    for subreddit in SUBREDDITS:
        url = f"https://old.reddit.com/r/{subreddit}/new/"
        local_count = 0
        pages = 0
        while url and local_count < per_sub and len(rows) < target and pages < 6:
            pages += 1
            try:
                html = fetch(url)
            except Exception as exc:
                print(f"skip {subreddit}: {exc}")
                break
            soup = BeautifulSoup(html, "lxml")
            for thing in soup.select("div.thing"):
                title_el = thing.select_one("a.title")
                if not title_el:
                    continue
                permalink_el = thing.select_one("a.comments")
                href = permalink_el.get("href") if permalink_el else title_el.get("href", "")
                permalink = urljoin("https://old.reddit.com", href)
                if permalink in seen:
                    continue
                seen.add(permalink)
                time_el = thing.select_one("time")
                score_el = thing.select_one(".score.unvoted")
                comments_el = thing.select_one("a.comments")
                title = clean(title_el.get_text(" ", strip=True))
                rows.append(
                    {
                        "source": "reddit",
                        "platform_section": subreddit,
                        "record_type": "post_listing",
                        "record_id": stable_id(permalink),
                        "url": permalink,
                        "created_at": time_el.get("datetime", "") if time_el else "",
                        "score": clean(score_el.get_text(" ", strip=True)) if score_el else "",
                        "comments_count": clean(comments_el.get_text(" ", strip=True)) if comments_el else "",
                        "title": title,
                        "text": title,
                        "collected_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
                local_count += 1
                if local_count >= per_sub or len(rows) >= target:
                    break
            next_el = soup.select_one("span.next-button a")
            url = next_el.get("href") if next_el else None
            time.sleep(2.5)
    return rows[:target]


def write_csv(path, rows):
    if not rows:
        return
    fields = sorted(set().union(*(r.keys() for r in rows)))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = collect()
    write_csv(OUT / "community_reddit_food_delivery.csv", rows)
    (OUT / "community_reddit_food_delivery.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"reddit_light: {len(rows)} rows")


if __name__ == "__main__":
    main()
