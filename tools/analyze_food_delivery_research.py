import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"


THEMES = {
    "price_promo_fee": [
        "배달비", "무료배달", "할인", "쿠폰", "포인트", "적립", "비싸", "가격", "요금", "수수료", "최소주문", "혜택", "이벤트", "와우",
        "fee", "fees", "price", "expensive", "discount", "coupon", "promo", "promotion", "deal", "charged", "charge", "tip", "membership",
    ],
    "delivery_reliability": [
        "늦", "지연", "시간", "도착", "배달완료", "기사", "라이더", "오배송", "누락", "식었", "차갑", "주소",
        "late", "delay", "driver", "dasher", "delivered", "delivery", "missing", "wrong address", "cold", "tracking", "eta", "map",
    ],
    "refund_support_cancel": [
        "환불", "취소", "고객센터", "상담", "문의", "보상", "컴플레인", "처리", "거절",
        "refund", "support", "customer service", "cancel", "cancelled", "credit", "chargeback", "complaint", "help",
    ],
    "app_payment_bug": [
        "오류", "결제", "로그인", "업데이트", "로딩", "튕", "버그", "카드", "인증", "쿠폰 적용", "앱",
        "app", "bug", "crash", "update", "login", "payment", "checkout", "card", "code", "error", "won't", "cant", "can't",
    ],
    "discovery_recommendation": [
        "추천", "검색", "필터", "메뉴", "카테고리", "정렬", "고르", "뭐 먹", "오늘", "선택",
        "recommend", "recommendation", "search", "filter", "menu", "category", "choose", "decide", "suggest", "option",
    ],
    "review_quality_trust": [
        "리뷰", "평점", "맛", "위생", "사진", "가게", "매장", "사장", "품절", "양", "신뢰",
        "review", "rating", "restaurant", "quality", "food", "portion", "fake", "photo", "picture", "trust", "order accuracy",
    ],
    "membership_subscription": [
        "멤버십", "구독", "와우", "네이버", "배민클럽", "요기패스",
        "membership", "subscription", "dashpass", "uber one", "grubhub+", "prime",
    ],
}


def load_json(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def classify(text):
    t = (text or "").lower()
    hits = []
    for theme, words in THEMES.items():
        if any(w.lower() in t for w in words):
            hits.append(theme)
    return hits or ["other"]


def summarize_rows(rows, source_label, app_field=None):
    theme_counts = Counter()
    rating_by_theme = defaultdict(list)
    source_counts = Counter()
    examples = defaultdict(list)
    for r in rows:
        text = r.get("text") or ""
        label = r.get(app_field) if app_field else r.get("platform_section", source_label)
        source_counts[label] += 1
        themes = classify(text + " " + (r.get("title") or ""))
        for theme in themes:
            theme_counts[theme] += 1
            if r.get("rating") not in (None, ""):
                try:
                    rating_by_theme[theme].append(float(r["rating"]))
                except Exception:
                    pass
            if len(examples[theme]) < 5 and len(text) > 20:
                examples[theme].append({
                    "source": source_label,
                    "section": label,
                    "rating": r.get("rating", ""),
                    "title": r.get("title", ""),
                    "text": text[:240],
                    "url": r.get("url", ""),
                })
    avg_rating = {
        k: round(sum(v) / len(v), 2)
        for k, v in rating_by_theme.items()
        if v
    }
    return {
        "rows": len(rows),
        "source_counts": dict(source_counts),
        "theme_counts": dict(theme_counts.most_common()),
        "avg_rating_by_theme": avg_rating,
        "examples": examples,
    }


def write_theme_csv(rows, path):
    out_rows = []
    for r in rows:
        text = r.get("text") or ""
        themes = classify(text + " " + (r.get("title") or ""))
        nr = dict(r)
        nr["themes"] = "|".join(themes)
        out_rows.append(nr)
    if out_rows:
        fields = sorted(set().union(*(row.keys() for row in out_rows)))
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(out_rows)


def main():
    google = load_json("google_play_all_reviews.json")
    reddit = load_json("community_reddit_food_delivery.json")
    dc = load_json("community_dcinside_food_delivery.json")

    reddit = [r for r in reddit if r.get("record_type") != "fetch_error"]
    all_rows = []
    for r in google:
        rr = dict(r)
        rr["dataset_group"] = "google_play"
        all_rows.append(rr)
    for r in reddit:
        rr = dict(r)
        rr["dataset_group"] = "reddit"
        all_rows.append(rr)
    for r in dc:
        rr = dict(r)
        rr["dataset_group"] = "dcinside"
        all_rows.append(rr)

    summary = {
        "coverage": {
            "google_play_total": len(google),
            "google_play_by_app": dict(Counter(r["app_name"] for r in google)),
            "reddit_total": len(reddit),
            "reddit_by_section": dict(Counter(r.get("platform_section", "") for r in reddit)),
            "dcinside_total": len(dc),
            "dcinside_by_query": dict(Counter(r.get("query", "") for r in dc)),
            "x_total": 0,
            "threads_total": 0,
            "x_threads_blocker": "No X/Threads authenticated search backend or Apify token available; public HTML did not include searchable result content.",
        },
        "google_play": summarize_rows(google, "google_play", "app_name"),
        "reddit": summarize_rows(reddit, "reddit"),
        "dcinside": summarize_rows(dc, "dcinside"),
        "combined": summarize_rows(all_rows, "combined"),
    }

    (OUT / "analysis_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    write_theme_csv(all_rows, OUT / "all_collected_with_themes.csv")

    lines = []
    lines.append("# Food Delivery App User Needs Research")
    lines.append("")
    lines.append("## Coverage")
    for k, v in summary["coverage"].items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## Combined Theme Counts")
    for theme, count in summary["combined"]["theme_counts"].items():
        lines.append(f"- {theme}: {count}")
    lines.append("")
    lines.append("## Google Play Theme Counts")
    for theme, count in summary["google_play"]["theme_counts"].items():
        avg = summary["google_play"]["avg_rating_by_theme"].get(theme, "")
        lines.append(f"- {theme}: {count} (avg rating {avg})")
    lines.append("")
    lines.append("## Reddit Theme Counts")
    for theme, count in summary["reddit"]["theme_counts"].items():
        lines.append(f"- {theme}: {count}")
    lines.append("")
    lines.append("## DCInside Theme Counts")
    for theme, count in summary["dcinside"]["theme_counts"].items():
        lines.append(f"- {theme}: {count}")
    (OUT / "analysis_summary.md").write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(summary["coverage"], ensure_ascii=False, indent=2))
    print("combined themes:", summary["combined"]["theme_counts"])


if __name__ == "__main__":
    main()
