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
OUT = ROOT / "outputs"
PDF_PATH = OUT / "팀명미정_요기픽_AI주문코치_기획안.pdf"

FONT_DIR = Path("C:/Windows/Fonts")
REG = "Malgun"
BOLD = "Malgun-Bold"


def register_fonts():
    pdfmetrics.registerFont(TTFont(REG, str(FONT_DIR / "malgun.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, str(FONT_DIR / "malgunbd.ttf")))


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName=BOLD,
            fontSize=25,
            leading=32,
            textColor=colors.HexColor("#2E74B5"),
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["BodyText"],
            fontName=BOLD,
            fontSize=13,
            leading=19,
            textColor=colors.HexColor("#1F4D78"),
            alignment=TA_CENTER,
            spaceAfter=12,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=9.7,
            leading=15,
            alignment=TA_LEFT,
            spaceAfter=6,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=8.1,
            leading=12,
            textColor=colors.HexColor("#666666"),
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
            fontSize=11.2,
            leading=15,
            textColor=colors.HexColor("#1F4D78"),
            spaceBefore=6,
            spaceAfter=4,
        ),
        "callout_label": ParagraphStyle(
            "callout_label",
            parent=base["BodyText"],
            fontName=BOLD,
            fontSize=9.4,
            leading=13,
            textColor=colors.HexColor("#1F4D78"),
            spaceAfter=3,
        ),
        "callout_body": ParagraphStyle(
            "callout_body",
            parent=base["BodyText"],
            fontName=REG,
            fontSize=9.4,
            leading=14,
            spaceAfter=0,
        ),
    }


def P(text, style):
    return Paragraph(text.replace("\n", "<br/>"), style)


def bullet(items, st):
    return ListFlowable(
        [ListItem(P(item, st), leftIndent=0) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=14,
        bulletFontName=REG,
        bulletFontSize=7,
        bulletOffsetY=1,
    )


def numbered(items, st):
    return ListFlowable(
        [ListItem(P(item, st), leftIndent=0) for item in items],
        bulletType="1",
        leftIndent=16,
        bulletFontName=REG,
        bulletFontSize=9,
        bulletOffsetY=0,
    )


def table(data, widths, repeat_rows=0, first_col_fill=False):
    processed = []
    for row in data:
        processed.append([
            cell if hasattr(cell, "wrap") else P(str(cell), styles_cache["body"])
            for cell in row
        ])
    t = Table(processed, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    commands = [
        ("FONTNAME", (0, 0), (-1, -1), REG),
        ("FONTSIZE", (0, 0), (-1, -1), 8.4),
        ("LEADING", (0, 0), (-1, -1), 12),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9DEE8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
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
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1F4D78")),
        ]
    t.setStyle(TableStyle(commands))
    return t


def callout(label, body):
    content = [[P(label, styles_cache["callout_label"]), P(body, styles_cache["callout_body"])]]
    t = Table(content, colWidths=[31 * mm, 126 * mm], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F6F9")),
                ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#CAD6E6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([t, Spacer(1, 7)])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(REG, 7.5)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(18 * mm, 11 * mm, "요기요 X 오라클 해커톤 | 요기픽(YogiPick) 기획안")
    canvas.drawRightString(192 * mm, 11 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


def build():
    OUT.mkdir(exist_ok=True)
    register_fonts()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="요기픽(YogiPick) AI 주문 코치 기획안",
        author="팀명 미정",
    )

    story = []
    s = styles_cache

    story += [
        Spacer(1, 20),
        P("요기픽(YogiPick)", s["title"]),
        P("상황·취향·리뷰를 읽고 오늘의 한 끼를 추천하는 AI 주문 코치", s["subtitle"]),
        P(
            "요기요 앱 안에서 사용자의 주문 맥락, 날씨, 예산, 선호, 리뷰 신뢰도를 함께 분석해 "
            "대화형으로 메뉴를 추천하고, 주문 후 피드백으로 다시 학습하는 초개인화 AI 서비스 제안",
            s["body"],
        ),
        Spacer(1, 8),
        table(
            [
                ["공모전", "요기요 X 오라클 해커톤 - 맛있는 일상, AI로 잇(IT)다"],
                ["공모 주제", "AI를 활용하여 요기요 앱 사용 경험을 향상시킬 수 있는 아이디어"],
                ["제출 팀명", "팀명 미정"],
                ["작성일", "2026.06.11"],
            ],
            [33 * mm, 124 * mm],
            first_col_fill=True,
        ),
        Spacer(1, 10),
        callout(
            "한 줄 제안",
            "“오늘 뭐 먹지?”라는 주문 전 고민을 AI가 줄이고, 사용자가 납득할 수 있는 이유와 함께 "
            "메뉴·가게·장바구니 조합까지 제안해 요기요의 재방문과 주문 전환을 높입니다.",
        ),
        P("제출 폼 입력 요약", s["h1"]),
        table(
            [
                ["기획안 제목", "요기픽(YogiPick): 상황·취향·리뷰를 읽는 AI 주문 코치"],
                [
                    "기획안 컨셉",
                    "요기픽은 사용자의 주문 이력, 시간대, 날씨, 예산, 선호·비선호, 리뷰 신뢰도를 분석해 "
                    "대화형으로 오늘의 메뉴를 추천하는 AI 주문 코치입니다. 추천 모델이 메뉴 후보를 정렬하고, "
                    "LLM이 자연어 조건을 이해하며, 리뷰 분석이 추천 이유를 설명합니다. 주문 후 원탭 피드백을 "
                    "반영해 다음 추천을 개선하므로 탐색 시간을 줄이고 주문 전환과 재방문을 높일 수 있습니다.",
                ],
            ],
            [33 * mm, 124 * mm],
            first_col_fill=True,
        ),
        PageBreak(),
    ]

    story += [
        P("1. 기획 배경", s["h1"]),
        P(
            "배달앱 사용자는 선택지가 많아질수록 주문 전 탐색 시간이 길어지고, 광고·평점·리뷰를 따로 비교해야 합니다. "
            "특히 점심시간 직장인, 야식 사용자, 식단을 신경 쓰는 사용자처럼 주문 맥락이 뚜렷한 경우에도 앱은 아직 "
            "‘지금 이 사람에게 왜 맞는지’를 충분히 설명하지 못합니다.",
            s["body"],
        ),
        bullet(
            [
                "주문 전 고민: 메뉴 탐색, 리뷰 확인, 가격 비교가 분리되어 결정 피로가 발생",
                "추천 신뢰 문제: 인기순·광고 노출만으로는 개인 맥락과 만족 이유를 설명하기 어려움",
                "리텐션 기회: 주문 후 만족/불만 피드백이 다음 추천에 충분히 반영되지 않음",
            ],
            s["body"],
        ),
        P("2. 서비스 컨셉", s["h1"]),
        callout(
            "컨셉",
            "요기픽은 사용자의 주문 이력, 시간대, 날씨, 예산, 선호·비선호, 리뷰 요약을 결합해 "
            "대화형으로 메뉴 후보를 좁혀 주는 AI 주문 코치입니다. 추천 결과는 ‘왜 이 메뉴인지’와 "
            "‘어떤 리뷰 근거가 있는지’를 함께 보여주고, 주문 후 한 번의 피드백으로 다음 추천을 개선합니다.",
        ),
        table(
            [
                ["핵심 타겟", "점심/저녁 메뉴를 빠르게 정해야 하는 직장인·학생, 취향이 뚜렷한 반복 주문자, 건강·예산을 함께 보는 사용자"],
                ["핵심 가치", "탐색 시간을 줄이고, 납득 가능한 추천 이유를 제공하며, 주문 후 피드백을 다음 추천에 반영"],
                ["차별점", "단순 인기순 추천이 아니라 상황 기반 랭킹 모델 + 리뷰 신뢰도 요약 + LLM 대화 UX를 결합"],
                ["적용 위치", "홈 추천 영역, 검색 결과 상단, 장바구니 전환 전 대화형 추천, 주문 완료 후 피드백 카드"],
            ],
            [33 * mm, 124 * mm],
            first_col_fill=True,
        ),
        PageBreak(),
    ]

    story += [
        P("3. 주요 기능", s["h1"]),
        table(
            [
                ["기능", "설명", "AI/ML 요소"],
                ["상황형 메뉴 추천", "날씨, 시간대, 최근 주문, 예산, 선호 카테고리를 바탕으로 3~5개 메뉴 후보 제안", "랭킹 모델, 협업 필터링, 콘텐츠 기반 추천"],
                ["대화형 주문 코치", "“맵지 않게”, “1만원 이하”, “든든한 점심” 같은 자연어 조건으로 후보 재정렬", "LLM intent parsing, constraint extraction"],
                ["리뷰 신뢰 요약", "리뷰에서 맛, 양, 배달, 재주문 의향, 최근 불만 신호를 요약해 추천 이유에 반영", "감성 분석, 토픽 모델링, 임베딩 검색"],
                ["피드백 학습", "주문 후 만족/별로/다음엔 제외 같은 원탭 피드백을 개인 추천 프로필에 반영", "온라인 학습 또는 가중치 업데이트"],
            ],
            [31 * mm, 82 * mm, 44 * mm],
            repeat_rows=1,
        ),
        Spacer(1, 9),
        P("4. AI 구현 구조", s["h1"]),
        numbered(
            [
                "사용자·상황 신호 수집: 주문 시간대, 음식 카테고리, 가격대, 재주문 여부, 날씨·요일 등 비식별 특징 사용",
                "후보 생성: 유사 사용자/유사 메뉴 기반으로 후보 메뉴와 가게를 넓게 추출",
                "개인화 랭킹: 선호도, 거리, 리뷰 품질, 가격 적합도, 최근성, 다양성 점수를 결합해 최종 후보 정렬",
                "LLM 설명 생성: 추천 이유와 리뷰 근거를 짧게 요약하되, 원천 리뷰와 랭킹 점수에서 벗어나지 않도록 제한",
                "피드백 반영: 주문·클릭·거절·만족 피드백을 다음 추천 점수에 반영",
            ],
            s["body"],
        ),
        PageBreak(),
    ]

    story += [
        P("5. MVP 구현 계획", s["h1"]),
        table(
            [
                ["항목", "계획"],
                ["MVP 데이터", "샘플 주문 로그, 음식/가게 메타데이터, 공개 날씨 API, 샘플 리뷰 데이터 또는 합성 리뷰셋"],
                ["MVP 모델", "LightGBM/로지스틱 랭킹 베이스라인, 임베딩 기반 리뷰 검색, LLM 기반 대화 조건 추출"],
                ["평가 지표", "추천 클릭률 예측 AUC/NDCG, 조건 충족률, 추천 설명 만족도 설문, 주문 결정 시간 단축"],
                ["본선 확장", "오라클 클라우드 환경에서 데이터 저장, 벡터 검색, 모델 API, 프론트엔드 MVP를 연결"],
            ],
            [33 * mm, 124 * mm],
            repeat_rows=1,
        ),
        Spacer(1, 8),
        P("6. 사용자 흐름", s["h1"]),
        numbered(
            [
                "사용자가 홈 화면에서 ‘오늘 뭐 먹지?’ 카드를 선택",
                "요기픽이 “든든한 점심 / 가벼운 저녁 / 비 오는 날 메뉴 / 예산 맞춤” 같은 빠른 선택지를 제안",
                "사용자가 자연어로 조건을 추가하면 후보 메뉴가 즉시 재정렬",
                "각 추천에는 이유, 리뷰 근거, 예상 가격대, 대체 메뉴가 함께 표시",
                "주문 후 한 번의 피드백으로 다음 추천에 반영",
            ],
            s["body"],
        ),
        PageBreak(),
    ]

    story += [
        P("7. 기대효과", s["h1"]),
        bullet(
            [
                "사용자 경험: 메뉴 선택 피로를 줄이고, 납득 가능한 추천 이유로 신뢰도를 높임",
                "비즈니스 효과: 홈 추천 클릭률, 검색 후 주문 전환율, 재방문율 개선 가능",
                "운영 효과: 리뷰 데이터를 단순 노출이 아니라 추천 품질을 높이는 AI 자산으로 활용",
                "확장성: 개인화 추천, 리뷰 요약, 음성 주문, 건강/라이프스타일 추천으로 단계적 확장 가능",
            ],
            s["body"],
        ),
        P("8. 심사 기준 대응", s["h1"]),
        table(
            [
                ["평가 항목", "대응 전략"],
                ["주제 적합성", "요기요 앱 안의 주문 탐색·추천·리뷰 확인 경험을 AI로 직접 개선"],
                ["기술적 타당성", "추천 모델, 리뷰 임베딩, LLM 조건 추출을 MVP 수준으로 구현 가능"],
                ["창의성·차별성", "추천 이유와 리뷰 근거를 함께 제공하는 설명 가능한 대화형 주문 코치"],
                ["실현 가능성", "샘플 데이터와 공개 API로 1차 MVP 제작 후 본선에서 클라우드 기반 API화 가능"],
                ["기대효과·시장성", "결정 피로 감소, 전환율 향상, 반복 주문 개인화라는 명확한 앱 성장 지표와 연결"],
            ],
            [39 * mm, 118 * mm],
            repeat_rows=1,
        ),
        PageBreak(),
    ]

    story += [
        P("9. 개발 일정", s["h1"]),
        table(
            [
                ["기간", "목표 산출물"],
                ["예선 전", "기획안, 추천/리뷰 분석 데이터 설계, 와이어프레임"],
                ["1주차", "샘플 데이터 파이프라인, 추천 베이스라인, 리뷰 요약 프로토타입"],
                ["2주차", "LLM 대화 조건 추출, 추천 API, 간단한 웹/앱 MVP 화면"],
                ["3주차", "피드백 반영 로직, 평가 지표 측정, 발표용 데모 시나리오"],
                ["최종", "작동 MVP, 기술 설명서, PT 발표 자료, 데모 영상"],
            ],
            [31 * mm, 126 * mm],
            repeat_rows=1,
        ),
        Spacer(1, 10),
        P("10. 공고 일정과 제출 적합성", s["h1"]),
        table(
            [
                ["구분", "공식 안내 기준"],
                ["접수 기간", "2026.06.22 ~ 2026.07.12 23:59"],
                ["본선 진출팀 발표", "2026.07.24"],
                ["솔루션 빌드업", "2026.07.27 ~ 2026.08.21"],
                ["최종 결과물 제출", "2026.08.21 18:00까지"],
                ["PDF 포함 항목", "기획 배경, 서비스 컨셉, 주요 기능, 기대효과 포함"],
            ],
            [39 * mm, 118 * mm],
            repeat_rows=1,
        ),
        Spacer(1, 10),
        P(
            "출처: 요기요 X 오라클 해커톤 공식 안내 페이지 및 구글폼 제출 항목 기준으로 작성",
            s["small"],
        ),
    ]

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(PDF_PATH)


register_fonts()
styles_cache = styles()

if __name__ == "__main__":
    build()
