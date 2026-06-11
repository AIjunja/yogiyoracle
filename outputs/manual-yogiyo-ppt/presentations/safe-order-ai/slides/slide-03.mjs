import { C, FONT, bg, title, footer, card, phoneFrame, pill } from "./common.mjs";

export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "PROBLEM", "주문 실패는 결제 이후가 아니라 결제 직전에 이미 예고된다.", "사용자는 실패 원인을 결제 후에야 알게 되고, 그 순간 고객센터와 이탈로 이어집니다.");
  const p = phoneFrame(slide, ctx, 466, 220, 260, 390);
  ctx.addText(slide, { text: "결제 화면", x: p.x + 24, y: p.y + 34, w: 160, h: 30, fontSize: 19, bold: true, color: C.ink, typeface: FONT.bold });
  ["쿠폰", "최종금액", "주소", "배달 가능", "결제수단"].forEach((t, i) => {
    ctx.addShape(slide, { x: p.x + 24, y: p.y + 86 + i * 44, w: p.w - 48, h: 32, fill: i < 2 ? "#FFF0F5" : C.gray });
    ctx.addText(slide, { text: t, x: p.x + 38, y: p.y + 92 + i * 44, w: 120, h: 20, fontSize: 13, bold: true, color: i < 2 ? C.red : C.ink, typeface: FONT.bold });
  });
  const issues = [
    [94, 258, "쿠폰 미적용", "최소주문금액·중복불가 조건을 결제 후 인지"],
    [114, 420, "금액 변동", "장바구니 금액과 결제 예정금액의 차이"],
    [780, 258, "주소/요청 누락", "배달 가능 조건과 요청사항 누락"],
    [780, 420, "실패 후 CS", "오류 이후 고객센터·환불 문의로 이동"],
  ];
  issues.forEach(([x, y, h, b], i) => {
    card(slide, ctx, x, y, 300, 98, i === 3 ? "#FFF0F5" : C.white);
    pill(slide, ctx, h, x + 18, y + 16, 126, i === 3 ? "#FFE2EC" : C.gray, i === 3 ? C.red : C.ink);
    ctx.addText(slide, { text: b, x: x + 20, y: y + 54, w: 250, h: 34, fontSize: 13, color: C.muted, typeface: FONT.body });
  });
  ctx.addText(slide, { text: "결제 직전", x: 548, y: 628, w: 120, h: 26, fontSize: 18, bold: true, color: C.red, typeface: FONT.bold, align: "center" });
  footer(slide, ctx, "Source: labeled_food_delivery_user_voice.csv, checkout_app_reliability 라벨", 3);
  return slide;
}
