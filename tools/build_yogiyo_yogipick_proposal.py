from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DOCX_PATH = OUT / "팀명미정_요기픽_AI주문코치_기획안.docx"

FONT = "Malgun Gothic"
BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(89, 89, 89)


def set_font(run, size=None, bold=None, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def style_doc(doc):
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 14, 7),
        ("Heading 2", 13, BLUE, 10, 5),
        ("Heading 3", 11.5, DARK_BLUE, 8, 4),
    ]:
        st = styles[name]
        st.font.name = FONT
        st._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True


def add_footer(doc):
    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run("요기요 X 오라클 해커톤 | 요기픽(YogiPick) 기획안")
    set_font(run, size=8, color=MUTED)


def add_title(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("요기픽(YogiPick)")
    set_font(r, size=26, bold=True, color=BLUE)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("상황·취향·리뷰를 읽고 오늘의 한 끼를 추천하는 AI 주문 코치")
    set_font(r, size=15, bold=True, color=DARK_BLUE)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(
        "요기요 앱 안에서 사용자의 주문 맥락, 날씨, 예산, 선호, 리뷰 신뢰도를 함께 분석해 "
        "대화형으로 메뉴를 추천하고, 주문 후 피드백으로 다시 학습하는 초개인화 AI 서비스 제안"
    )
    set_font(r, size=10.5)

    meta = doc.add_table(rows=4, cols=2)
    set_table_widths(meta, [1.3, 5.3])
    rows = [
        ("공모전", "요기요 X 오라클 해커톤 - 맛있는 일상, AI로 잇(IT)다"),
        ("공모 주제", "AI를 활용하여 요기요 앱 사용 경험을 향상시킬 수 있는 아이디어"),
        ("제출 팀명", "팀명 미정"),
        ("작성일", "2026.06.11"),
    ]
    for row, (k, v) in zip(meta.rows, rows):
        row.cells[0].text = k
        row.cells[1].text = v
    format_table(meta, header_cols=1)

    add_callout(
        doc,
        "한 줄 제안",
        "“오늘 뭐 먹지?”라는 주문 전 고민을 AI가 줄이고, 사용자가 납득할 수 있는 이유와 함께 "
        "메뉴·가게·장바구니 조합까지 제안해 요기요의 재방문과 주문 전환을 높입니다.",
    )


def set_table_widths(table, widths):
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.first_child_found_in("w:shd")
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def format_table(table, header_rows=0, header_cols=0):
    table.style = "Table Grid"
    table.autofit = False
    for r_i, row in enumerate(table.rows):
        for c_i, cell in enumerate(row.cells):
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if r_i < header_rows or c_i < header_cols:
                shade_cell(cell, "F2F4F7")
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_font(run, size=9.2, bold=(r_i < header_rows or c_i < header_cols))


def add_callout(doc, label, body):
    table = doc.add_table(rows=1, cols=1)
    set_table_widths(table, [6.65])
    cell = table.cell(0, 0)
    shade_cell(cell, "F4F6F9")
    set_cell_margins(cell, top=120, bottom=120, start=160, end=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(label)
    set_font(r, size=10, bold=True, color=DARK_BLUE)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(body)
    set_font(r, size=10)
    doc.add_paragraph()


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        set_font(r, size=10.2)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        set_font(r, size=10.2)


def add_kv_table(doc, rows, widths=(1.55, 5.1)):
    table = doc.add_table(rows=len(rows), cols=2)
    set_table_widths(table, widths)
    for row, (k, v) in zip(table.rows, rows):
        row.cells[0].text = k
        row.cells[1].text = v
    format_table(table, header_cols=1)
    doc.add_paragraph()


def add_body(doc):
    doc.add_heading("1. 기획 배경", level=1)
    p = doc.add_paragraph()
    p.add_run(
        "배달앱 사용자는 선택지가 많아질수록 주문 전 탐색 시간이 길어지고, 광고·평점·리뷰를 따로 비교해야 합니다. "
        "특히 점심시간 직장인, 야식 사용자, 식단을 신경 쓰는 사용자처럼 주문 맥락이 뚜렷한 경우에도 앱은 아직 "
        "‘지금 이 사람에게 왜 맞는지’를 충분히 설명하지 못합니다."
    )
    for r in p.runs:
        set_font(r, size=10.5)
    add_bullets(
        doc,
        [
            "주문 전 고민: 메뉴 탐색, 리뷰 확인, 가격 비교가 분리되어 결정 피로가 발생",
            "추천 신뢰 문제: 인기순·광고 노출만으로는 개인 맥락과 만족 이유를 설명하기 어려움",
            "리텐션 기회: 주문 후 만족/불만 피드백이 다음 추천에 충분히 반영되지 않음",
        ],
    )

    doc.add_heading("2. 서비스 컨셉", level=1)
    add_callout(
        doc,
        "컨셉",
        "요기픽은 사용자의 주문 이력, 시간대, 날씨, 예산, 선호·비선호, 리뷰 요약을 결합해 "
        "대화형으로 메뉴 후보를 좁혀 주는 AI 주문 코치입니다. 추천 결과는 ‘왜 이 메뉴인지’와 "
        "‘어떤 리뷰 근거가 있는지’를 함께 보여주고, 주문 후 한 번의 피드백으로 다음 추천을 개선합니다.",
    )
    add_kv_table(
        doc,
        [
            ("핵심 타겟", "점심/저녁 메뉴를 빠르게 정해야 하는 직장인·학생, 취향이 뚜렷한 반복 주문자, 건강·예산을 함께 보는 사용자"),
            ("핵심 가치", "탐색 시간을 줄이고, 납득 가능한 추천 이유를 제공하며, 주문 후 피드백을 다음 추천에 반영"),
            ("차별점", "단순 인기순 추천이 아니라 상황 기반 랭킹 모델 + 리뷰 신뢰도 요약 + LLM 대화 UX를 결합"),
            ("적용 위치", "홈 추천 영역, 검색 결과 상단, 장바구니 전환 전 대화형 추천, 주문 완료 후 피드백 카드"),
        ],
    )

    doc.add_heading("3. 주요 기능", level=1)
    feature_rows = [
        ("기능", "설명", "AI/ML 요소"),
        ("상황형 메뉴 추천", "날씨, 시간대, 최근 주문, 예산, 선호 카테고리를 바탕으로 3~5개 메뉴 후보 제안", "랭킹 모델, 협업 필터링, 콘텐츠 기반 추천"),
        ("대화형 주문 코치", "“맵지 않게”, “1만원 이하”, “든든한 점심” 같은 자연어 조건으로 후보 재정렬", "LLM intent parsing, constraint extraction"),
        ("리뷰 신뢰 요약", "리뷰에서 맛, 양, 배달, 재주문 의향, 최근 불만 신호를 요약해 추천 이유에 반영", "감성 분석, 토픽 모델링, 임베딩 검색"),
        ("피드백 학습", "주문 후 만족/별로/다음엔 제외 같은 원탭 피드백을 개인 추천 프로필에 반영", "온라인 학습 또는 가중치 업데이트"),
    ]
    table = doc.add_table(rows=len(feature_rows), cols=3)
    set_table_widths(table, [1.4, 3.35, 1.9])
    for row, values in zip(table.rows, feature_rows):
        for cell, value in zip(row.cells, values):
            cell.text = value
    format_table(table, header_rows=1)

    doc.add_heading("4. AI 구현 구조", level=1)
    add_numbered(
        doc,
        [
            "사용자·상황 신호 수집: 주문 시간대, 음식 카테고리, 가격대, 재주문 여부, 날씨·요일 등 비식별 특징 사용",
            "후보 생성: 유사 사용자/유사 메뉴 기반으로 후보 메뉴와 가게를 넓게 추출",
            "개인화 랭킹: 선호도, 거리, 리뷰 품질, 가격 적합도, 최근성, 다양성 점수를 결합해 최종 후보 정렬",
            "LLM 설명 생성: 추천 이유와 리뷰 근거를 짧게 요약하되, 원천 리뷰와 랭킹 점수에서 벗어나지 않도록 제한",
            "피드백 반영: 주문·클릭·거절·만족 피드백을 다음 추천 점수에 반영",
        ],
    )
    add_kv_table(
        doc,
        [
            ("MVP 데이터", "샘플 주문 로그, 음식/가게 메타데이터, 공개 날씨 API, 샘플 리뷰 데이터 또는 합성 리뷰셋"),
            ("MVP 모델", "LightGBM/로지스틱 랭킹 베이스라인, 임베딩 기반 리뷰 검색, LLM 기반 대화 조건 추출"),
            ("평가 지표", "추천 클릭률 예측 AUC/NDCG, 조건 충족률, 추천 설명 만족도 설문, 주문 결정 시간 단축"),
            ("본선 확장", "오라클 클라우드 환경에서 데이터 저장, 벡터 검색, 모델 API, 프론트엔드 MVP를 연결"),
        ],
    )

    doc.add_heading("5. 사용자 흐름", level=1)
    add_numbered(
        doc,
        [
            "사용자가 홈 화면에서 ‘오늘 뭐 먹지?’ 카드를 선택",
            "요기픽이 “든든한 점심 / 가벼운 저녁 / 비 오는 날 메뉴 / 예산 맞춤” 같은 빠른 선택지를 제안",
            "사용자가 자연어로 조건을 추가하면 후보 메뉴가 즉시 재정렬",
            "각 추천에는 이유, 리뷰 근거, 예상 가격대, 대체 메뉴가 함께 표시",
            "주문 후 한 번의 피드백으로 다음 추천에 반영",
        ],
    )

    doc.add_heading("6. 기대효과", level=1)
    add_bullets(
        doc,
        [
            "사용자 경험: 메뉴 선택 피로를 줄이고, 납득 가능한 추천 이유로 신뢰도를 높임",
            "비즈니스 효과: 홈 추천 클릭률, 검색 후 주문 전환율, 재방문율 개선 가능",
            "운영 효과: 리뷰 데이터를 단순 노출이 아니라 추천 품질을 높이는 AI 자산으로 활용",
            "확장성: 개인화 추천, 리뷰 요약, 음성 주문, 건강/라이프스타일 추천으로 단계적 확장 가능",
        ],
    )

    doc.add_heading("7. 심사 기준 대응", level=1)
    criteria_rows = [
        ("평가 항목", "대응 전략"),
        ("주제 적합성", "요기요 앱 안의 주문 탐색·추천·리뷰 확인 경험을 AI로 직접 개선"),
        ("기술적 타당성", "추천 모델, 리뷰 임베딩, LLM 조건 추출을 MVP 수준으로 구현 가능"),
        ("창의성·차별성", "추천 이유와 리뷰 근거를 함께 제공하는 설명 가능한 대화형 주문 코치"),
        ("실현 가능성", "샘플 데이터와 공개 API로 1차 MVP 제작 후 본선에서 클라우드 기반 API화 가능"),
        ("기대효과·시장성", "결정 피로 감소, 전환율 향상, 반복 주문 개인화라는 명확한 앱 성장 지표와 연결"),
    ]
    table = doc.add_table(rows=len(criteria_rows), cols=2)
    set_table_widths(table, [1.7, 4.95])
    for row, values in zip(table.rows, criteria_rows):
        for cell, value in zip(row.cells, values):
            cell.text = value
    format_table(table, header_rows=1)

    doc.add_heading("8. 개발 일정", level=1)
    timeline_rows = [
        ("기간", "목표 산출물"),
        ("예선 전", "기획안, 추천/리뷰 분석 데이터 설계, 와이어프레임"),
        ("1주차", "샘플 데이터 파이프라인, 추천 베이스라인, 리뷰 요약 프로토타입"),
        ("2주차", "LLM 대화 조건 추출, 추천 API, 간단한 웹/앱 MVP 화면"),
        ("3주차", "피드백 반영 로직, 평가 지표 측정, 발표용 데모 시나리오"),
        ("최종", "작동 MVP, 기술 설명서, PT 발표 자료, 데모 영상"),
    ]
    table = doc.add_table(rows=len(timeline_rows), cols=2)
    set_table_widths(table, [1.55, 5.1])
    for row, values in zip(table.rows, timeline_rows):
        for cell, value in zip(row.cells, values):
            cell.text = value
    format_table(table, header_rows=1)

    doc.add_heading("제출 폼 입력 요약", level=1)
    add_kv_table(
        doc,
        [
            ("기획안 제목", "요기픽(YogiPick): 상황·취향·리뷰를 읽는 AI 주문 코치"),
            (
                "기획안 컨셉",
                "요기픽은 사용자의 주문 이력, 시간대, 날씨, 예산, 선호·비선호, 리뷰 신뢰도를 분석해 "
                "대화형으로 오늘의 메뉴를 추천하는 AI 주문 코치입니다. 추천 모델이 메뉴 후보를 정렬하고, "
                "LLM이 자연어 조건을 이해하며, 리뷰 분석이 추천 이유를 설명합니다. 주문 후 원탭 피드백을 "
                "반영해 다음 추천을 개선하므로 탐색 시간을 줄이고 주문 전환과 재방문을 높일 수 있습니다.",
            ),
        ],
    )

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("출처: 요기요 X 오라클 해커톤 공식 안내 페이지 및 구글폼 제출 항목 기준으로 작성")
    set_font(r, size=8.5, color=MUTED)


def build():
    OUT.mkdir(exist_ok=True)
    doc = Document()
    style_doc(doc)
    add_footer(doc)
    add_title(doc)
    add_body(doc)
    doc.save(DOCX_PATH)
    print(DOCX_PATH)


if __name__ == "__main__":
    build()
