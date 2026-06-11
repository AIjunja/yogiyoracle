import { C, FONT, bg, title, footer, card, pill } from "./common.mjs";

export async function slide10(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "MVP ROADMAP", "4주 안에 작동하는 체크아웃 AI 데모를 만든다.", "데이터, 룰 엔진, API, RAG, OCI 구조를 순차적으로 붙여 발표 가능한 데모를 만듭니다.");
  const steps = [
    ["1주차", "라벨 데이터 정제\n이슈 분류기 v1", "분류 모델"],
    ["2주차", "혜택 룰 엔진\nCheckout Risk API", "API MVP"],
    ["3주차", "LLM 설명\nRAG 검색·프론트 카드", "작동 데모"],
    ["4주차", "OCI 배포 구조\n지표·발표 패키지", "본선 패키지"],
  ];
  steps.forEach((s, i) => {
    const x = 96 + i * 292;
    card(slide, ctx, x, 282, 236, 244, C.white);
    ctx.addShape(slide, { x, y: 282, w: 236, h: 8, fill: i === 3 ? C.red : C.blue });
    pill(slide, ctx, s[0], x + 24, 318, 86, i === 3 ? "#FFE2EC" : C.blueSoft, i === 3 ? C.red : C.blue);
    ctx.addText(slide, { text: s[1], x: x + 24, y: 376, w: 188, h: 66, fontSize: 19, bold: true, color: C.ink, typeface: FONT.bold });
    ctx.addText(slide, { text: s[2], x: x + 24, y: 472, w: 188, h: 28, fontSize: 14, color: C.muted, typeface: FONT.body });
  });
  footer(slide, ctx, "Source: MVP implementation plan, proposal Oracle 강화판", 10);
  return slide;
}
