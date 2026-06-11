import { C, FONT, bg, title, footer, phoneFrame, safeOrderCard, pill } from "./common.mjs";

export async function slide06(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "USER EXPERIENCE", "경고가 아니라 해결 행동을 제안한다.", "사용자는 왜 문제가 생겼는지와 무엇을 누르면 되는지를 한 화면에서 이해합니다.");
  const p = phoneFrame(slide, ctx, 114, 206, 314, 448);
  ctx.addText(slide, { text: "마라탕 · 18,500원", x: p.x + 26, y: p.y + 36, w: 190, h: 24, fontSize: 17, bold: true, color: C.ink, typeface: FONT.bold });
  ctx.addShape(slide, { x: p.x + 26, y: p.y + 84, w: p.w - 52, h: 44, fill: C.gray });
  ctx.addText(slide, { text: "WELCOME5000 쿠폰 적용 시도", x: p.x + 38, y: p.y + 98, w: p.w - 76, h: 18, fontSize: 12, color: C.muted, typeface: FONT.body });
  safeOrderCard(slide, ctx, p.x + 26, p.y + 158, p.w - 52);
  ctx.addShape(slide, { x: p.x + 26, y: p.y + 360, w: p.w - 52, h: 42, fill: C.red });
  ctx.addText(slide, { text: "결제하기", x: p.x + 26, y: p.y + 371, w: p.w - 52, h: 18, fontSize: 13, bold: true, color: C.white, typeface: FONT.bold, align: "center" });
  const checks = [
    ["쿠폰", "최소주문금액 2,000원 부족", C.orange],
    ["최종금액", "장바구니보다 2,000원 높음", C.orange],
    ["주소", "검증 완료", C.green],
    ["배달 가능성", "가능", C.green],
    ["결제수단", "정상", C.green],
  ];
  checks.forEach((d, i) => {
    const y = 260 + i * 64;
    pill(slide, ctx, d[0], 554, y, 118, d[2] === C.green ? C.greenSoft : C.orangeSoft, d[2]);
    ctx.addText(slide, { text: d[1], x: 694, y: y + 5, w: 360, h: 22, fontSize: 18, bold: true, color: C.ink, typeface: FONT.bold });
  });
  footer(slide, ctx, "Source: UI mock based on PRD; not an official Yogiyo app screenshot", 6);
  return slide;
}
