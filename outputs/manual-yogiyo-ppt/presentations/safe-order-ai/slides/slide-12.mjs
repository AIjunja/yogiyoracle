import { C, FONT, bg, footer, safeOrderCard, pill } from "./common.mjs";

export async function slide12(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  ctx.addText(slide, { text: "yogiyo", x: 72, y: 54, w: 120, h: 30, fontSize: 22, bold: true, color: C.red, typeface: FONT.bold });
  pill(slide, ctx, "FINAL CLAIM", 72, 112, 128, C.gray, C.ink);
  ctx.addText(slide, {
    text: "요기요 안심주문 AI는\n사후 고객센터가 아니라\n결제 전 AI 안전망입니다.",
    x: 72,
    y: 172,
    w: 680,
    h: 210,
    fontSize: 45,
    bold: true,
    color: C.ink,
    typeface: FONT.bold,
  });
  ctx.addShape(slide, { x: 76, y: 420, w: 86, h: 6, fill: C.red });
  ctx.addText(slide, {
    text: "주문 실패를 줄이고, 혜택 신뢰를 높이고,\n결제 완료율을 올립니다.",
    x: 76,
    y: 448,
    w: 600,
    h: 66,
    fontSize: 23,
    bold: true,
    color: C.muted,
    typeface: FONT.bold,
  });
  safeOrderCard(slide, ctx, 792, 238, 330, "ok");
  ctx.addShape(slide, { x: 792, y: 438, w: 330, h: 48, fill: C.red });
  ctx.addText(slide, { text: "안심주문으로 확인하고 결제하기", x: 792, y: 452, w: 330, h: 20, fontSize: 14, bold: true, color: C.white, typeface: FONT.bold, align: "center" });
  footer(slide, ctx, "요기요 X 오라클 해커톤 제안 | Safe Order AI", 12);
  return slide;
}
