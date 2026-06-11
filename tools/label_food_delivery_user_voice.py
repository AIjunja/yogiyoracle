import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"
INPUT = OUT / "all_collected_with_themes.csv"
LABELED_CSV = OUT / "labeled_food_delivery_user_voice.csv"
LABELED_JSON = OUT / "labeled_food_delivery_user_voice.json"
SCHEMA_JSON = OUT / "label_schema.json"
SUMMARY_MD = OUT / "labeling_summary.md"


LABELS = {
    "price_fee_benefit": {
        "ko": "가격/배달비/혜택",
        "themes": ["price_promo_fee"],
        "opportunity": "AI 최종금액·혜택 최적화",
    },
    "delivery_reliability": {
        "ko": "배달 신뢰/시간/누락",
        "themes": ["delivery_reliability"],
        "opportunity": "AI 배달 리스크 예측·회복 도우미",
    },
    "issue_resolution": {
        "ko": "환불/취소/고객센터",
        "themes": ["refund_support_cancel"],
        "opportunity": "AI 문제 해결·환불 안내 도우미",
    },
    "checkout_app_reliability": {
        "ko": "앱/결제/쿠폰 오류",
        "themes": ["app_payment_bug"],
        "opportunity": "AI 주문 전 체크아웃 오류 방지",
    },
    "app_usability_ui": {
        "ko": "앱 사용성/UI",
        "themes": [],
        "opportunity": "AI 사용성 진단·주문 흐름 개선",
    },
    "driver_workflow_earnings": {
        "ko": "배달기사 업무/수익/배차",
        "themes": [],
        "opportunity": "AI 배차·운행 경험 개선",
    },
    "review_trust_quality": {
        "ko": "리뷰/품질/가게 신뢰",
        "themes": ["review_quality_trust"],
        "opportunity": "AI 리뷰 신뢰 요약·품질 설명",
    },
    "menu_discovery": {
        "ko": "메뉴 탐색/추천",
        "themes": ["discovery_recommendation"],
        "opportunity": "AI 상황형 메뉴 추천",
    },
    "membership_benefit": {
        "ko": "멤버십/구독 혜택",
        "themes": ["membership_subscription"],
        "opportunity": "AI 멤버십 혜택 설명·적용 점검",
    },
    "general_positive_experience": {
        "ko": "일반 긍정 경험",
        "themes": [],
        "opportunity": "강점 유지·리텐션 메시지",
    },
    "other": {
        "ko": "기타/분류 보류",
        "themes": ["other"],
        "opportunity": "추가 검수 필요",
    },
}

THEME_TO_LABEL = {
    theme: label
    for label, meta in LABELS.items()
    for theme in meta["themes"]
}

PRIMARY_PRIORITY = [
    "issue_resolution",
    "checkout_app_reliability",
    "app_usability_ui",
    "delivery_reliability",
    "driver_workflow_earnings",
    "price_fee_benefit",
    "review_trust_quality",
    "menu_discovery",
    "membership_benefit",
    "general_positive_experience",
    "other",
]

APP_PATTERNS = {
    "yogiyo": ["요기요", "yogiyo"],
    "baemin": ["배달의민족", "배민", "baemin"],
    "coupang_eats": ["쿠팡이츠", "coupang eats", "coupangeats"],
    "doordash": ["doordash", "dasher", "door dash"],
    "ubereats": ["ubereats", "uber eats", "uber"],
    "grubhub": ["grubhub", "grub hub"],
    "deliveroo": ["deliveroo"],
    "postmates": ["postmates"],
}

POSITIVE_WORDS = [
    "좋", "최고", "편하", "만족", "빠르", "감사", "혜택", "할인", "잘", "무료",
    "good", "great", "love", "fast", "easy", "helpful", "best", "nice",
]
NEGATIVE_WORDS = [
    "최악", "짜증", "불편", "오류", "안됨", "안 돼", "늦", "환불", "취소", "비싸", "화남", "문제", "누락", "사기",
    "bad", "worst", "late", "missing", "refund", "cancel", "charged", "bug", "error", "broken", "scam", "terrible",
]
REQUEST_WORDS = [
    "해줘", "해주세요", "필요", "원함", "바람", "제발", "개선", "추가", "만들", "되게", "가능하게",
    "want", "wish", "need", "should", "please", "would like", "add", "fix", "improve",
]
HIGH_SEVERITY_WORDS = [
    "환불", "취소", "고객센터", "결제", "오류", "누락", "오배송", "사기", "최악", "안됨",
    "refund", "cancel", "charged", "missing", "wrong", "support", "scam", "worst", "error",
]
DRIVER_WORDS = ["기사", "라이더", "배달파트너", "커넥트", "driver", "dasher", "courier", "rider", "deliver"]
MERCHANT_WORDS = ["사장님", "점주", "가게 사장", "merchant", "restaurant owner"]
UI_WORDS = [
    "ui", "ux", "인터페이스", "화면", "탭", "하얗", "디자인", "사용성", "불편", "업뎃", "업데이트", "버튼", "로딩",
    "interface", "screen", "layout", "button", "usability", "redesign",
]
DRIVER_WORK_WORDS = [
    "driver", "dasher", "courier", "rider", "deliver", "pickup", "dropoff", "tip", "tips", "offer", "offers",
    "earn", "earnings", "pay", "waitlist", "sign up", "unassigned", "acceptance", "배차", "수락", "콜", "단가", "기사", "라이더",
]
GENERIC_POSITIVE_WORDS = [
    "좋아요", "좋음", "잘쓰", "잘 쓰", "잘 사용", "굿", "최고", "만족", "편해", "편하", "감사", "짱",
    "good", "great", "love", "best", "nice", "works well",
]


def load_rows():
    with INPUT.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def split_themes(row):
    value = row.get("themes", "")
    return [x for x in value.split("|") if x]


def contains_any(text, words):
    low = text.lower()
    return [w for w in words if w.lower() in low]


def app_mentions(row, text):
    hits = set()
    app_key = row.get("app_key")
    if app_key:
        hits.add(app_key)
    section = (row.get("platform_section") or "").lower()
    if section:
        if "uber" in section:
            hits.add("ubereats")
        elif "door" in section:
            hits.add("doordash")
        elif "grubhub" in section:
            hits.add("grubhub")
        elif "deliveroo" in section:
            hits.add("deliveroo")
        elif "postmates" in section:
            hits.add("postmates")
    low = text.lower()
    for app, patterns in APP_PATTERNS.items():
        if any(p.lower() in low for p in patterns):
            hits.add(app)
    return sorted(hits) or ["unknown"]


def direct_labels(text, sent):
    labels = []
    if contains_any(text, UI_WORDS):
        labels.append("app_usability_ui")
    if contains_any(text, DRIVER_WORK_WORDS):
        labels.append("driver_workflow_earnings")
    if sent == "positive" and contains_any(text, GENERIC_POSITIVE_WORDS):
        labels.append("general_positive_experience")
    return labels


def label_from_themes(themes, text="", sent="neutral"):
    candidates = []
    for theme in themes:
        candidates.append(THEME_TO_LABEL.get(theme, "other"))
    candidates.extend(direct_labels(text, sent))
    if not candidates:
        candidates = ["other"]
    for label in PRIMARY_PRIORITY:
        if label in candidates:
            primary = label
            break
    secondary = [x for x in PRIMARY_PRIORITY if x in candidates and x != primary]
    return primary, secondary


def sentiment(row, text):
    rating = row.get("rating")
    if rating not in ("", None):
        try:
            r = float(rating)
            if r <= 2:
                return "negative"
            if r == 3:
                return "mixed"
            return "positive"
        except Exception:
            pass
    pos = len(contains_any(text, POSITIVE_WORDS))
    neg = len(contains_any(text, NEGATIVE_WORDS))
    if neg > pos:
        return "negative"
    if pos > neg:
        return "positive"
    if pos and neg:
        return "mixed"
    return "neutral"


def severity(row, text, primary, sent):
    rating = row.get("rating")
    severe_hits = contains_any(text, HIGH_SEVERITY_WORDS)
    if rating not in ("", None):
        try:
            r = float(rating)
            if r <= 2 and (primary in {"issue_resolution", "checkout_app_reliability", "delivery_reliability"} or severe_hits):
                return "high"
            if r <= 2:
                return "medium"
        except Exception:
            pass
    if primary in {"issue_resolution", "checkout_app_reliability"} and severe_hits:
        return "high"
    if primary in {"delivery_reliability", "price_fee_benefit"} or sent == "negative":
        return "medium"
    return "low"


def actor_type(row, text):
    section = (row.get("platform_section") or "").lower()
    if "driver" in section or "courier" in section:
        return "courier_or_driver"
    if contains_any(text, MERCHANT_WORDS):
        return "merchant_or_owner"
    if contains_any(text, DRIVER_WORDS):
        return "courier_or_driver"
    if row.get("source") == "google_play":
        return "customer"
    if any(w in text.lower() for w in ["order", "주문", "먹", "customer", "고객"]):
        return "customer"
    return "unknown"


def request_type(text, sent, primary):
    if contains_any(text, REQUEST_WORDS):
        return "want_request"
    if sent == "negative" or primary in {"issue_resolution", "checkout_app_reliability", "delivery_reliability"}:
        return "pain_point"
    if sent == "positive":
        return "positive_signal"
    return "neutral_discussion"


def confidence(row, themes, primary, sent):
    score = 0.55
    if primary != "other":
        score += 0.18
    if len(themes) > 1:
        score += 0.07
    if row.get("rating") not in ("", None):
        score += 0.1
    if sent in {"negative", "positive"}:
        score += 0.05
    return min(round(score, 2), 0.95)


def label_row(row):
    text = " ".join([row.get("title", ""), row.get("text", ""), row.get("snippet", "")]).strip()
    themes = split_themes(row)
    sent = sentiment(row, text)
    primary, secondary = label_from_themes(themes, text, sent)
    sev = severity(row, text, primary, sent)
    actor = actor_type(row, text)
    req_type = request_type(text, sent, primary)
    evidence = []
    for words in [POSITIVE_WORDS, NEGATIVE_WORDS, REQUEST_WORDS, HIGH_SEVERITY_WORDS]:
        evidence.extend(contains_any(text, words))
    labeled = dict(row)
    labeled.update(
        {
            "primary_need_label": primary,
            "primary_need_label_ko": LABELS[primary]["ko"],
            "secondary_need_labels": "|".join(secondary),
            "opportunity_area": LABELS[primary]["opportunity"],
            "sentiment_label": sent,
            "severity_label": sev,
            "request_type": req_type,
            "actor_type": actor,
            "app_mentions": "|".join(app_mentions(row, text)),
            "evidence_keywords": "|".join(sorted(set(evidence))[:12]),
            "label_confidence": confidence(row, themes, primary, sent),
        }
    )
    return labeled


def write_csv(path, rows):
    fields = sorted(set().union(*(row.keys() for row in rows)))
    preferred = [
        "record_id", "source", "dataset_group", "app_name", "platform_section", "query", "record_type",
        "primary_need_label", "primary_need_label_ko", "secondary_need_labels", "opportunity_area",
        "sentiment_label", "severity_label", "request_type", "actor_type", "app_mentions", "label_confidence",
        "rating", "created_at", "review_created_at", "title", "text", "url",
    ]
    ordered = [f for f in preferred if f in fields] + [f for f in fields if f not in preferred]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ordered)
        writer.writeheader()
        writer.writerows(rows)


def main():
    rows = load_rows()
    labeled = [label_row(row) for row in rows]
    write_csv(LABELED_CSV, labeled)
    LABELED_JSON.write_text(json.dumps(labeled, ensure_ascii=False, indent=2), encoding="utf-8")

    schema = {
        "method": "rule_based_v1",
        "note": "Public user voice data labeled with deterministic keyword/theme rules. Intended for exploratory product research, not ground-truth ML training without manual validation.",
        "labels": LABELS,
        "columns": {
            "primary_need_label": "Main user need or pain category.",
            "secondary_need_labels": "Additional categories detected in the same text.",
            "opportunity_area": "Hackathon/product opportunity mapped from the primary label.",
            "sentiment_label": "negative, mixed, neutral, or positive.",
            "severity_label": "high, medium, or low based on rating and issue keywords.",
            "request_type": "pain_point, want_request, positive_signal, or neutral_discussion.",
            "actor_type": "customer, courier_or_driver, merchant_or_owner, or unknown.",
            "app_mentions": "Apps inferred from source metadata and text.",
            "label_confidence": "Heuristic confidence score from 0 to 1.",
        },
    }
    SCHEMA_JSON.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")

    counters = {
        "rows": len(labeled),
        "primary_need_label": Counter(r["primary_need_label"] for r in labeled),
        "source": Counter(r.get("source", "") for r in labeled),
        "sentiment_label": Counter(r["sentiment_label"] for r in labeled),
        "severity_label": Counter(r["severity_label"] for r in labeled),
        "request_type": Counter(r["request_type"] for r in labeled),
        "actor_type": Counter(r["actor_type"] for r in labeled),
        "opportunity_area": Counter(r["opportunity_area"] for r in labeled),
    }

    by_source_label = defaultdict(Counter)
    by_app_label = defaultdict(Counter)
    for r in labeled:
        by_source_label[r.get("source", "")][r["primary_need_label"]] += 1
        app = r.get("app_name") or r.get("platform_section") or r.get("query") or "unknown"
        by_app_label[app][r["primary_need_label"]] += 1

    summary = {
        k: (dict(v.most_common()) if isinstance(v, Counter) else v)
        for k, v in counters.items()
    }
    summary["by_source_label"] = {k: dict(v.most_common()) for k, v in by_source_label.items()}
    summary["by_app_or_section_label"] = {k: dict(v.most_common()) for k, v in by_app_label.items()}
    (OUT / "labeling_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# Food Delivery User Voice Labeling Summary", ""]
    lines.append(f"- Rows labeled: {len(labeled)}")
    lines.append("")
    for key in ["primary_need_label", "sentiment_label", "severity_label", "request_type", "actor_type", "opportunity_area"]:
        lines.append(f"## {key}")
        for label, count in summary[key].items():
            lines.append(f"- {label}: {count}")
        lines.append("")
    SUMMARY_MD.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
