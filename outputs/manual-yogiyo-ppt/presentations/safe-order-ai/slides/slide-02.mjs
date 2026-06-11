import { C, FONT, bg, title, footer, card, pill } from "./common.mjs";

export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "OFFICIAL DIRECTION", "요기요는 더 빠르고 쉬운 주문 경험으로 가고 있다.", "공식 자료의 방향성은 탐색 피로 감소, 혜택 가시성, AI 기반 개인화로 모입니다.");
  const xs = [86, 452, 818];
  const data = [
    ["탐색 피로 감소", "복잡한 화면을 줄이고\n메뉴와 혜택을 빠르게 찾게 하는 UX"],
    ["AI 기반 혜택 노출", "사용자 상황에 맞춘\n혜택과 프로모션의 가시성 강화"],
    ["주문까지 끊김 없이", "탐색 → 혜택 확인 → 결제까지\n이탈 없는 흐름 설계"],
  ];
  data.forEach((d, i) => {
    card(slide, ctx, xs[i], 282, 310, 210, C.white);
    ctx.addShape(slide, { x: xs[i], y: 282, w: 310, h: 8, fill: i === 1 ? C.red : C.blue });
    ctx.addText(slide, { text: `0${i + 1}`, x: xs[i] + 22, y: 316, w: 56, h: 44, fontSize: 31, bold: true, color: i === 1 ? C.red : C.blue, typeface: FONT.bold });
    ctx.addText(slide, { text: d[0], x: xs[i] + 86, y: 320, w: 190, h: 34, fontSize: 22, bold: true, color: C.ink, typeface: FONT.bold });
    ctx.addText(slide, { text: d[1], x: xs[i] + 28, y: 386, w: 252, h: 70, fontSize: 16, color: C.muted, typeface: FONT.body });
  });
  pill(slide, ctx, "안심주문 AI는 이 공식 흐름을 결제 직전까지 확장합니다.", 322, 548, 636, C.gray, C.ink);
  footer(slide, ctx, "Source: 위대한상상 뉴스룸, 2026.06.08 앱 UI/UX 개편 보도자료", 2);
  return slide;
}
