import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "food_delivery_research"
LABELED_CSV = OUT / "labeled_food_delivery_user_voice.csv"
OUT_CSV = OUT / "ai_opportunity_selection.csv"
OUT_JSON = OUT / "ai_opportunity_selection.json"
OUT_MD = OUT / "ai_opportunity_selection.md"


FEATURES = {
    "checkout_app_reliability": {
        "feature": "AI 주문 전 체크아웃 오류 방지",
        "description": "쿠폰 적용, 결제 금액 변동, 주소/요청사항 누락, 주문 실패 가능성을 결제 직전에 점검",
        "ai_fit": 0.82,
        "mvp": "룰 기반 체크 + 오류/불만 리뷰 분류 모델 + LLM 설명",
    },
    "issue_resolution": {
        "feature": "AI 문제 해결·환불 안내 도우미",
        "description": "지연, 누락, 오배송, 취소 상황에서 환불 가능성, 증빙, 다음 행동을 안내",
        "ai_fit": 0.76,
        "mvp": "상황 분류기 + 정책/FAQ RAG + LLM 응답",
    },
    "delivery_reliability": {
        "feature": "AI 배달 리스크 예측",
        "description": "시간대, 거리, 날씨, 최근 리뷰의 지연/누락 언급으로 주문 전 리스크를 표시",
        "ai_fit": 0.9,
        "mvp": "지연/누락 텍스트 분류 + 리스크 스코어링 모델",
    },
    "price_fee_benefit": {
        "feature": "AI 최종금액·혜택 최적화",
        "description": "쿠폰, 배달비, 멤버십, 포인트, 최소주문금액을 합쳐 실제 최저가 조합을 설명",
        "ai_fit": 0.88,
        "mvp": "혜택 계산 엔진 + 랭킹 + 자연어 설명",
    },
    "review_trust_quality": {
        "feature": "AI 리뷰 신뢰 요약",
        "description": "최근 리뷰에서 맛, 양, 배달상태, 누락, 재주문 의향을 요약하고 신뢰 근거를 표시",
        "ai_fit": 0.95,
        "mvp": "리뷰 토픽/감성 분류 + 임베딩 검색 + LLM 요약",
    },
    "app_usability_ui": {
        "feature": "AI 앱 사용성 불편 감지",
        "description": "리뷰와 행동 로그에서 UI 불편 지점을 감지하고 개선 후보를 도출",
        "ai_fit": 0.58,
        "mvp": "리뷰 클러스터링 + UX 이슈 분류",
    },
    "menu_discovery": {
        "feature": "AI 상황형 메뉴 추천",
        "description": "기분, 예산, 시간대, 선호, 리뷰 근거를 반영해 메뉴/가게를 추천",
        "ai_fit": 0.84,
        "mvp": "추천 랭킹 + LLM 대화 조건 추출",
    },
    "membership_benefit": {
        "feature": "AI 멤버십 혜택 설명·적용 점검",
        "description": "멤버십별 무료배달/할인/포인트 차이를 설명하고 가장 유리한 혜택을 제안",
        "ai_fit": 0.78,
        "mvp": "혜택 룰 엔진 + 사용자별 시뮬레이션",
    },
}

EXCLUDE = {"other", "general_positive_experience", "driver_workflow_earnings"}


def read_rows():
    with LABELED_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def norm(value, max_value):
    if max_value <= 0:
        return 0
    return min(value / max_value, 1)


def main():
    rows = read_rows()
    labels = [label for label in sorted(FEATURES) if label not in EXCLUDE]

    agg = {}
    for label in labels:
        rs = [r for r in rows if r["primary_need_label"] == label]
        gp = [r for r in rs if r.get("source") == "google_play" and r.get("rating")]
        avg_rating = None
        if gp:
            avg_rating = round(sum(float(r["rating"]) for r in gp) / len(gp), 2)
        apps = set()
        sources = set()
        for r in rs:
            sources.add(r.get("source") or "")
            for app in (r.get("app_mentions") or "").split("|"):
                if app and app != "unknown":
                    apps.add(app)
            if r.get("app_name"):
                apps.add(r["app_name"])
        agg[label] = {
            "label": label,
            "label_ko": rs[0]["primary_need_label_ko"] if rs else "",
            "n": len(rs),
            "pain_or_want": sum(1 for r in rs if r["request_type"] in {"pain_point", "want_request"}),
            "want_request": sum(1 for r in rs if r["request_type"] == "want_request"),
            "negative": sum(1 for r in rs if r["sentiment_label"] == "negative"),
            "high": sum(1 for r in rs if r["severity_label"] == "high"),
            "medium": sum(1 for r in rs if r["severity_label"] == "medium"),
            "google_avg_rating": avg_rating,
            "source_breadth": len([s for s in sources if s]),
            "app_breadth": len(apps),
            **FEATURES[label],
        }

    max_n = max(v["n"] for v in agg.values())
    max_pain = max(v["pain_or_want"] for v in agg.values())
    max_high = max(v["high"] for v in agg.values())
    max_negative = max(v["negative"] for v in agg.values())
    max_app_breadth = max(v["app_breadth"] for v in agg.values())

    for label, v in agg.items():
        rating_pain = 0
        if v["google_avg_rating"] is not None:
            rating_pain = max(0, min((5 - v["google_avg_rating"]) / 4, 1))
        data_score = (
            0.28 * norm(v["pain_or_want"], max_pain)
            + 0.22 * norm(v["high"], max_high)
            + 0.18 * norm(v["negative"], max_negative)
            + 0.14 * rating_pain
            + 0.10 * norm(v["n"], max_n)
            + 0.08 * norm(v["app_breadth"], max_app_breadth)
        )
        v["data_score"] = round(data_score * 100, 1)
        v["ai_fit_score"] = round(v["ai_fit"] * 100, 1)
        v["final_score"] = round((0.7 * data_score + 0.3 * v["ai_fit"]) * 100, 1)

    ranked = sorted(agg.values(), key=lambda x: x["final_score"], reverse=True)

    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        fields = [
            "label", "label_ko", "feature", "final_score", "data_score", "ai_fit_score",
            "n", "pain_or_want", "want_request", "negative", "high", "medium",
            "google_avg_rating", "source_breadth", "app_breadth", "description", "mvp",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows([{k: item.get(k, "") for k in fields} for item in ranked])

    OUT_JSON.write_text(json.dumps(ranked, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# AI Opportunity Selection From Labeled Data", ""]
    lines.append("Scoring: 70% data signal + 30% AI fit.")
    lines.append("")
    lines.append("| Rank | AI opportunity | Final | Data | AI fit | Evidence |")
    lines.append("|---:|---|---:|---:|---:|---|")
    for idx, item in enumerate(ranked, 1):
        evidence = (
            f"n={item['n']}, pain/want={item['pain_or_want']}, "
            f"high={item['high']}, negative={item['negative']}, "
            f"avg_rating={item['google_avg_rating']}"
        )
        lines.append(
            f"| {idx} | {item['feature']} | {item['final_score']} | "
            f"{item['data_score']} | {item['ai_fit_score']} | {evidence} |"
        )
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps(ranked, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
