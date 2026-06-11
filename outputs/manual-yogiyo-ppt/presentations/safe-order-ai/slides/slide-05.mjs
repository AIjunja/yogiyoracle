import { C, FONT, bg, title, footer, card, pill } from "./common.mjs";

export async function slide05(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "SOLUTION", "결제 전 AI 사전점검이 실패 이후 CS를 줄인다.", "안심주문 AI는 오류를 숨기지 않고 결제 전에 수정 행동으로 바꿉니다.");
  card(slide, ctx, 86, 260, 480, 250, C.white);
  pill(slide, ctx, "Before", 118, 292, 98, "#FFE2EC", C.red);
  ["결제", "실패/금액변동", "고객센터/이탈"].forEach((t, i) => {
    ctx.addShape(slide, { x: 124 + i * 138, y: 382, w: 112, h: 56, fill: i === 1 ? "#FFF0F5" : C.gray });
    ctx.addText(slide, { text: t, x: 124 + i * 138, y: 400, w: 112, h: 22, fontSize: 13, bold: true, color: i === 1 ? C.red : C.ink, typeface: FONT.bold, align: "center" });
    if (i < 2) ctx.addShape(slide, { x: 241 + i * 138, y: 409, w: 22, h: 2, fill: C.muted });
  });
  card(slide, ctx, 714, 260, 480, 250, C.white);
  pill(slide, ctx, "After", 746, 292, 98, C.greenSoft, C.green);
  ["AI 사전점검", "문제 수정", "결제 완료"].forEach((t, i) => {
    ctx.addShape(slide, { x: 752 + i * 138, y: 382, w: 112, h: 56, fill: i === 2 ? C.greenSoft : C.gray });
    ctx.addText(slide, { text: t, x: 752 + i * 138, y: 400, w: 112, h: 22, fontSize: 13, bold: true, color: i === 2 ? C.green : C.ink, typeface: FONT.bold, align: "center" });
    if (i < 2) ctx.addShape(slide, { x: 869 + i * 138, y: 409, w: 22, h: 2, fill: C.muted });
  });
  ctx.addText(slide, { text: "핵심 전환: 사후 대응에서 사전 예방으로", x: 354, y: 568, w: 572, h: 36, fontSize: 24, bold: true, color: C.red, typeface: FONT.bold, align: "center" });
  footer(slide, ctx, "Source: PRD, 요기요 안심주문AI 종합기획서 Oracle 강화판", 5);
  return slide;
}
