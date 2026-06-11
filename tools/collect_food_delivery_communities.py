import csv
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urljoin

import requests
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"
OUT.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 MS-AI-course-research/1.0"}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def stable_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="ignore")).hexdigest()[:16]


def clean(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def write_csv(path: Path, rows):
    if not rows:
        return
    fieldnames = sorted(set().union(*(row.keys() for row in rows)))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def fetch(url: str, timeout=25):
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    return response


def collect_reddit(target=360):
    subreddits = [
        "doordash",
        "UberEATS",
        "grubhub",
        "deliveroo",
        "DoorDashDrivers",
        "UberEatsDrivers",
        "postmates",
        "couriersofreddit",
    ]
    rows = []
    seen = set()
    per_subreddit = max(1, target // len(subreddits))

    for subreddit in subreddits:
        subreddit_rows = 0
        url = f"https://old.reddit.com/r/{subreddit}/new/"
        pages = 0
        while url and len(rows) < target and subreddit_rows < per_subreddit and pages < 8:
            pages += 1
            try:
                html = fetch(url).text
            except Exception as exc:
                rows.append(
                    {
                        "source": "reddit",
                        "platform_section": subreddit,
                        "record_type": "fetch_error",
                        "record_id": stable_id(url),
                        "url": url,
                        "created_at": "",
                        "score": "",
                        "comments_count": "",
                        "title": "",
                        "text": f"FETCH_ERROR: {exc}",
                        "collected_at": now_iso(),
                    }
                )
                break
            soup = BeautifulSoup(html, "lxml")
            for thing in soup.select("div.thing"):
                post_id = thing.get("data-fullname") or ""
                title_el = thing.select_one("a.title")
                if not title_el:
                    continue
                title = clean(title_el.get_text(" ", strip=True))
                href = title_el.get("href", "")
                permalink_el = thing.select_one("a.comments")
                permalink = urljoin("https://old.reddit.com", permalink_el.get("href", href)) if permalink_el else urljoin("https://old.reddit.com", href)
                if permalink in seen:
                    continue
                seen.add(permalink)
                time_el = thing.select_one("time")
                score_el = thing.select_one(".score.unvoted")
                comments_el = thing.select_one("a.comments")
                post_text = ""
                comment_texts = []
                try:
                    post_html = fetch(permalink).text
                    psoup = BeautifulSoup(post_html, "lxml")
                    post_body = psoup.select_one("div.thing.link .usertext-body")
                    post_text = clean(post_body.get_text(" ", strip=True)) if post_body else ""
                    for comment in psoup.select("div.comment")[:3]:
                        cid = comment.get("data-fullname") or ""
                        body = comment.select_one(".usertext-body")
                        text = clean(body.get_text(" ", strip=True)) if body else ""
                        if text and len(text) >= 25:
                            comment_texts.append((cid, text))
                    time.sleep(0.15)
                except Exception:
                    pass

                rows.append(
                    {
                        "source": "reddit",
                        "platform_section": subreddit,
                        "record_type": "post",
                        "record_id": stable_id(post_id or permalink),
                        "url": permalink,
                        "created_at": time_el.get("datetime", "") if time_el else "",
                        "score": clean(score_el.get_text(" ", strip=True)) if score_el else "",
                        "comments_count": clean(comments_el.get_text(" ", strip=True)) if comments_el else "",
                        "title": title,
                        "text": post_text,
                        "collected_at": now_iso(),
                    }
                )
                subreddit_rows += 1
                for cid, text in comment_texts:
                    if len(rows) >= target or subreddit_rows >= per_subreddit:
                        break
                    rows.append(
                        {
                            "source": "reddit",
                            "platform_section": subreddit,
                            "record_type": "comment",
                            "record_id": stable_id(cid or (permalink + text[:80])),
                            "url": permalink,
                            "created_at": "",
                            "score": "",
                            "comments_count": "",
                            "title": title,
                            "text": text,
                            "collected_at": now_iso(),
                        }
                    )
                    subreddit_rows += 1
                if len(rows) >= target or subreddit_rows >= per_subreddit:
                    break
            next_el = soup.select_one("span.next-button a")
            url = next_el.get("href") if next_el else None
            time.sleep(0.35)
    return rows[:target]


def parse_dc_search_item(item):
    link = item.find("a", href=True)
    if not link:
        return None
    href = link["href"]
    text = clean(item.get_text(" ", strip=True))
    title = clean(link.get_text(" ", strip=True))
    return href, title, text


def collect_dcinside(target=360):
    queries = ["배달앱", "요기요", "배달의민족", "배민", "쿠팡이츠", "배달비", "무료배달", "배달 리뷰", "배달 주문"]
    rows = []
    seen = set()
    per_query = max(1, target // len(queries))
    for query in queries:
        query_rows = 0
        encoded = quote(query)
        for page in range(1, 18):
            if len(rows) >= target or query_rows >= per_query:
                break
            url = f"https://search.dcinside.com/post/p/{page}/q/{encoded}"
            if page == 1:
                url = f"https://search.dcinside.com/post/q/{encoded}"
            try:
                html = fetch(url).text
            except Exception:
                break
            soup = BeautifulSoup(html, "lxml")
            items = soup.select(".sch_result_list li")
            if not items:
                break
            for item in items:
                parsed = parse_dc_search_item(item)
                if not parsed:
                    continue
                href, title, snippet = parsed
                if href in seen:
                    continue
                seen.add(href)
                full_text = ""
                created_at = ""
                try:
                    detail = fetch(href).text
                    dsoup = BeautifulSoup(detail, "lxml")
                    title_el = dsoup.select_one(".title_subject")
                    if title_el:
                        title = clean(title_el.get_text(" ", strip=True))
                    body_el = dsoup.select_one(".write_div") or dsoup.select_one(".writing_view_box") or dsoup.select_one(".gallview_contents")
                    full_text = clean(body_el.get_text(" ", strip=True)) if body_el else ""
                    date_el = dsoup.select_one(".gall_date")
                    created_at = date_el.get("title") or clean(date_el.get_text(" ", strip=True)) if date_el else ""
                    time.sleep(0.12)
                except Exception:
                    pass
                rows.append(
                    {
                        "source": "dcinside",
                        "platform_section": "search_post",
                        "record_type": "post",
                        "query": query,
                        "record_id": stable_id(href),
                        "url": href,
                        "created_at": created_at,
                        "title": title,
                        "text": full_text or snippet,
                        "snippet": snippet,
                        "collected_at": now_iso(),
                    }
                )
                query_rows += 1
                if len(rows) >= target or query_rows >= per_query:
                    break
            time.sleep(0.25)
    return rows[:target]


def main():
    manifest = {
        "collected_at": now_iso(),
        "privacy_note": "Public pages only. User names, profile images, and account identifiers are intentionally not stored.",
        "sources": {},
    }

    reddit_rows = collect_reddit()
    write_csv(OUT / "community_reddit_food_delivery.csv", reddit_rows)
    (OUT / "community_reddit_food_delivery.json").write_text(json.dumps(reddit_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["sources"]["reddit"] = {"rows": len(reddit_rows)}
    print(f"reddit: {len(reddit_rows)} rows")

    dc_rows = collect_dcinside()
    write_csv(OUT / "community_dcinside_food_delivery.csv", dc_rows)
    (OUT / "community_dcinside_food_delivery.json").write_text(json.dumps(dc_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["sources"]["dcinside"] = {"rows": len(dc_rows)}
    print(f"dcinside: {len(dc_rows)} rows")

    combined = reddit_rows + dc_rows
    write_csv(OUT / "community_reddit_dcinside_combined.csv", combined)
    (OUT / "community_reddit_dcinside_combined.json").write_text(json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["combined_rows"] = len(combined)
    (OUT / "manifest_communities.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"combined communities: {len(combined)} rows")


if __name__ == "__main__":
    main()
