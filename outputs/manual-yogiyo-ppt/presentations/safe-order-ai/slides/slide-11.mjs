import { C, FONT, bg, title, footer, card, pill } from "./common.mjs";

export async function slide11(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "RISK CONTROL", "AI가 판단하지 않고, AI가 설명한다.", "금액과 정책 판정은 룰·DB가 맡고, LLM은 근거 기반 설명으로 제한합니다.");
  const risks = ["과도한 경고", "혜택 룰 변경", "LLM 환각", "개인정보 우려", "운영 데이터 부족"];
  const controls = ["확정 오류와 추정 리스크를 UI에서 구분", "Oracle DB 룰 테이블을 단일 진실 소스로 사용", "룰/검색 결과만 입력해 설명 생성", "사용자 식별자 제거, 최소 이벤트만 저장", "룰 기반 MVP 후 precheck_event로 재학습"];
  card(slide, ctx, 106, 246, 468, 332, "#FFF0F5", "#FFD3E1");
  card(slide, ctx, 706, 246, 468, 332, C.greenSoft, "#CFEFDC");
  pill(slide, ctx, "리스크", 138, 278, 94, "#FFE2EC", C.red);
  pill(slide, ctx, "대응", 738, 278, 94, "#DDF7E8", C.green);
  risks.forEach((r, i) => {
    const y = 330 + i * 45;
    ctx.addText(slide, { text: r, x: 148, y, w: 330, h: 24, fontSize: 17, bold: true, color: C.ink, typeface: FONT.bold });
    ctx.addText(slide, { text: controls[i], x: 748, y, w: 360, h: 24, fontSize: 15, color: C.ink, typeface: FONT.body });
    ctx.addText(slide, { text: "→", x: 610, y: y - 2, w: 42, h: 24, fontSize: 20, bold: true, color: C.muted, typeface: FONT.bold, align: "center" });
  });
  footer(slide, ctx, "Source: risk section, Yogiyo Safe Order AI proposal", 11);
  return slide;
}
