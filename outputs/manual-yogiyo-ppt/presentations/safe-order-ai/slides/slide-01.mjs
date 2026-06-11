import { C, FONT, bg, footer, phoneFrame, safeOrderCard, pill } from "./common.mjs";

export async function slide01(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  ctx.addShape(slide, { x: 0, y: 0, w: 18, h: 720, fill: C.red });
  ctx.addText(slide, { text: "yogiyo", x: 72, y: 52, w: 120, h: 30, fontSize: 22, bold: true, color: C.red, typeface: FONT.bold });
  pill(slide, ctx, "Yogiyo x Oracle Hackathon", 72, 108, 210, C.gray, C.ink);
  ctx.addText(slide, {
    text: "요기요 안심주문 AI",
    x: 72,
    y: 164,
    w: 620,
    h: 86,
    fontSize: 54,
    bold: true,
    color: C.ink,
    typeface: FONT.bold,
  });
  ctx.addText(slide, {
    text: "결제 직전 주문 실패를 막는\nOCI 기반 AI 체크아웃 안전망",
    x: 76,
    y: 262,
    w: 560,
    h: 86,
    fontSize: 24,
    bold: true,
    color: C.muted,
    typeface: FONT.bold,
  });
  ctx.addShape(slide, { x: 76, y: 382, w: 78, h: 6, fill: C.red });
  ctx.addText(slide, {
    text: "쿠폰, 최종금액, 주소, 배달 가능성을 결제 전에 점검해\n주문 이탈과 고객 불신을 줄입니다.",
    x: 76,
    y: 410,
    w: 590,
    h: 58,
    fontSize: 18,
    color: C.ink,
    typeface: FONT.body,
  });
  const p = phoneFrame(slide, ctx, 828, 86, 300, 548);
  ctx.addText(slide, { text: "결제하기", x: p.x + 22, y: p.y + 34, w: 160, h: 28, fontSize: 18, bold: true, color: C.ink, typeface: FONT.bold });
  ctx.addShape(slide, { x: p.x + 22, y: p.y + 86, w: p.w - 44, h: 72, fill: C.gray });
  ctx.addText(slide, { text: "쿠폰 5,000원 할인\n요기더적립 1,200P", x: p.x + 38, y: p.y + 102, w: p.w - 76, h: 42, fontSize: 13, color: C.ink, typeface: FONT.body });
  safeOrderCard(slide, ctx, p.x + 22, p.y + 184, p.w - 44);
  ctx.addShape(slide, { x: p.x + 22, y: p.y + 384, w: p.w - 44, h: 42, fill: C.red });
  ctx.addText(slide, { text: "안심주문으로 확인하고 결제하기", x: p.x + 28, y: p.y + 395, w: p.w - 56, h: 20, fontSize: 13, bold: true, color: C.white, typeface: FONT.bold, align: "center" });
  footer(slide, ctx, "Design system: outputs/yogiyo_presentation_design.md", 1);
  return slide;
}
