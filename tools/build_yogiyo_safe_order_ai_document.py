import csv
import json
from collections import Counter
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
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
OUT = ROOT / "outputs" / "yogiyo_safe_order_ai"
OUT.mkdir(parents=True, exist_ok=True)

PDF_PATH = OUT / "요기요_안심주문AI_종합기획서.pdf"
MD_PATH = OUT / "요기요_안심주문AI_종합기획서.md"

FONT_DIR = Path("C:/Windows/Fonts")
REG = "Malgun"
BOLD = "Malgun-Bold"


def register_fonts():
    pdfmetrics.registerFont(TTFont(REG, str(FONT_DIR / "malgun.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, str(FONT_DIR / "malgunbd.ttf")))


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def get_metrics():
    labeled = read_csv(DATA / "labeled_food_delivery_user_voice.csv")
    selection = read_json(DATA / "business_feasibility_selection.json")
    opportunity = next(x for x in selection if x["feature"] == "AI 주문 전 체크아웃 오류 방지")
    source_counts = Counter(r["source"] for r in labeled)
    label_counts = Counter(r["primary_need_label"] for r in labeled)
    target = [r for r in labeled if r["primary_need_label"] == "checkout_app_reliability"]
    by_app = Counter((r.get("app_name") or r.get("platform_section") or "unknown") for r in target)
    examples = [
        r
        for r in target
        if r["severity_label"] == "high" and r.get("text")
    ][:4]
    return {
        "total_rows": len(labeled),
        "source_counts": source_counts,
        "label_counts": label_counts,
        "opportunity": opportunity,
        "target_count": len(target),
        "target_pain": sum(1 for r in target if r["request_type"] in {"pain_point", "want_request"}),
        "target_high": sum(1 for r in target if r["severity_label"] == "high"),
        "target_negative": sum(1 for r in target if r["sentiment_label"] == "negative"),
        "target_by_app": by_app,
        "examples": examples,
    }


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)


def build_markdown(metrics):
    opp = metrics["opportunity"]
    source_counts = metrics["source_counts"]
    label_counts = metrics["label_counts"]
    lines = []
    lines.append("# 요기요 안심주문 AI 종합 기획서")
    lines.append("")
    lines.append("## 1. Executive Summary")
    lines.append("")
    lines.append(
        "요기요 안심주문 AI는 결제 직전 사용자의 주문을 점검해 쿠폰 적용 실패, 최종금액 변동, "
        "주소/요청사항 누락, 주문 실패 가능성을 미리 알려주는 AI 기반 주문 안전망이다."
    )
    lines.append("")
    lines.append(
        f"공개 사용자 반응 {metrics['total_rows']:,}건을 라벨링한 결과, `앱/결제/쿠폰 오류`는 "
        f"{metrics['target_count']}건으로 확인됐고, 이 중 pain/want 신호가 {metrics['target_pain']}건, "
        f"고심각도 신호가 {metrics['target_high']}건이었다. 사업성·구현 가능성 기준 최종 선정 점수는 "
        f"{opp['selection_score']}점으로 전체 후보 중 1위다."
    )
    lines.append("")
    lines.append("## 2. 데이터 기반 선정 근거")
    lines.append("")
    lines.append(md_table(
        ["데이터 소스", "수집량"],
        [
            ["Google Play 리뷰", source_counts["google_play"]],
            ["DCInside", source_counts["dcinside"]],
            ["Reddit", source_counts["reddit"]],
            ["총합", metrics["total_rows"]],
        ],
    ))
    lines.append("")
    lines.append(md_table(
        ["AI 적용 후보", "선정 점수", "데이터 점수", "즉시 적용성", "AI 적합성", "핵심 근거"],
        [
            [
                "AI 주문 전 체크아웃 오류 방지",
                opp["selection_score"],
                opp["data_score"],
                opp["immediate_feasibility"],
                opp["ai_fit_score"],
                f"n={opp['n']}, pain/want={opp['pain_or_want']}, high={opp['high']}, avg rating={opp['google_avg_rating']}",
            ]
        ],
    ))
    lines.append("")
    lines.append("상위 페인 포인트 분포:")
    for label, count in label_counts.most_common(8):
        lines.append(f"- {label}: {count}")
    lines.append("")
    lines.append("## 3. 문제 정의")
    lines.append("")
    lines.append(
        "소비자는 메뉴를 고르는 단계보다 결제 직전과 주문 확정 직후에 더 큰 불안을 경험한다. "
        "쿠폰이 적용된 줄 알았는데 결제 단계에서 풀리거나, 최종금액이 바뀌거나, 주소·요청사항 누락으로 "
        "주문 실패가 발생하면 사용자는 즉시 이탈하고 앱 신뢰를 잃는다."
    )
    lines.append("")
    lines.append("핵심 고객 문제:")
    lines.append("- 결제 직전 쿠폰·포인트·멤버십 적용 여부를 확신하기 어렵다.")
    lines.append("- 주문 확정 전 최종금액 변동, 배달불가, 품절, 주소 오류를 늦게 알게 된다.")
    lines.append("- 실패 후 환불/취소/고객센터로 넘어가면 회복 비용이 커진다.")
    lines.append("")
    lines.append("## 4. PRD")
    lines.append("")
    lines.append("### 제품 목표")
    lines.append("- 결제 직전 주문 실패 가능성을 줄여 주문 전환율과 신뢰도를 높인다.")
    lines.append("- 쿠폰/혜택/최종금액 관련 혼란을 줄여 고객센터 접촉과 부정 리뷰를 줄인다.")
    lines.append("- 주문 전 사용자가 납득할 수 있는 설명을 제공해 요기요 앱 사용 경험을 개선한다.")
    lines.append("")
    lines.append("### 핵심 사용자")
    lines.append("- 가격 민감 사용자: 쿠폰, 무료배달, 멤버십 혜택을 놓치고 싶지 않은 사용자")
    lines.append("- 반복 주문 사용자: 빠르게 주문하되 실패 위험은 줄이고 싶은 사용자")
    lines.append("- 문제 경험 사용자: 지연/취소/환불 경험 이후 결제 전 확인 욕구가 커진 사용자")
    lines.append("")
    lines.append("### P0 기능")
    lines.append("- 결제 직전 쿠폰 적용 여부와 적용 실패 사유 탐지")
    lines.append("- 장바구니 금액과 결제 직전 최종금액 차이 탐지")
    lines.append("- 주소, 요청사항, 결제수단, 최소주문금액, 배달 가능 조건 점검")
    lines.append("- 품절/배달불가/주문 취소 가능성이 높은 조건 사전 경고")
    lines.append("- AI가 사용자에게 짧고 이해 가능한 이유와 해결 버튼을 제시")
    lines.append("")
    lines.append("### P1 기능")
    lines.append("- 가장 유리한 쿠폰/포인트/멤버십 조합 추천")
    lines.append("- 최근 리뷰 기반 배달 지연·누락 리스크 경고")
    lines.append("- 문제 발생 시 환불/취소 대응 가이드")
    lines.append("")
    lines.append("### 비목표")
    lines.append("- 실제 환불 승인 여부를 AI가 단독 결정하지 않는다.")
    lines.append("- 라이더 배차나 도착 시간을 보장하지 않는다.")
    lines.append("- 고객센터를 대체하지 않고, 문제 발생 전 예방과 초기 안내에 집중한다.")
    lines.append("")
    lines.append("## 5. AI 아키텍처")
    lines.append("")
    lines.append("### 핵심 컴포넌트")
    lines.append("- 모바일 앱: 결제 직전 안심주문 체크 카드와 경고/해결 CTA 표시")
    lines.append("- Checkout Risk API: 장바구니, 쿠폰, 결제, 주소, 가게 상태를 받아 리스크 점수 산출")
    lines.append("- 혜택 룰 엔진: 쿠폰, 포인트, 멤버십, 최소주문금액 적용 조건 계산")
    lines.append("- ML 리스크 모델: 과거 실패/취소/쿠폰 오류 패턴 기반 위험도 예측")
    lines.append("- LLM 설명 레이어: 사용자가 이해할 수 있는 이유와 해결 행동을 자연어로 생성")
    lines.append("- 피드백 루프: 경고 클릭, 수정, 주문 성공/실패 데이터를 모델 개선에 반영")
    lines.append("")
    lines.append("### 데이터 흐름")
    lines.append("1. 사용자가 결제 화면에 진입한다.")
    lines.append("2. 앱이 장바구니, 쿠폰, 주소, 요청사항, 결제수단, 가게/메뉴 상태를 Checkout Risk API로 보낸다.")
    lines.append("3. 룰 엔진이 확정 가능한 오류를 먼저 탐지한다.")
    lines.append("4. ML 모델이 실패 가능성, 금액 변동 가능성, 배달불가 가능성을 점수화한다.")
    lines.append("5. LLM 설명 레이어가 경고 사유와 해결 행동을 1~2문장으로 제시한다.")
    lines.append("6. 사용자가 수정 후 주문하면 결과가 피드백 데이터로 저장된다.")
    lines.append("")
    lines.append("## 6. MVP 구현 계획")
    lines.append("")
    lines.append(md_table(
        ["단계", "구현 내용", "산출물"],
        [
            ["1주차", "라벨링 데이터 기반 오류/불만 텍스트 분류기 구축", "체크아웃 오류 분류 모델"],
            ["2주차", "쿠폰/최종금액/주소/요청사항 룰 엔진 구현", "주문 전 점검 API"],
            ["3주차", "리스크 점수와 LLM 설명 생성 연결", "안심주문 AI 데모"],
            ["4주차", "프론트 화면, 지표 대시보드, 발표 시나리오 정리", "작동 MVP와 PT 자료"],
        ],
    ))
    lines.append("")
    lines.append("권장 기술:")
    lines.append("- 모델: TF-IDF/Logistic Regression 또는 LightGBM 기반 분류, 이후 KoELECTRA/KoBERT로 확장")
    lines.append("- API: FastAPI")
    lines.append("- 저장소: PostgreSQL 또는 Oracle Cloud 제공 DB 환경")
    lines.append("- 설명 생성: LLM + 정책/쿠폰 룰 RAG")
    lines.append("- 프론트: React 기반 결제 전 점검 카드")
    lines.append("")
    lines.append("## 7. 사업성")
    lines.append("")
    lines.append("직접 사업 효과:")
    lines.append("- 결제 직전 이탈 감소: 오류와 금액 혼란을 줄이면 주문 완료율 개선 가능")
    lines.append("- 고객센터 비용 감소: 쿠폰/결제/취소 관련 문의를 사전 예방")
    lines.append("- 신뢰도 회복: 주문 실패 경험이 반복되는 사용자의 재방문 저하를 완화")
    lines.append("- 혜택 사용성 강화: 요기요의 쿠폰/포인트/멤버십 가치를 사용자가 더 명확히 체감")
    lines.append("")
    lines.append("성과 산식:")
    lines.append("- 추가 주문 수 = 결제 진입 세션 수 × 주문 완료율 개선폭")
    lines.append("- 절감 CS = 쿠폰/결제/취소 문의 수 × 예방 가능 비율")
    lines.append("- 신뢰 개선 = 안심주문 체크 노출군의 재주문율 - 미노출군의 재주문율")
    lines.append("")
    lines.append("## 8. USP")
    lines.append("")
    lines.append(
        "**요기요 안심주문 AI의 USP는 ‘주문 실패를 사후 처리하는 고객센터’가 아니라 "
        "‘실패 전에 막아주는 결제 전 AI 안전망’이라는 점이다.**"
    )
    lines.append("")
    lines.append("차별점:")
    lines.append("- 예방형: 문제가 발생한 뒤 안내하지 않고 결제 전에 위험을 감지")
    lines.append("- 설명 가능: 단순 경고가 아니라 어떤 조건 때문에 위험한지 설명")
    lines.append("- 주문 전환 직접 연결: 추천이나 리뷰 요약보다 결제 완료 단계에 더 가까움")
    lines.append("- 데이터 기반: 가장 높은 선정 점수와 pain/want 240건의 근거 보유")
    lines.append("")
    lines.append("## 9. AIDA 모델")
    lines.append("")
    lines.append(md_table(
        ["단계", "사용자 메시지", "제품 장치", "사업 효과"],
        [
            ["Attention", "쿠폰 적용됐는데 결제 순간 금액이 바뀐 적 있나요?", "결제 전 안심주문 체크 배지", "불안/주의 환기"],
            ["Interest", "AI가 쿠폰, 최종금액, 주소, 배달 가능성을 한 번에 확인합니다.", "체크 결과 카드", "기능 이해"],
            ["Desire", "주문 실패와 고객센터 문의를 줄이고, 가장 안전한 주문 상태로 바꿔줍니다.", "수정 CTA와 이유 설명", "신뢰와 전환 의도 상승"],
            ["Action", "안심주문으로 확인하고 결제하기", "결제 버튼 옆 CTA", "주문 완료율 개선"],
        ],
    ))
    lines.append("")
    lines.append("## 10. 성공 지표")
    lines.append("")
    lines.append("- 결제 진입 대비 주문 완료율")
    lines.append("- 쿠폰/결제 오류 관련 고객센터 문의율")
    lines.append("- 결제 직전 금액 변동으로 인한 이탈률")
    lines.append("- 안심주문 경고 후 수정 완료율")
    lines.append("- 안심주문 노출군의 재주문율과 앱 리뷰 평점 변화")
    lines.append("")
    lines.append("## 11. 리스크와 대응")
    lines.append("")
    lines.append(md_table(
        ["리스크", "대응"],
        [
            ["AI가 과도하게 경고해 전환을 방해", "룰 기반 확정 오류와 ML 추정 경고를 UI에서 구분"],
            ["쿠폰/혜택 룰이 바뀌어 설명이 틀림", "혜택 룰 엔진을 단일 소스로 두고 LLM은 설명만 생성"],
            ["환불 가능성 표현의 법적/정책 리스크", "확정 표현 대신 '가능성/필요 증빙/문의 경로'로 제한"],
            ["개인정보 과수집 우려", "주문 맥락 최소 데이터만 사용하고 민감정보는 저장하지 않음"],
        ],
    ))
    lines.append("")
    lines.append("## 12. 최종 제안")
    lines.append("")
    lines.append(
        "공모전 주제에 가장 적합한 제안은 `요기요 안심주문 AI`다. 데이터상 가장 큰 즉시 페인 포인트가 "
        "앱/결제/쿠폰 오류였고, 사업적으로는 결제 완료율과 고객센터 비용에 직접 연결되며, 기술적으로는 "
        "룰 엔진·분류 모델·LLM 설명 레이어를 결합해 해커톤 MVP로 구현 가능하다."
    )
    lines.append("")
    lines.append("출처: 로컬 수집 데이터셋 `labeled_food_delivery_user_voice.csv`, `business_feasibility_selection.json`")
    return "\n".join(lines)


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName=BOLD,
            fontSize=22,
            leading=28,
            textColor=colors.HexColor("#1F4D78"),
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["BodyText"],
            fontName=BOLD,
            fontSize=12,
            leading=17,
            textColor=colors.HexColor("#2E74B5"),
            alignment=TA_CENTER,
            spaceAfter=12,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName=BOLD,
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#2E74B5"),
            spaceBefore=8,
            spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName=BOLD,
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#1F4D78"),
            spaceBefore=6,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=9,
            leading=13.5,
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=7.5,
            leading=10.5,
            textColor=colors.HexColor("#666666"),
        ),
        "callout_label": ParagraphStyle(
            "callout_label",
            parent=base["BodyText"],
            fontName=BOLD,
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#1F4D78"),
        ),
        "callout_body": ParagraphStyle(
            "callout_body",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=9,
            leading=13,
        ),
    }


def P(text, style):
    text = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("**", "")
    return Paragraph(text.replace("\n", "<br/>"), style)


def bullet(items, st):
    return ListFlowable(
        [ListItem(P(item, st), leftIndent=0) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=13,
        bulletFontName=REG,
        bulletFontSize=6.5,
        bulletOffsetY=1,
    )


def numbered(items, st):
    return ListFlowable(
        [ListItem(P(item, st), leftIndent=0) for item in items],
        bulletType="1",
        leftIndent=15,
        bulletFontName=REG,
        bulletFontSize=8.5,
        bulletOffsetY=0,
    )


def table(data, widths, repeat_rows=0, first_col_fill=False):
    st = STYLE
    processed = [
        [cell if hasattr(cell, "wrap") else P(str(cell), st["body"]) for cell in row]
        for row in data
    ]
    t = Table(processed, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    commands = [
        ("FONTNAME", (0, 0), (-1, -1), REG),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9DEE8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if repeat_rows:
        commands += [
            ("BACKGROUND", (0, 0), (-1, repeat_rows - 1), colors.HexColor("#F2F4F7")),
            ("FONTNAME", (0, 0), (-1, repeat_rows - 1), BOLD),
            ("TEXTCOLOR", (0, 0), (-1, repeat_rows - 1), colors.HexColor("#1F4D78")),
        ]
    if first_col_fill:
        commands += [
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F2F4F7")),
            ("FONTNAME", (0, 0), (0, -1), BOLD),
        ]
    t.setStyle(TableStyle(commands))
    return t


def callout(label, body):
    t = Table(
        [[P(label, STYLE["callout_label"]), P(body, STYLE["callout_body"])]],
        colWidths=[29 * mm, 126 * mm],
        hAlign="LEFT",
    )
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F6F9")),
                ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#CAD6E6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return KeepTogether([t, Spacer(1, 6)])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(REG, 7.3)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(18 * mm, 11 * mm, "요기요 안심주문 AI 종합 기획서")
    canvas.drawRightString(192 * mm, 11 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


def add_section(story, title):
    story.append(P(title, STYLE["h1"]))


def build_pdf(metrics):
    opp = metrics["opportunity"]
    story = []
    story += [
        Spacer(1, 12),
        P("요기요 안심주문 AI", STYLE["title"]),
        P("결제 직전 주문 실패를 막는 AI 기반 체크아웃 안전망", STYLE["subtitle"]),
        callout(
            "핵심 제안",
            f"공개 사용자 반응 {metrics['total_rows']:,}건을 라벨링한 결과, 앱/결제/쿠폰 오류가 "
            f"{metrics['target_count']}건 확인됐고 pain/want {metrics['target_pain']}건, "
            f"고심각도 {metrics['target_high']}건으로 나타났다. 사업성·구현 가능성 선정 점수는 "
            f"{opp['selection_score']}점으로 전체 후보 중 1위다.",
        ),
        table(
            [
                ["선정 아이템", "AI 주문 전 체크아웃 오류 방지"],
                ["제품명", "요기요 안심주문 AI"],
                ["핵심 가치", "쿠폰, 최종금액, 주소, 요청사항, 주문 실패 위험을 결제 전에 점검"],
                ["사업 연결", "주문 완료율 개선, 고객센터 비용 감소, 앱 신뢰도 회복"],
            ],
            [31 * mm, 124 * mm],
            first_col_fill=True,
        ),
        Spacer(1, 8),
        table(
            [
                ["소스", "수집량"],
                ["Google Play", metrics["source_counts"]["google_play"]],
                ["DCInside", metrics["source_counts"]["dcinside"]],
                ["Reddit", metrics["source_counts"]["reddit"]],
                ["총합", metrics["total_rows"]],
            ],
            [45 * mm, 40 * mm],
            first_col_fill=True,
        ),
        PageBreak(),
    ]

    add_section(story, "1. 데이터 기반 선정 근거")
    story.append(
        table(
            [
                ["AI 적용 후보", "선정", "데이터", "즉시 적용", "AI 적합", "근거"],
                [
                    "주문 전 체크아웃 오류 방지",
                    opp["selection_score"],
                    opp["data_score"],
                    opp["immediate_feasibility"],
                    opp["ai_fit_score"],
                    f"n={opp['n']}, pain/want={opp['pain_or_want']}, high={opp['high']}, 별점={opp['google_avg_rating']}",
                ],
                ["문제 해결·환불 안내", "77.7", "82.9", "72", "76", "아픔은 크지만 정책/CS 연동 부담"],
                ["배달 리스크 예측", "71.1", "69.7", "62", "90", "실시간 배차/거리 데이터 의존"],
                ["리뷰 신뢰 요약", "68.5", "41.5", "88", "95", "구현은 쉽지만 직접 페인 강도 낮음"],
                ["최종금액·혜택 최적화", "68.4", "47.5", "84", "88", "보조 기능으로 강함"],
            ],
            [39 * mm, 18 * mm, 18 * mm, 20 * mm, 18 * mm, 44 * mm],
            repeat_rows=1,
        )
    )
    story.append(Spacer(1, 8))
    story.append(P("해석", STYLE["h2"]))
    story.append(P(
        "선정 후보 중 체크아웃 오류 방지는 데이터 신호와 즉시 적용 가능성이 동시에 높다. "
        "환불/고객센터 문제는 더 고통스럽지만 사후 처리 영역이라 정책과 운영 연동 부담이 크고, "
        "배달 리스크 예측은 AI 적합성이 높지만 실시간 운영 데이터 의존도가 높다.",
        STYLE["body"],
    ))
    story.append(PageBreak())

    add_section(story, "2. 문제 정의와 PRD")
    story.append(P(
        "소비자는 메뉴를 고르는 단계보다 결제 직전과 주문 확정 직후에 더 큰 불안을 경험한다. "
        "쿠폰이 적용된 줄 알았는데 결제 단계에서 풀리거나, 최종금액이 바뀌거나, 주소·요청사항 누락으로 "
        "주문 실패가 발생하면 즉시 이탈하고 앱 신뢰를 잃는다.",
        STYLE["body"],
    ))
    story.append(P("제품 목표", STYLE["h2"]))
    story.append(bullet([
        "결제 직전 주문 실패 가능성을 줄여 주문 전환율과 신뢰도를 높인다.",
        "쿠폰/혜택/최종금액 관련 혼란을 줄여 고객센터 접촉과 부정 리뷰를 줄인다.",
        "사용자가 납득할 수 있는 설명을 제공해 요기요 앱 사용 경험을 개선한다.",
    ], STYLE["body"]))
    story.append(P("P0 요구사항", STYLE["h2"]))
    story.append(bullet([
        "결제 직전 쿠폰 적용 여부와 적용 실패 사유 탐지",
        "장바구니 금액과 결제 직전 최종금액 차이 탐지",
        "주소, 요청사항, 결제수단, 최소주문금액, 배달 가능 조건 점검",
        "품절/배달불가/주문 취소 가능성이 높은 조건 사전 경고",
        "AI가 사용자에게 짧고 이해 가능한 이유와 해결 버튼 제시",
    ], STYLE["body"]))
    story.append(P("비목표", STYLE["h2"]))
    story.append(bullet([
        "실제 환불 승인 여부를 AI가 단독 결정하지 않는다.",
        "라이더 배차나 도착 시간을 보장하지 않는다.",
        "고객센터를 대체하지 않고 문제 발생 전 예방과 초기 안내에 집중한다.",
    ], STYLE["body"]))
    story.append(PageBreak())

    add_section(story, "3. AI 아키텍처")
    story.append(
        table(
            [
                ["계층", "역할"],
                ["모바일 앱", "결제 직전 안심주문 체크 카드, 경고, 수정 CTA 표시"],
                ["Checkout Risk API", "장바구니, 쿠폰, 결제, 주소, 가게 상태를 받아 리스크 점수 산출"],
                ["혜택 룰 엔진", "쿠폰, 포인트, 멤버십, 최소주문금액 적용 조건 계산"],
                ["ML 리스크 모델", "과거 실패/취소/쿠폰 오류 패턴 기반 위험도 예측"],
                ["LLM 설명 레이어", "경고 사유와 해결 행동을 쉬운 문장으로 생성"],
                ["피드백 루프", "경고 클릭, 수정, 주문 성공/실패 데이터를 모델 개선에 반영"],
            ],
            [35 * mm, 122 * mm],
            repeat_rows=1,
        )
    )
    story.append(P("데이터 흐름", STYLE["h2"]))
    story.append(numbered([
        "사용자가 결제 화면에 진입한다.",
        "앱이 장바구니, 쿠폰, 주소, 요청사항, 결제수단, 가게/메뉴 상태를 Checkout Risk API로 보낸다.",
        "룰 엔진이 확정 가능한 오류를 먼저 탐지한다.",
        "ML 모델이 실패 가능성, 금액 변동 가능성, 배달불가 가능성을 점수화한다.",
        "LLM 설명 레이어가 경고 사유와 해결 행동을 1~2문장으로 제시한다.",
        "사용자가 수정 후 주문하면 결과가 피드백 데이터로 저장된다.",
    ], STYLE["body"]))
    story.append(PageBreak())

    add_section(story, "4. MVP 구현 계획")
    story.append(
        table(
            [
                ["단계", "구현 내용", "산출물"],
                ["1주차", "라벨링 데이터 기반 오류/불만 텍스트 분류기 구축", "체크아웃 오류 분류 모델"],
                ["2주차", "쿠폰/최종금액/주소/요청사항 룰 엔진 구현", "주문 전 점검 API"],
                ["3주차", "리스크 점수와 LLM 설명 생성 연결", "안심주문 AI 데모"],
                ["4주차", "프론트 화면, 지표 대시보드, 발표 시나리오 정리", "작동 MVP와 PT 자료"],
            ],
            [22 * mm, 83 * mm, 52 * mm],
            repeat_rows=1,
        )
    )
    story.append(P("권장 기술", STYLE["h2"]))
    story.append(bullet([
        "모델: TF-IDF/Logistic Regression 또는 LightGBM 기반 분류, 이후 KoELECTRA/KoBERT로 확장",
        "API: FastAPI",
        "저장소: PostgreSQL 또는 본선에서 제공되는 Oracle Cloud DB 환경",
        "설명 생성: LLM + 정책/쿠폰 룰 RAG",
        "프론트: React 기반 결제 전 점검 카드",
    ], STYLE["body"]))
    story.append(P("데모 시나리오", STYLE["h2"]))
    story.append(bullet([
        "쿠폰 적용 조건 미충족: AI가 '최소주문금액 2,000원 부족'을 감지하고 메뉴 추가 CTA 제공",
        "결제 직전 금액 변동: 장바구니 금액과 결제금액 차이를 표시하고 원인을 설명",
        "주소/요청사항 누락: 배달 실패 위험을 경고하고 수정 화면으로 이동",
    ], STYLE["body"]))
    story.append(PageBreak())

    add_section(story, "5. 사업성")
    story.append(P("직접 사업 효과", STYLE["h2"]))
    story.append(bullet([
        "결제 직전 이탈 감소: 오류와 금액 혼란을 줄이면 주문 완료율 개선 가능",
        "고객센터 비용 감소: 쿠폰/결제/취소 관련 문의를 사전 예방",
        "신뢰도 회복: 주문 실패 경험이 반복되는 사용자의 재방문 저하를 완화",
        "혜택 사용성 강화: 요기요의 쿠폰/포인트/멤버십 가치를 사용자가 더 명확히 체감",
    ], STYLE["body"]))
    story.append(P("성과 산식", STYLE["h2"]))
    story.append(bullet([
        "추가 주문 수 = 결제 진입 세션 수 × 주문 완료율 개선폭",
        "절감 CS = 쿠폰/결제/취소 문의 수 × 예방 가능 비율",
        "신뢰 개선 = 안심주문 체크 노출군의 재주문율 - 미노출군의 재주문율",
    ], STYLE["body"]))
    story.append(P("왜 바로 적용 가능한가", STYLE["h2"]))
    story.append(bullet([
        "초기 MVP는 운영 시스템 전체를 바꾸지 않고 결제 전 점검 레이어로 붙일 수 있다.",
        "정확한 정책 판단은 룰 엔진이 담당하고, AI는 리스크 분류와 설명을 담당해 위험을 낮출 수 있다.",
        "결제 직전 화면은 주문 전환에 가까워 사업 임팩트를 측정하기 쉽다.",
    ], STYLE["body"]))
    story.append(PageBreak())

    add_section(story, "6. USP와 AIDA")
    story.append(callout(
        "USP",
        "요기요 안심주문 AI는 주문 실패를 사후 처리하는 고객센터가 아니라, 실패 전에 막아주는 결제 전 AI 안전망이다.",
    ))
    story.append(bullet([
        "예방형: 문제가 발생한 뒤 안내하지 않고 결제 전에 위험을 감지",
        "설명 가능: 단순 경고가 아니라 어떤 조건 때문에 위험한지 설명",
        "주문 전환 직접 연결: 추천이나 리뷰 요약보다 결제 완료 단계에 더 가까움",
        "데이터 기반: 선정 점수 89.7점, pain/want 240건의 근거 보유",
    ], STYLE["body"]))
    story.append(
        table(
            [
                ["AIDA", "사용자 메시지", "제품 장치", "사업 효과"],
                ["Attention", "쿠폰 적용됐는데 결제 순간 금액이 바뀐 적 있나요?", "안심주문 체크 배지", "불안/주의 환기"],
                ["Interest", "AI가 쿠폰, 최종금액, 주소, 배달 가능성을 한 번에 확인합니다.", "체크 결과 카드", "기능 이해"],
                ["Desire", "주문 실패와 고객센터 문의를 줄이고 안전한 주문 상태로 바꿔줍니다.", "수정 CTA와 이유 설명", "신뢰와 전환 의도 상승"],
                ["Action", "안심주문으로 확인하고 결제하기", "결제 버튼 옆 CTA", "주문 완료율 개선"],
            ],
            [23 * mm, 57 * mm, 38 * mm, 39 * mm],
            repeat_rows=1,
        )
    )
    story.append(PageBreak())

    add_section(story, "7. 성공 지표와 리스크")
    story.append(P("성공 지표", STYLE["h2"]))
    story.append(bullet([
        "결제 진입 대비 주문 완료율",
        "쿠폰/결제 오류 관련 고객센터 문의율",
        "결제 직전 금액 변동으로 인한 이탈률",
        "안심주문 경고 후 수정 완료율",
        "안심주문 노출군의 재주문율과 앱 리뷰 평점 변화",
    ], STYLE["body"]))
    story.append(P("리스크와 대응", STYLE["h2"]))
    story.append(
        table(
            [
                ["리스크", "대응"],
                ["AI가 과도하게 경고해 전환을 방해", "룰 기반 확정 오류와 ML 추정 경고를 UI에서 구분"],
                ["쿠폰/혜택 룰이 바뀌어 설명이 틀림", "혜택 룰 엔진을 단일 소스로 두고 LLM은 설명만 생성"],
                ["환불 가능성 표현의 정책 리스크", "확정 표현 대신 가능성, 필요 증빙, 문의 경로로 제한"],
                ["개인정보 과수집 우려", "주문 맥락 최소 데이터만 사용하고 민감정보는 저장하지 않음"],
            ],
            [51 * mm, 106 * mm],
            repeat_rows=1,
        )
    )
    story.append(Spacer(1, 8))
    story.append(P(
        "최종 제안: 공모전 주제에 가장 적합한 제안은 요기요 안심주문 AI다. 데이터상 가장 큰 즉시 페인 포인트가 "
        "앱/결제/쿠폰 오류였고, 사업적으로는 결제 완료율과 고객센터 비용에 직접 연결되며, 기술적으로는 룰 엔진·분류 모델·LLM 설명 레이어를 결합해 해커톤 MVP로 구현 가능하다.",
        STYLE["body"],
    ))
    story.append(P(
        "출처: 로컬 수집 데이터셋 labeled_food_delivery_user_voice.csv, business_feasibility_selection.json",
        STYLE["small"],
    ))

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="요기요 안심주문 AI 종합 기획서",
        author="MS AI 엔지니어 과정",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)


def main():
    metrics = get_metrics()
    MD_PATH.write_text(build_markdown(metrics), encoding="utf-8")
    build_pdf(metrics)
    print(MD_PATH)
    print(PDF_PATH)


register_fonts()
STYLE = styles()


if __name__ == "__main__":
    main()
