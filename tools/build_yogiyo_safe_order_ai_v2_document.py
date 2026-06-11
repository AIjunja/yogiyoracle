import csv
import json
from collections import Counter
from pathlib import Path

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs" / "food_delivery_research"
OUT = ROOT / "outputs" / "yogiyo_safe_order_ai_v2"
OUT.mkdir(parents=True, exist_ok=True)

PDF_PATH = OUT / "요기요_안심주문AI_종합기획서_Oracle강화판.pdf"
MD_PATH = OUT / "요기요_안심주문AI_종합기획서_Oracle강화판.md"
ARCH_IMG = OUT / "oci_architecture.png"

FONT_DIR = Path("C:/Windows/Fonts")
REG = "Malgun"
BOLD = "Malgun-Bold"

SOURCES = [
    ("요기요 X 오라클 해커톤 공식 안내", "https://wesangcareer.ninehire.site/yogiyo_hackathon"),
    ("OCI Generative AI Overview", "https://docs.oracle.com/en-us/iaas/Content/generative-ai/overview.htm"),
    ("OCI Generative AI Agents Overview", "https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/overview.htm"),
    ("OCI Generative AI Embeddings", "https://docs.oracle.com/en-us/iaas/Content/generative-ai/use-playground-embed.htm"),
    ("Oracle AI Vector Search Overview", "https://docs.oracle.com/en/database/oracle/oracle-database/26/vecse/overview-ai-vector-search.html"),
    ("OCI Data Science Model Deployments", "https://docs.oracle.com/iaas/data-science/using/model-dep-about.htm"),
    ("OCI API Gateway + Functions backend", "https://docs.oracle.com/en-us/iaas/Content/APIGateway/Tasks/apigatewayusingfunctionsbackend.htm"),
    ("OCI Object Storage Overview", "https://docs.oracle.com/en-us/iaas/Content/Object/Concepts/objectstorageoverview.htm"),
]


def register_fonts():
    pdfmetrics.registerFont(TTFont(REG, str(FONT_DIR / "malgun.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, str(FONT_DIR / "malgunbd.ttf")))


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def metrics():
    labeled = read_csv(DATA / "labeled_food_delivery_user_voice.csv")
    selection = read_json(DATA / "business_feasibility_selection.json")
    top = next(x for x in selection if x["feature"] == "AI 주문 전 체크아웃 오류 방지")
    labels = Counter(r["primary_need_label"] for r in labeled)
    sources = Counter(r["source"] for r in labeled)
    target = [r for r in labeled if r["primary_need_label"] == "checkout_app_reliability"]
    by_app = Counter((r.get("app_name") or r.get("platform_section") or "unknown") for r in target)
    high_examples = [
        {
            "source": r.get("source"),
            "app": r.get("app_name") or r.get("platform_section"),
            "text": (r.get("text") or r.get("title") or "")[:180],
        }
        for r in target
        if r["severity_label"] == "high" and (r.get("text") or r.get("title"))
    ][:4]
    return {
        "total": len(labeled),
        "source_counts": sources,
        "label_counts": labels,
        "target": target,
        "top": top,
        "target_n": len(target),
        "target_pain": sum(1 for r in target if r["request_type"] in {"pain_point", "want_request"}),
        "target_high": sum(1 for r in target if r["severity_label"] == "high"),
        "target_negative": sum(1 for r in target if r["sentiment_label"] == "negative"),
        "by_app": by_app,
        "examples": high_examples,
    }


def make_architecture_image():
    font = ImageFont.truetype(str(FONT_DIR / "malgun.ttf"), 22)
    bold = ImageFont.truetype(str(FONT_DIR / "malgunbd.ttf"), 24)
    small = ImageFont.truetype(str(FONT_DIR / "malgun.ttf"), 18)
    img = PILImage.new("RGB", (1500, 900), "white")
    d = ImageDraw.Draw(img)
    blue = (46, 116, 181)
    dark = (31, 77, 120)
    light = (242, 246, 249)
    border = (188, 203, 224)

    def box(x, y, w, h, title, body, fill=light):
        d.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=fill, outline=border, width=2)
        d.text((x + 18, y + 14), title, fill=dark, font=bold)
        lines = body.split("\n")
        yy = y + 55
        for line in lines:
            d.text((x + 18, yy), line, fill=(40, 40, 40), font=small)
            yy += 26

    def arrow(x1, y1, x2, y2):
        d.line((x1, y1, x2, y2), fill=blue, width=4)
        if x2 > x1:
            pts = [(x2, y2), (x2 - 14, y2 - 9), (x2 - 14, y2 + 9)]
        else:
            pts = [(x2, y2), (x2 + 14, y2 - 9), (x2 + 14, y2 + 9)]
        d.polygon(pts, fill=blue)

    d.text((40, 28), "요기요 안심주문 AI - OCI 기반 MVP/본선 아키텍처", fill=dark, font=bold)

    box(50, 100, 300, 150, "요기요 앱", "결제 화면\n안심주문 체크 카드\n수정 CTA")
    box(430, 100, 300, 150, "OCI API Gateway", "/safe-order/check\n인증/라우팅\n요청 제한")
    box(810, 100, 300, 150, "Risk Orchestrator", "OCI Functions 또는 OKE\n룰 엔진 호출\n모델/LLM 결과 병합")
    box(1190, 100, 260, 150, "응답", "위험 점수\n이유 설명\n수정 버튼")

    arrow(350, 175, 430, 175)
    arrow(730, 175, 810, 175)
    arrow(1110, 175, 1190, 175)

    box(180, 360, 300, 170, "Oracle DB / Autonomous DB", "주문 스냅샷\n쿠폰/혜택 룰\n사전점검 이벤트")
    box(600, 360, 300, 170, "OCI Data Science", "체크아웃 오류 분류\n리스크 스코어링\nModel Deployment")
    box(1020, 360, 300, 170, "OCI Generative AI", "사용자 설명 생성\n정책/혜택 문서 RAG\n임베딩/리랭크")

    arrow(960, 250, 750, 360)
    arrow(960, 250, 1170, 360)
    arrow(960, 250, 330, 360)

    box(180, 650, 300, 150, "OCI Object Storage", "리뷰/라벨 데이터\n정책 문서\n모델 학습 산출물")
    box(600, 650, 300, 150, "Oracle AI Vector Search", "리뷰/정책 임베딩\n유사 이슈 검색\n근거 문서 조회")
    box(1020, 650, 300, 150, "Observability", "OCI Logging\nMonitoring\n오류/전환 지표")

    arrow(480, 725, 600, 725)
    arrow(900, 725, 1020, 725)
    arrow(750, 530, 750, 650)
    arrow(1170, 530, 1170, 650)

    img.save(ARCH_IMG)


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)


def build_markdown(m):
    top = m["top"]
    lines = []
    lines.append("# 요기요 안심주문 AI 종합 기획서 Oracle 강화판")
    lines.append("")
    lines.append("## 0. 한 문장 정의")
    lines.append("")
    lines.append("**요기요 안심주문 AI는 결제 직전 쿠폰 적용, 최종금액 변동, 배달 가능 조건, 주소/요청사항 누락, 주문 실패 위험을 OCI 기반 AI로 점검해 주문 이탈과 고객 불신을 줄이는 체크아웃 안전망이다.**")
    lines.append("")
    lines.append("## 1. 왜 이 아이템인가 - 데이터 기반 선정")
    lines.append("")
    lines.append(f"- 분석 데이터: 공개 사용자 반응 {m['total']:,}건")
    lines.append(f"- Google Play: {m['source_counts']['google_play']}건, DCInside: {m['source_counts']['dcinside']}건, Reddit: {m['source_counts']['reddit']}건")
    lines.append(f"- `앱/결제/쿠폰 오류` 라벨: {m['target_n']}건")
    lines.append(f"- pain/want 신호: {m['target_pain']}건")
    lines.append(f"- 고심각도 신호: {m['target_high']}건")
    lines.append(f"- 사업성·즉시 적용성·AI 적합성 통합 점수: {top['selection_score']}점")
    lines.append("")
    lines.append(md_table(
        ["후보", "선정점수", "데이터 근거", "판단"],
        [
            ["AI 주문 전 체크아웃 오류 방지", top["selection_score"], f"n={top['n']}, pain/want={top['pain_or_want']}, high={top['high']}, 별점={top['google_avg_rating']}", "최종 선정"],
            ["AI 문제 해결·환불 안내", "77.7", "별점 1.39, high 107", "아픔은 크지만 정책/CS 연동 부담"],
            ["AI 배달 리스크 예측", "71.1", "n=140, high 54", "실시간 배차 데이터 의존"],
            ["AI 리뷰 신뢰 요약", "68.5", "n=187", "구현은 쉬우나 직접 이탈 지점과 거리가 있음"],
            ["AI 최종금액·혜택 최적화", "68.4", "n=171", "체크아웃 AI의 보조 기능으로 포함"],
        ],
    ))
    lines.append("")
    lines.append("## 2. PRD")
    lines.append("")
    lines.append("### 2.1 제품 목표")
    lines.append("- 결제 직전 주문 실패 가능성을 줄여 주문 완료율을 높인다.")
    lines.append("- 쿠폰/혜택/최종금액 관련 혼란을 줄여 CS 비용과 부정 리뷰를 줄인다.")
    lines.append("- 사용자가 주문 전에 위험을 이해하고 수정할 수 있게 만든다.")
    lines.append("")
    lines.append("### 2.2 핵심 사용자")
    lines.append("- 쿠폰/무료배달/멤버십 혜택을 적극적으로 쓰는 가격 민감 사용자")
    lines.append("- 빠르게 반복 주문하지만 실패 경험 이후 불안이 커진 사용자")
    lines.append("- 배달 지연/취소/환불 경험으로 앱 신뢰가 낮아진 사용자")
    lines.append("")
    lines.append("### 2.3 P0 요구사항")
    lines.append(md_table(
        ["ID", "요구사항", "수용 기준"],
        [
            ["FR-1", "결제 직전 주문 스냅샷 생성", "cart_id, coupon_id, address_id, payment_id, merchant_status를 API 요청에 포함"],
            ["FR-2", "쿠폰/혜택 적용 조건 검증", "최소주문금액, 중복불가, 시간 제한, 멤버십 조건을 판정"],
            ["FR-3", "최종금액 변동 탐지", "장바구니 예상금액과 결제 직전 금액 차이를 원인별로 분해"],
            ["FR-4", "주문 실패 위험 스코어", "low/medium/high와 위험 사유를 반환"],
            ["FR-5", "LLM 기반 설명 생성", "사용자에게 1~2문장으로 이유와 해결 CTA를 제시"],
            ["FR-6", "피드백 로깅", "경고 노출, 수정 클릭, 주문 성공/실패를 이벤트로 저장"],
        ],
    ))
    lines.append("")
    lines.append("### 2.4 비기능 요구사항")
    lines.append("- 결제 화면 응답 목표: 룰 기반 결과 500ms 내, AI 설명 포함 2초 내")
    lines.append("- LLM 장애 시 룰 기반 경고와 고정 템플릿으로 graceful fallback")
    lines.append("- 개인정보 최소 사용: 모델 학습에는 사용자 식별자 제거 후 이벤트 특징만 사용")
    lines.append("- 환불/정책 안내는 확정 표현 금지, 가능성·필요 증빙·문의 경로만 안내")
    lines.append("")
    lines.append("## 3. OCI 기반 아키텍처")
    lines.append("")
    lines.append("```mermaid")
    lines.append("flowchart LR")
    lines.append('  A["요기요 앱<br/>결제 화면"] --> B["OCI API Gateway<br/>/safe-order/check"]')
    lines.append('  B --> C["Risk Orchestrator<br/>OCI Functions 또는 OKE"]')
    lines.append('  C --> D["Oracle DB / Autonomous DB<br/>주문 스냅샷·쿠폰 룰"]')
    lines.append('  C --> E["OCI Data Science<br/>Model Deployment"]')
    lines.append('  C --> F["OCI Generative AI<br/>설명 생성·임베딩·리랭크"]')
    lines.append('  F --> G["Oracle AI Vector Search<br/>정책·리뷰 근거 검색"]')
    lines.append('  H["OCI Object Storage<br/>리뷰·라벨·정책 문서"] --> G')
    lines.append('  C --> I["OCI Logging/Monitoring<br/>전환·오류 지표"]')
    lines.append('  C --> A')
    lines.append("```")
    lines.append("")
    lines.append(md_table(
        ["OCI 서비스", "이 프로젝트에서의 역할", "왜 필요한가"],
        [
            ["OCI API Gateway", "모바일 앱에서 들어오는 안심주문 체크 API 엔드포인트", "인증, 라우팅, 요청 제한, 백엔드 추상화"],
            ["OCI Functions / OKE", "Risk Orchestrator 실행", "초기 MVP는 Functions, 본선 확장은 OKE로 컨테이너 운영"],
            ["Oracle Autonomous Database / Oracle AI Database", "주문 스냅샷, 쿠폰 룰, 이벤트 저장", "관계형 데이터와 AI 검색을 한 DB 계열에서 확장 가능"],
            ["Oracle AI Vector Search", "정책/리뷰/과거 이슈 유사도 검색", "키워드가 아니라 의미 기반으로 유사 이슈 검색"],
            ["OCI Generative AI", "설명 생성, 임베딩, 리랭크", "Chat/Embedding/Rerank 모델을 활용해 사용자 설명과 RAG 구성"],
            ["OCI Generative AI Agents", "정책/FAQ/혜택 문서 RAG 에이전트", "지식 기반과 LLM을 결합한 안내형 에이전트 구성"],
            ["OCI Data Science", "분류/리스크 모델 학습과 배포", "Model Deployment로 HTTP 예측 엔드포인트 운영"],
            ["OCI Object Storage", "원천 리뷰, 라벨 데이터, 정책 문서, 모델 산출물 저장", "정형/비정형 데이터를 저렴하게 저장하고 RAG 소스로 연결"],
            ["OCI Logging/Monitoring", "API 오류, 경고율, 주문 성공률 관측", "실험과 운영 품질 관리"],
        ],
    ))
    lines.append("")
    lines.append("## 4. Oracle 연동 상세 설계")
    lines.append("")
    lines.append("### 4.1 실시간 요청 흐름")
    lines.append(md_table(
        ["단계", "요기요/서비스 동작", "OCI 연동", "결과"],
        [
            ["1", "사용자가 결제 화면 진입", "앱이 /safe-order/check 호출", "주문 스냅샷 생성"],
            ["2", "쿠폰·주소·결제수단·가게상태 전달", "OCI API Gateway가 인증/라우팅/요청 제한", "Risk Orchestrator로 전달"],
            ["3", "룰 엔진이 확정 오류 판정", "Oracle Autonomous DB의 coupon_rule/order_context 조회", "확정 오류와 금액 변동 원인 산출"],
            ["4", "ML 모델이 실패 가능성 예측", "OCI Data Science Model Deployment 호출", "risk_level, issue_probability 반환"],
            ["5", "근거 문서와 유사 이슈 검색", "Oracle AI Vector Search + OCI Embeddings", "정책/리뷰/FAQ 근거 검색"],
            ["6", "사용자 메시지 생성", "OCI Generative AI 또는 Generative AI Agents", "짧은 설명과 CTA 생성"],
            ["7", "결과 노출 후 행동 로깅", "Oracle DB + OCI Logging/Monitoring", "전환/수정/실패 데이터 축적"],
        ],
    ))
    lines.append("")
    lines.append("### 4.2 구현 기술 스택")
    lines.append(md_table(
        ["계층", "MVP 기술", "Oracle/OCI 확장", "해커톤에서 보여줄 것"],
        [
            ["Frontend", "React/Next.js 결제 화면 목업", "요기요 앱 결제 화면 내 체크 카드", "위험 카드, CTA, 금액 변화 설명"],
            ["API", "FastAPI", "OCI API Gateway + Functions", "단일 /safe-order/check 엔드포인트"],
            ["Orchestrator", "Python service", "OCI Functions 또는 OKE", "룰/모델/RAG 결과를 병합"],
            ["Database", "PostgreSQL/SQLite", "Oracle Autonomous Database", "쿠폰 룰, 주문 스냅샷, 이벤트 저장"],
            ["ML", "scikit-learn/LightGBM", "OCI Data Science Model Deployment", "체크아웃 이슈 분류와 리스크 스코어"],
            ["RAG", "FAISS/로컬 검색", "Oracle AI Vector Search", "정책/FAQ/유사 이슈 의미 검색"],
            ["LLM", "프롬프트 템플릿", "OCI Generative AI Chat/Embeddings/Rerank", "사용자용 설명 생성"],
            ["Ops", "CSV 로그", "OCI Logging/Monitoring", "경고율·전환율·오탐률 관측"],
        ],
    ))
    lines.append("")
    lines.append("### 4.3 Oracle을 붙이는 이유")
    lines.append("- 단순 챗봇이 아니라 결제 직전 트랜잭션, 룰, 모델, RAG, 관측을 한 흐름으로 묶어야 한다.")
    lines.append("- Oracle DB는 금액·쿠폰·주문 상태 같은 정형 데이터를 안정적으로 관리하고, Vector Search는 정책/리뷰 같은 비정형 근거 검색을 맡는다.")
    lines.append("- OCI Data Science는 분류/리스크 모델을 HTTP 엔드포인트로 배포할 수 있어 앱 API에서 바로 호출하기 쉽다.")
    lines.append("- OCI Generative AI는 확정 판정이 아니라 사용자가 이해할 수 있는 설명과 행동 버튼 문구를 생성하는 레이어로 제한해 환각 리스크를 낮춘다.")
    lines.append("")
    lines.append("## 5. 모델 설계")
    lines.append("")
    lines.append(md_table(
        ["모델/엔진", "입력", "출력", "MVP 구현"],
        [
            ["혜택 룰 엔진", "쿠폰, 포인트, 멤버십, 장바구니 금액", "적용 가능/불가와 사유", "Python 룰 엔진 + Oracle DB 룰 테이블"],
            ["체크아웃 이슈 분류기", "리뷰/문의/이벤트 텍스트", "쿠폰 오류, 결제 오류, UI 불편 등", "TF-IDF + Logistic Regression 또는 LightGBM"],
            ["주문 실패 리스크 모델", "가게 상태, 시간대, 거리, 결제/주소 특징", "low/medium/high", "샘플 피처 기반 리스크 스코어링"],
            ["RAG 검색", "사용자 상황과 오류 코드", "관련 정책/FAQ/유사 이슈", "Oracle AI Vector Search + OCI Embeddings"],
            ["LLM 설명 레이어", "룰 결과, 리스크 점수, 검색 근거", "사용자용 설명과 CTA", "OCI Generative AI Chat 모델"],
        ],
    ))
    lines.append("")
    lines.append("### API 예시")
    lines.append("```json")
    lines.append(json.dumps({
        "request": {
            "cart_id": "cart_123",
            "user_context": {"membership": "yogiyo_plus", "address_validated": True},
            "cart": {"subtotal": 18500, "delivery_fee": 3000, "coupon_id": "WELCOME5000"},
            "merchant": {"open": True, "delivery_available": True},
            "payment": {"method": "card", "expected_total": 16500}
        },
        "response": {
            "safe_order_score": 72,
            "risk_level": "medium",
            "issues": [
                {"type": "coupon_condition", "message": "쿠폰 최소주문금액이 2,000원 부족합니다.", "cta": "메뉴 추가하기"},
                {"type": "amount_changed", "message": "결제 예정금액이 장바구니보다 2,000원 높습니다.", "cta": "금액 상세 보기"}
            ],
            "llm_explanation": "현재 쿠폰 조건이 충족되지 않아 결제금액이 예상보다 높아질 수 있습니다. 메뉴를 2,000원 이상 추가하면 쿠폰을 적용할 수 있어요."
        }
    }, ensure_ascii=False, indent=2))
    lines.append("```")
    lines.append("")
    lines.append("## 6. 데이터 설계")
    lines.append("")
    lines.append(md_table(
        ["테이블/저장소", "핵심 필드", "목적"],
        [
            ["checkout_precheck_event", "event_id, cart_id, risk_level, issue_type, shown_at, clicked_cta, order_success", "AI 점검 노출과 주문 결과 학습"],
            ["coupon_rule", "coupon_id, min_order_amount, stackable, valid_time, member_only", "혜택 룰 엔진"],
            ["order_context_snapshot", "cart_total, final_total, address_valid, merchant_open, delivery_available", "리스크 모델 피처"],
            ["support_policy_docs", "policy_id, text, effective_date, embedding", "RAG 근거 문서"],
            ["review_issue_embedding", "review_id, issue_label, embedding, created_at", "유사 이슈 검색과 설명 근거"],
        ],
    ))
    lines.append("")
    lines.append("## 7. ML 운영·평가 설계")
    lines.append("")
    lines.append(md_table(
        ["영역", "설계", "평가 지표"],
        [
            ["라벨 데이터", "수집 리뷰와 커뮤니티 글을 checkout_app_reliability, issue_resolution 등으로 분류", "macro F1, 라벨별 precision/recall"],
            ["이슈 분류 모델", "텍스트를 쿠폰, 결제, 주소, 앱오류, 금액변동 등으로 세분화", "F1, high severity recall"],
            ["리스크 모델", "장바구니/쿠폰/주소/가게상태/시간대 특징으로 주문 실패 위험 예측", "AUC, calibration, high-risk precision"],
            ["RAG 품질", "정책 문서와 유사 리뷰를 검색해 설명 근거로 사용", "top-k hit rate, 근거 문서 정확도"],
            ["LLM 설명", "룰 결과와 검색 근거만 입력해 짧은 안내 생성", "금액/정책 환각률, CTA 클릭률"],
            ["운영 모니터링", "경고 노출 이후 수정/결제/이탈 이벤트 추적", "전환율 상승, 오탐 신고율, CS 감소율"],
        ],
    ))
    lines.append("")
    lines.append("## 8. MVP와 본선 확장")
    lines.append("")
    lines.append(md_table(
        ["구분", "예선/MVP", "본선/OCI 확장"],
        [
            ["API", "FastAPI 로컬 서버", "OCI API Gateway + Functions 또는 OKE"],
            ["DB", "SQLite/PostgreSQL", "Oracle Autonomous Database"],
            ["모델", "scikit-learn 분류기", "OCI Data Science Model Deployment"],
            ["RAG", "로컬 FAISS 또는 단순 검색", "Oracle AI Vector Search + OCI Generative AI Agents"],
            ["LLM", "프롬프트 기반 설명", "OCI Generative AI Chat/Embedding/Rerank"],
            ["관측", "CSV 로그", "OCI Logging/Monitoring"],
        ],
    ))
    lines.append("")
    lines.append("## 9. 사업성")
    lines.append("")
    lines.append("- 결제 완료율 개선: 결제 직전 이탈을 줄이는 가장 직접적인 위치에 개입한다.")
    lines.append("- CS 비용 절감: 쿠폰/결제/취소 문의를 사전 예방한다.")
    lines.append("- 프로모션 ROI 개선: 쿠폰이 실제로 적용되는 경험을 명확히 만들어 혜택 신뢰도를 높인다.")
    lines.append("- 재방문율 방어: 주문 실패 경험 이후 이탈하는 사용자의 불신을 낮춘다.")
    lines.append("")
    lines.append("성과 산식:")
    lines.append("- 추가 주문 수 = 결제 진입 세션 × 안심주문 노출군 전환율 상승폭")
    lines.append("- CS 절감 = 쿠폰/결제/취소 문의 수 × 예방 가능 비율 × 건당 처리 비용")
    lines.append("- 신뢰 개선 = 안심주문 노출군 재주문율 - 미노출군 재주문율")
    lines.append("")
    lines.append("A/B 테스트 설계:")
    lines.append("- Control: 기존 결제 화면")
    lines.append("- Treatment A: 룰 기반 안심주문 카드")
    lines.append("- Treatment B: 룰 + AI 설명 + CTA")
    lines.append("- Primary metric: 결제 진입 대비 주문 완료율")
    lines.append("- Guardrail metric: 경고 노출 후 결제 포기율")
    lines.append("")
    lines.append("## 10. USP")
    lines.append("")
    lines.append("**요기요 안심주문 AI는 사후 고객센터가 아니라 결제 전 AI 안전망이다.**")
    lines.append("- 메뉴 추천보다 결제 완료에 가까운 지점에서 작동한다.")
    lines.append("- 쿠폰/금액/주소/배달 가능성처럼 실제 주문 실패 원인을 직접 다룬다.")
    lines.append("- 룰 엔진과 AI 설명을 분리해 정확성과 사용성을 동시에 확보한다.")
    lines.append("- OCI의 Data Science, Generative AI, Vector Search, API Gateway를 한 흐름으로 활용한다.")
    lines.append("")
    lines.append("## 11. AIDA")
    lines.append("")
    lines.append(md_table(
        ["단계", "메시지", "제품 장치", "사업 효과"],
        [
            ["Attention", "쿠폰 적용됐는데 결제 순간 금액이 바뀐 적 있나요?", "안심주문 체크 배지", "문제 인식"],
            ["Interest", "AI가 쿠폰, 최종금액, 주소, 배달 가능성을 한 번에 확인합니다.", "체크 결과 카드", "기능 이해"],
            ["Desire", "주문 실패와 고객센터 문의를 줄이고 안전한 주문 상태로 바꿔줍니다.", "수정 CTA와 이유 설명", "신뢰 상승"],
            ["Action", "안심주문으로 확인하고 결제하기", "결제 버튼 옆 CTA", "주문 완료율 개선"],
        ],
    ))
    lines.append("")
    lines.append("## 12. 성공 지표")
    lines.append("")
    lines.append("- Primary: 결제 진입 대비 주문 완료율")
    lines.append("- Guardrail: 경고 노출 후 결제 포기율")
    lines.append("- Product: 경고 후 수정 CTA 클릭률, 수정 후 주문 성공률")
    lines.append("- Ops: 쿠폰/결제/취소 관련 CS 문의율")
    lines.append("- Trust: 해당 라벨의 앱 리뷰 부정 비중과 평균 별점 변화")
    lines.append("")
    lines.append("## 13. 리스크")
    lines.append("")
    lines.append(md_table(
        ["리스크", "대응"],
        [
            ["AI가 과도하게 경고해 전환 방해", "확정 오류와 추정 리스크를 UI에서 명확히 구분"],
            ["혜택 룰 변경으로 설명 오류", "Oracle DB의 룰 테이블을 단일 진실 소스로 사용"],
            ["LLM 환각", "LLM은 룰/검색 결과만 설명하고 금액 판정은 하지 않음"],
            ["개인정보 우려", "사용자 식별자를 모델 학습에서 제거하고 최소 이벤트만 저장"],
            ["운영 데이터 부족", "MVP는 룰 기반 + 라벨 데이터 분류로 시작하고 본선에서 요기요/오라클 환경 데이터로 확장"],
        ],
    ))
    lines.append("")
    lines.append("## 14. 참고 자료")
    for name, url in SOURCES:
        lines.append(f"- [{name}]({url})")
    lines.append("")
    return "\n".join(lines)


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName=BOLD, fontSize=22, leading=29, textColor=colors.HexColor("#1F4D78"), alignment=TA_CENTER, spaceAfter=8),
        "subtitle": ParagraphStyle("subtitle", parent=base["BodyText"], fontName=BOLD, fontSize=12, leading=17, textColor=colors.HexColor("#2E74B5"), alignment=TA_CENTER, spaceAfter=12),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName=BOLD, fontSize=14, leading=18, textColor=colors.HexColor("#2E74B5"), spaceBefore=7, spaceAfter=5),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName=BOLD, fontSize=10.5, leading=14, textColor=colors.HexColor("#1F4D78"), spaceBefore=5, spaceAfter=3),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontName=REG, fontSize=8.7, leading=12.6, spaceAfter=4),
        "small": ParagraphStyle("small", parent=base["BodyText"], fontName=REG, fontSize=7.1, leading=10, textColor=colors.HexColor("#666666")),
        "callout_label": ParagraphStyle("callout_label", parent=base["BodyText"], fontName=BOLD, fontSize=8.5, leading=12, textColor=colors.HexColor("#1F4D78")),
        "callout_body": ParagraphStyle("callout_body", parent=base["BodyText"], fontName=REG, fontSize=8.5, leading=12.4),
    }


def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(text, style):
    return Paragraph(esc(text).replace("\n", "<br/>"), style)


def bullet(items):
    return ListFlowable(
        [ListItem(P(item, STYLE["body"]), leftIndent=0) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=13,
        bulletFontName=REG,
        bulletFontSize=6,
        bulletOffsetY=1,
    )


def numbered(items):
    return ListFlowable(
        [ListItem(P(item, STYLE["body"]), leftIndent=0) for item in items],
        bulletType="1",
        leftIndent=15,
        bulletFontName=REG,
        bulletFontSize=8,
    )


def table(data, widths, repeat_rows=0, first_col_fill=False):
    processed = [[cell if hasattr(cell, "wrap") else P(cell, STYLE["body"]) for cell in row] for row in data]
    t = Table(processed, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9DEE8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    if repeat_rows:
        commands += [
            ("BACKGROUND", (0, 0), (-1, repeat_rows - 1), colors.HexColor("#F2F4F7")),
            ("FONTNAME", (0, 0), (-1, repeat_rows - 1), BOLD),
        ]
    if first_col_fill:
        commands += [("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F2F4F7"))]
    t.setStyle(TableStyle(commands))
    return t


def callout(label, body):
    t = Table([[P(label, STYLE["callout_label"]), P(body, STYLE["callout_body"])]], colWidths=[28 * mm, 128 * mm], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F6F9")),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#CAD6E6")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return KeepTogether([t, Spacer(1, 5)])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(REG, 7.2)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(18 * mm, 11 * mm, "요기요 안심주문 AI Oracle 강화판")
    canvas.drawRightString(192 * mm, 11 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


def section(story, title):
    story.append(P(title, STYLE["h1"]))


def build_pdf(m):
    top = m["top"]
    story = [
        P("요기요 안심주문 AI", STYLE["title"]),
        P("OCI 기반 결제 전 AI 체크아웃 안전망 - 종합 기획서 Oracle 강화판", STYLE["subtitle"]),
        callout("한 문장 정의", "결제 직전 쿠폰 적용, 최종금액 변동, 배달 가능 조건, 주소/요청사항 누락, 주문 실패 위험을 OCI 기반 AI로 점검해 주문 이탈과 고객 불신을 줄이는 서비스"),
        table([
            ["선정 점수", f"{top['selection_score']}점"],
            ["데이터 근거", f"전체 {m['total']}건 중 앱/결제/쿠폰 오류 {m['target_n']}건, pain/want {m['target_pain']}건, high {m['target_high']}건"],
            ["핵심 기술", "OCI API Gateway, Functions/OKE, Autonomous DB, OCI Data Science, OCI Generative AI, Generative AI Agents, Oracle AI Vector Search"],
            ["사업 효과", "주문 완료율 개선, CS 비용 감소, 프로모션 신뢰도 향상, 재방문율 방어"],
        ], [35 * mm, 122 * mm], first_col_fill=True),
        Spacer(1, 8),
        table([
            ["소스", "수집량"],
            ["Google Play", str(m["source_counts"]["google_play"])],
            ["DCInside", str(m["source_counts"]["dcinside"])],
            ["Reddit", str(m["source_counts"]["reddit"])],
            ["총합", str(m["total"])],
        ], [40 * mm, 38 * mm], first_col_fill=True),
        PageBreak(),
    ]

    section(story, "1. 데이터 기반 선정")
    story.append(table([
        ["후보", "선정", "데이터 근거", "판단"],
        ["주문 전 체크아웃 오류 방지", str(top["selection_score"]), f"n={top['n']}, pain/want={top['pain_or_want']}, high={top['high']}, 별점={top['google_avg_rating']}", "최종 선정"],
        ["문제 해결·환불 안내", "77.7", "별점 1.39, high 107", "사후 처리라 정책/CS 연동 부담"],
        ["배달 리스크 예측", "71.1", "n=140, high 54", "실시간 운영 데이터 의존"],
        ["리뷰 신뢰 요약", "68.5", "n=187", "구현은 쉽지만 직접 이탈 지점과 거리가 있음"],
        ["최종금액·혜택 최적화", "68.4", "n=171", "보조 기능으로 포함"],
    ], [42 * mm, 18 * mm, 57 * mm, 40 * mm], repeat_rows=1))
    story.append(P("결론: 체크아웃 오류 방지는 데이터 신호와 즉시 적용성이 동시에 높다. 결제 완료에 가장 가까운 지점에서 작동하므로 사업 성과 측정도 쉽다.", STYLE["body"]))
    story.append(PageBreak())

    section(story, "2. PRD")
    story.append(P("제품 목표", STYLE["h2"]))
    story.append(bullet([
        "결제 직전 주문 실패 가능성을 줄여 주문 완료율을 높인다.",
        "쿠폰/혜택/최종금액 관련 혼란을 줄여 CS 비용과 부정 리뷰를 줄인다.",
        "사용자가 주문 전에 위험을 이해하고 수정할 수 있게 만든다.",
    ]))
    story.append(P("P0 요구사항", STYLE["h2"]))
    story.append(table([
        ["ID", "요구사항", "수용 기준"],
        ["FR-1", "결제 직전 주문 스냅샷 생성", "cart_id, coupon_id, address_id, payment_id, merchant_status 포함"],
        ["FR-2", "쿠폰/혜택 적용 조건 검증", "최소주문금액, 중복불가, 시간 제한, 멤버십 조건 판정"],
        ["FR-3", "최종금액 변동 탐지", "장바구니 예상금액과 결제 직전 금액 차이를 원인별 분해"],
        ["FR-4", "주문 실패 위험 스코어", "low/medium/high와 위험 사유 반환"],
        ["FR-5", "LLM 설명 생성", "1~2문장 이유와 해결 CTA 제시"],
        ["FR-6", "피드백 로깅", "경고 노출, 수정 클릭, 주문 성공/실패 저장"],
    ], [18 * mm, 58 * mm, 81 * mm], repeat_rows=1))
    story.append(P("비기능 요구사항", STYLE["h2"]))
    story.append(bullet([
        "룰 기반 결과 500ms 내, AI 설명 포함 2초 내 응답",
        "LLM 장애 시 룰 기반 경고와 고정 템플릿으로 fallback",
        "학습 데이터에서는 사용자 식별자를 제거",
        "환불/정책 안내는 확정 표현 없이 가능성·증빙·문의 경로로 제한",
    ]))
    story.append(PageBreak())

    section(story, "3. OCI 기반 아키텍처")
    story.append(Image(str(ARCH_IMG), width=165 * mm, height=99 * mm))
    story.append(PageBreak())

    section(story, "4. OCI 서비스 매핑")
    story.append(table([
        ["OCI 서비스", "역할", "적용 이유"],
        ["OCI API Gateway", "모바일 앱의 /safe-order/check 엔드포인트", "인증, 라우팅, 요청 제한"],
        ["OCI Functions / OKE", "Risk Orchestrator 실행", "MVP는 Functions, 확장은 OKE"],
        ["Oracle Autonomous DB", "주문 스냅샷, 쿠폰 룰, 이벤트 저장", "정형 트랜잭션과 룰 관리"],
        ["Oracle AI Vector Search", "정책/리뷰/과거 이슈 의미 검색", "유사 이슈와 근거 문서 검색"],
        ["OCI Generative AI", "설명 생성, 임베딩, 리랭크", "Chat/Embedding/Rerank 모델 활용"],
        ["OCI Generative AI Agents", "정책/FAQ/혜택 문서 RAG", "상황별 자연어 안내 에이전트"],
        ["OCI Data Science", "모델 학습과 HTTP 배포", "Model Deployment로 예측 API 운영"],
        ["OCI Object Storage", "라벨 데이터, 리뷰, 정책 문서, 모델 산출물", "정형/비정형 저장과 RAG 소스"],
    ], [36 * mm, 57 * mm, 64 * mm], repeat_rows=1))
    story.append(PageBreak())

    section(story, "5. Oracle 연동 상세 설계")
    story.append(P("실시간 체크아웃 요청 흐름", STYLE["h2"]))
    story.append(table([
        ["단계", "서비스 동작", "OCI 연동", "산출물"],
        ["1", "사용자가 결제 화면 진입", "앱이 /safe-order/check 호출", "주문 스냅샷 생성"],
        ["2", "쿠폰·주소·결제수단·가게상태 전달", "OCI API Gateway가 인증/라우팅/요청 제한", "Risk Orchestrator 전달"],
        ["3", "확정 오류 판정", "Oracle Autonomous DB의 coupon_rule/order_context 조회", "금액 변동 원인과 확정 오류 산출"],
        ["4", "주문 실패 가능성 예측", "OCI Data Science Model Deployment 호출", "risk_level, issue_probability"],
        ["5", "정책/FAQ/유사 이슈 검색", "OCI Embeddings + Oracle AI Vector Search", "근거 문서 top-k"],
        ["6", "사용자 메시지 생성", "OCI Generative AI 또는 Generative AI Agents", "1~2문장 설명과 CTA"],
        ["7", "결과 노출 후 행동 저장", "Oracle DB + OCI Logging/Monitoring", "전환/수정/이탈 데이터"],
    ], [14 * mm, 43 * mm, 55 * mm, 45 * mm], repeat_rows=1))
    story.append(P("Oracle을 붙이는 핵심 이유", STYLE["h2"]))
    story.append(bullet([
        "단순 챗봇이 아니라 결제 직전 트랜잭션, 혜택 룰, 분류 모델, RAG, 관측 데이터를 한 흐름으로 묶어야 한다.",
        "Oracle DB는 금액·쿠폰·주문 상태 같은 정형 데이터를 안정적으로 관리하고, Vector Search는 정책/리뷰 같은 비정형 근거 검색을 담당한다.",
        "OCI Data Science는 분류/리스크 모델을 HTTP 예측 엔드포인트로 배포할 수 있어 앱 API에서 바로 호출하기 쉽다.",
        "OCI Generative AI는 금액 판정이 아니라 사용자 설명과 CTA 문구 생성에 제한해 환각 리스크를 낮춘다.",
    ]))
    story.append(PageBreak())

    section(story, "6. 구현 기술 스택")
    story.append(table([
        ["계층", "MVP 기술", "Oracle/OCI 확장", "데모에서 보여줄 것"],
        ["Frontend", "React/Next.js 결제 목업", "요기요 앱 결제 화면 내 체크 카드", "위험 카드, CTA, 금액 변화 설명"],
        ["API", "FastAPI", "OCI API Gateway + Functions", "단일 /safe-order/check 엔드포인트"],
        ["Orchestrator", "Python service", "OCI Functions 또는 OKE", "룰/모델/RAG 결과 병합"],
        ["Database", "SQLite/PostgreSQL", "Oracle Autonomous Database", "쿠폰 룰, 주문 스냅샷, 이벤트 저장"],
        ["ML", "scikit-learn/LightGBM", "OCI Data Science Model Deployment", "체크아웃 이슈 분류와 리스크 스코어"],
        ["RAG", "FAISS/로컬 검색", "Oracle AI Vector Search", "정책/FAQ/유사 이슈 의미 검색"],
        ["LLM", "프롬프트 템플릿", "OCI Generative AI Chat/Embeddings/Rerank", "사용자용 설명 생성"],
        ["Ops", "CSV 로그", "OCI Logging/Monitoring", "경고율·전환율·오탐률 관측"],
    ], [22 * mm, 39 * mm, 49 * mm, 47 * mm], repeat_rows=1))
    story.append(P("보안·개인정보 설계", STYLE["h2"]))
    story.append(table([
        ["항목", "설계 원칙", "구현 방식"],
        ["개인정보 최소화", "AI 모델에는 직접 식별자 미사용", "user_id는 해시 또는 세션 단위 익명키로 변환"],
        ["금액/정책 정확성", "LLM이 금액을 계산하지 않음", "Oracle DB 룰 엔진 결과만 설명에 사용"],
        ["장애 대응", "LLM/RAG 실패 시 결제 플로우 차단 금지", "룰 기반 경고와 고정 템플릿 fallback"],
        ["관측", "모델이 전환을 방해하지 않는지 감시", "경고율, 수정률, 결제 포기율, CS율 대시보드"],
    ], [35 * mm, 55 * mm, 67 * mm], repeat_rows=1))
    story.append(PageBreak())

    section(story, "7. 모델 및 데이터 설계")
    story.append(table([
        ["모델/엔진", "입력", "출력", "MVP 구현"],
        ["혜택 룰 엔진", "쿠폰, 포인트, 멤버십, 금액", "적용 가능/불가와 사유", "Python 룰 엔진 + DB 룰 테이블"],
        ["체크아웃 이슈 분류기", "리뷰/문의/이벤트 텍스트", "쿠폰 오류, 결제 오류 등", "TF-IDF + Logistic Regression"],
        ["주문 실패 리스크 모델", "가게 상태, 시간대, 주소/결제 특징", "low/medium/high", "샘플 피처 기반 리스크 스코어"],
        ["RAG 검색", "오류 코드와 사용자 상황", "관련 정책/유사 이슈", "Vector Search + Embeddings"],
        ["LLM 설명 레이어", "룰 결과, 리스크, 검색 근거", "사용자용 설명과 CTA", "OCI Generative AI Chat"],
    ], [34 * mm, 42 * mm, 38 * mm, 43 * mm], repeat_rows=1))
    story.append(P("핵심 데이터 테이블", STYLE["h2"]))
    story.append(table([
        ["테이블/저장소", "핵심 필드", "목적"],
        ["checkout_precheck_event", "event_id, cart_id, risk_level, issue_type, clicked_cta, order_success", "점검 노출과 주문 결과 학습"],
        ["coupon_rule", "coupon_id, min_order_amount, stackable, valid_time, member_only", "혜택 룰 엔진"],
        ["order_context_snapshot", "cart_total, final_total, address_valid, merchant_open", "리스크 모델 피처"],
        ["support_policy_docs", "policy_id, text, effective_date, embedding", "RAG 근거 문서"],
    ], [43 * mm, 70 * mm, 44 * mm], repeat_rows=1))
    story.append(PageBreak())

    section(story, "8. ML 운영·평가 설계")
    story.append(table([
        ["영역", "설계", "평가 지표"],
        ["라벨 데이터", "수집 리뷰와 커뮤니티 글을 checkout_app_reliability, issue_resolution 등으로 분류", "macro F1, 라벨별 precision/recall"],
        ["이슈 분류 모델", "텍스트를 쿠폰, 결제, 주소, 앱오류, 금액변동 등으로 세분화", "F1, high severity recall"],
        ["리스크 모델", "장바구니/쿠폰/주소/가게상태/시간대 특징으로 주문 실패 위험 예측", "AUC, calibration, high-risk precision"],
        ["RAG 품질", "정책 문서와 유사 리뷰를 검색해 설명 근거로 사용", "top-k hit rate, 근거 문서 정확도"],
        ["LLM 설명", "룰 결과와 검색 근거만 입력해 짧은 안내 생성", "금액/정책 환각률, CTA 클릭률"],
        ["운영 모니터링", "경고 노출 이후 수정/결제/이탈 이벤트 추적", "전환율 상승, 오탐 신고율, CS 감소율"],
    ], [34 * mm, 78 * mm, 45 * mm], repeat_rows=1))
    story.append(P("데이터 플라이휠", STYLE["h2"]))
    story.append(numbered([
        "공개 리뷰/커뮤니티 라벨 데이터로 초기 이슈 분류기를 만든다.",
        "MVP 데모에서는 합성 주문 이벤트와 룰 테이블로 결제 전 위험을 재현한다.",
        "본선에서는 Oracle DB에 쌓이는 precheck_event를 모델 재학습 데이터로 사용한다.",
        "경고가 실제 결제 완료율을 높이는지 A/B 테스트로 검증한다.",
    ]))
    story.append(PageBreak())

    section(story, "9. API 예시와 데모 시나리오")
    story.append(P("API 응답 예시", STYLE["h2"]))
    story.append(table([
        ["필드", "예시"],
        ["safe_order_score", "72"],
        ["risk_level", "medium"],
        ["issue 1", "쿠폰 최소주문금액이 2,000원 부족합니다. CTA: 메뉴 추가하기"],
        ["issue 2", "결제 예정금액이 장바구니보다 2,000원 높습니다. CTA: 금액 상세 보기"],
        ["llm_explanation", "현재 쿠폰 조건이 충족되지 않아 결제금액이 예상보다 높아질 수 있습니다."],
    ], [42 * mm, 115 * mm], first_col_fill=True))
    story.append(P("데모 시나리오", STYLE["h2"]))
    story.append(numbered([
        "사용자가 쿠폰 적용 후 결제 화면에 진입한다.",
        "안심주문 AI가 최소주문금액 부족과 결제금액 변동을 감지한다.",
        "사용자에게 '2,000원 이상 추가하면 쿠폰 적용 가능' 메시지와 메뉴 추가 CTA를 보여준다.",
        "사용자가 수정 후 결제하면 주문 성공 이벤트가 저장된다.",
    ]))
    story.append(PageBreak())

    section(story, "10. MVP와 본선 확장")
    story.append(table([
        ["구분", "예선/MVP", "본선/OCI 확장"],
        ["API", "FastAPI 로컬 서버", "OCI API Gateway + Functions 또는 OKE"],
        ["DB", "SQLite/PostgreSQL", "Oracle Autonomous Database"],
        ["모델", "scikit-learn 분류기", "OCI Data Science Model Deployment"],
        ["RAG", "로컬 FAISS 또는 단순 검색", "Oracle AI Vector Search + Generative AI Agents"],
        ["LLM", "프롬프트 기반 설명", "OCI Generative AI Chat/Embedding/Rerank"],
        ["관측", "CSV 로그", "OCI Logging/Monitoring"],
    ], [25 * mm, 61 * mm, 71 * mm], repeat_rows=1))
    story.append(P("4주 구현 계획", STYLE["h2"]))
    story.append(table([
        ["주차", "구현 내용", "산출물"],
        ["1주차", "라벨 데이터 정제, 오류 분류기, 룰 테이블 설계", "분류 모델 v1"],
        ["2주차", "혜택 룰 엔진, Checkout Risk API", "API MVP"],
        ["3주차", "LLM 설명, RAG 검색, 프론트 카드", "작동 데모"],
        ["4주차", "OCI 배포 구조 정리, 지표 대시보드, 발표자료", "본선형 패키지"],
    ], [20 * mm, 88 * mm, 49 * mm], repeat_rows=1))
    story.append(PageBreak())

    section(story, "11. 사업성, USP, AIDA")
    story.append(P("사업성", STYLE["h2"]))
    story.append(bullet([
        "결제 완료율 개선: 결제 직전 이탈을 줄이는 가장 직접적인 위치에 개입",
        "CS 비용 절감: 쿠폰/결제/취소 문의를 사전 예방",
        "프로모션 ROI 개선: 쿠폰이 실제로 적용되는 경험을 명확히 만들어 혜택 신뢰도 향상",
        "재방문율 방어: 주문 실패 경험 이후 이탈하는 사용자의 불신 완화",
    ]))
    story.append(P("사업성 검증 산식", STYLE["h2"]))
    story.append(table([
        ["목표", "계산식", "의미"],
        ["추가 주문 수", "결제 진입 세션 × 노출군 전환율 상승폭", "안심주문 AI가 만든 직접 매출 기여"],
        ["CS 절감", "쿠폰/결제/취소 문의 수 × 예방 가능 비율 × 건당 처리 비용", "고객센터 운영비 절감"],
        ["프로모션 효율", "쿠폰 노출 대비 실제 적용 성공률", "쿠폰이 혼란이 아니라 구매 촉진으로 작동하는지 확인"],
        ["신뢰 회복", "노출군 재주문율 - 미노출군 재주문율", "실패 경험 이후 이탈 방어"],
    ], [33 * mm, 68 * mm, 56 * mm], repeat_rows=1))
    story.append(P("A/B 테스트 설계", STYLE["h2"]))
    story.append(table([
        ["그룹", "경험", "측정"],
        ["Control", "기존 결제 화면", "기본 결제 완료율, 쿠폰/결제 CS율"],
        ["Treatment A", "룰 기반 안심주문 카드", "확정 오류 예방 효과"],
        ["Treatment B", "룰 + AI 설명 + CTA", "이해도와 수정 행동 증가 효과"],
    ], [34 * mm, 74 * mm, 49 * mm], repeat_rows=1))
    story.append(callout("USP", "요기요 안심주문 AI는 사후 고객센터가 아니라 결제 전 AI 안전망이다. 메뉴 추천보다 결제 완료에 가까운 지점에서 실제 주문 실패 원인을 직접 다룬다."))
    story.append(table([
        ["AIDA", "메시지", "제품 장치", "사업 효과"],
        ["Attention", "쿠폰 적용됐는데 결제 순간 금액이 바뀐 적 있나요?", "안심주문 체크 배지", "문제 인식"],
        ["Interest", "AI가 쿠폰, 최종금액, 주소, 배달 가능성을 한 번에 확인합니다.", "체크 결과 카드", "기능 이해"],
        ["Desire", "주문 실패와 고객센터 문의를 줄이고 안전한 주문 상태로 바꿔줍니다.", "수정 CTA와 이유 설명", "신뢰 상승"],
        ["Action", "안심주문으로 확인하고 결제하기", "결제 버튼 옆 CTA", "주문 완료율 개선"],
    ], [22 * mm, 58 * mm, 39 * mm, 38 * mm], repeat_rows=1))
    story.append(PageBreak())

    section(story, "12. 성공 지표와 리스크")
    story.append(P("성공 지표", STYLE["h2"]))
    story.append(bullet([
        "Primary: 결제 진입 대비 주문 완료율",
        "Guardrail: 경고 노출 후 결제 포기율",
        "Product: 경고 후 수정 CTA 클릭률, 수정 후 주문 성공률",
        "Ops: 쿠폰/결제/취소 관련 CS 문의율",
        "Trust: 해당 라벨의 앱 리뷰 부정 비중과 평균 별점 변화",
    ]))
    story.append(P("리스크와 대응", STYLE["h2"]))
    story.append(table([
        ["리스크", "대응"],
        ["AI가 과도하게 경고", "확정 오류와 추정 리스크를 UI에서 구분"],
        ["혜택 룰 변경", "Oracle DB 룰 테이블을 단일 진실 소스로 사용"],
        ["LLM 환각", "LLM은 룰/검색 결과만 설명하고 금액 판정은 하지 않음"],
        ["개인정보 우려", "사용자 식별자를 모델 학습에서 제거"],
        ["운영 데이터 부족", "MVP는 룰 기반+라벨 데이터로 시작, 본선에서 확장"],
    ], [45 * mm, 112 * mm], repeat_rows=1))
    story.append(P("참고 Oracle 문서: OCI Generative AI, Generative AI Agents, Embeddings, Oracle AI Vector Search, OCI Data Science Model Deployment, API Gateway/Functions, Object Storage 공식 문서를 기준으로 기술 스택을 구성했다.", STYLE["small"]))

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm,
        title="요기요 안심주문 AI 종합 기획서 Oracle 강화판",
        author="MS AI 엔지니어 과정",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)


def main():
    m = metrics()
    make_architecture_image()
    MD_PATH.write_text(build_markdown(m), encoding="utf-8")
    build_pdf(m)
    print(MD_PATH)
    print(PDF_PATH)
    print(ARCH_IMG)


register_fonts()
STYLE = styles()


if __name__ == "__main__":
    main()
