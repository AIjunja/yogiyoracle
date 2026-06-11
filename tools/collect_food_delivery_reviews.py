import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from google_play_scraper import Sort, reviews


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"
OUT.mkdir(parents=True, exist_ok=True)

APPS = {
    "yogiyo": {
        "display_name": "요기요",
        "package": "com.fineapp.yogiyo",
    },
    "baemin": {
        "display_name": "배달의민족",
        "package": "com.sampleapp",
    },
    "coupang_eats": {
        "display_name": "쿠팡이츠",
        "package": "com.coupang.mobile.eats",
    },
}


def stable_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="ignore")).hexdigest()[:16]


def collect_app(app_key: str, meta: dict, target: int = 360):
    all_rows = []
    token = None
    while len(all_rows) < target:
        batch, token = reviews(
            meta["package"],
            lang="ko",
            country="kr",
            sort=Sort.NEWEST,
            count=min(200, target - len(all_rows)),
            continuation_token=token,
        )
        if not batch:
            break
        for item in batch:
            content = (item.get("content") or "").strip()
            if not content:
                continue
            review_id = item.get("reviewId") or f'{meta["package"]}:{item.get("at")}:{content}'
            at = item.get("at")
            all_rows.append(
                {
                    "source": "google_play",
                    "app_key": app_key,
                    "app_name": meta["display_name"],
                    "package": meta["package"],
                    "record_id": stable_id(review_id),
                    "rating": item.get("score"),
                    "thumbs_up": item.get("thumbsUpCount"),
                    "review_created_at": at.isoformat() if hasattr(at, "isoformat") else str(at),
                    "app_version": item.get("reviewCreatedVersion"),
                    "text": content,
                    "collected_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        if token is None:
            break
    return all_rows[:target]


def write_csv(path: Path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    manifest = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "privacy_note": "Public reviews only. User names, profile images, and direct account identifiers are intentionally not stored.",
        "apps": {},
    }
    combined = []
    for app_key, meta in APPS.items():
        rows = collect_app(app_key, meta)
        combined.extend(rows)
        csv_path = OUT / f"google_play_{app_key}_reviews.csv"
        json_path = OUT / f"google_play_{app_key}_reviews.json"
        write_csv(csv_path, rows)
        json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        manifest["apps"][app_key] = {
            "display_name": meta["display_name"],
            "package": meta["package"],
            "rows": len(rows),
            "csv": str(csv_path),
            "json": str(json_path),
        }
        print(f'{app_key}: {len(rows)} rows')

    write_csv(OUT / "google_play_all_reviews.csv", combined)
    (OUT / "google_play_all_reviews.json").write_text(
        json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    manifest["combined_rows"] = len(combined)
    (OUT / "manifest_google_play.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"combined: {len(combined)} rows")


if __name__ == "__main__":
    main()
