import { C, FONT, bg, title, footer, card, metric } from "./common.mjs";

export async function slide09(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "BUSINESS IMPACT", "주문 완료율, CS 비용, 혜택 신뢰도를 동시에 건드린다.", "체크아웃은 앱 경험과 매출 성과가 만나는 가장 가까운 지점입니다.");
  metric(slide, ctx, 94, 242, 236, "주문 완료율", "결제 전환 개선", "결제 직전 이탈 감소", C.red);
  metric(slide, ctx, 376, 242, 236, "CS 문의", "쿠폰·결제 문의 감소", "사전 예방형 안내", C.blue);
  metric(slide, ctx, 658, 242, 236, "혜택 신뢰", "프로모션 ROI 개선", "쿠폰 적용 경험 명확화", C.orange);
  metric(slide, ctx, 940, 242, 236, "재주문율", "불신 이탈 방어", "실패 경험 완화", C.green);
  card(slide, ctx, 168, 478, 944, 100, C.gray);
  ctx.addText(slide, { text: "추가 주문 수 = 결제 진입 세션 × 안심주문 노출군 전환율 상승폭", x: 204, y: 502, w: 820, h: 24, fontSize: 20, bold: true, color: C.ink, typeface: FONT.bold });
  ctx.addText(slide, { text: "CS 절감 = 쿠폰/결제/취소 문의 수 × 예방 가능 비율 × 건당 처리 비용", x: 204, y: 538, w: 820, h: 24, fontSize: 18, color: C.muted, typeface: FONT.body });
  footer(slide, ctx, "Source: business model section, Yogiyo Safe Order AI proposal", 9);
  return slide;
}
