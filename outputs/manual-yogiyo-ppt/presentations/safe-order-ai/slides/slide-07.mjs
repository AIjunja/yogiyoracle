import { C, FONT, bg, title, footer, card, pill } from "./common.mjs";

function node(slide, ctx, x, y, w, h, head, body, fill, color) {
  card(slide, ctx, x, y, w, h, fill, color);
  ctx.addText(slide, { text: head, x: x + 14, y: y + 14, w: w - 28, h: 24, fontSize: 15, bold: true, color, typeface: FONT.bold });
  ctx.addText(slide, { text: body, x: x + 14, y: y + 45, w: w - 28, h: h - 52, fontSize: 11, color: C.muted, typeface: FONT.body });
}

export async function slide07(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "OCI ARCHITECTURE", "OCI는 실시간 주문 점검 인프라로 쓰인다.");
  ctx.addText(slide, { text: "앱 요청을 받아 룰, 모델, RAG, 설명 생성을 묶어 안심주문 카드로 돌려줍니다.", x: 74, y: 178, w: 650, h: 22, fontSize: 15, color: C.muted, typeface: FONT.body });
  node(slide, ctx, 72, 278, 160, 96, "요기요 앱", "결제 화면\n주문 스냅샷", "#FFF0F5", C.red);
  node(slide, ctx, 282, 278, 172, 96, "OCI API Gateway", "/safe-order/check\n인증·라우팅", C.blueSoft, C.blue);
  node(slide, ctx, 504, 278, 190, 96, "Risk Orchestrator", "Functions 또는 OKE\n결과 병합", C.gray, C.ink);
  node(slide, ctx, 756, 206, 178, 92, "Oracle DB", "쿠폰 룰\n주문 스냅샷", C.gray, C.ink);
  node(slide, ctx, 756, 330, 178, 92, "OCI Data Science", "이슈 분류\n리스크 모델", C.blueSoft, C.blue);
  node(slide, ctx, 976, 206, 198, 92, "OCI Generative AI", "사용자 설명\nCTA 문구", C.blueSoft, C.blue);
  node(slide, ctx, 976, 330, 198, 92, "AI Vector Search", "정책·FAQ\n유사 이슈 검색", C.gray, C.ink);
  node(slide, ctx, 504, 500, 190, 92, "안심주문 카드", "위험 점수\n이유·수정 CTA", C.greenSoft, C.green);
  [[232, 326, 282, 326], [454, 326, 504, 326], [694, 326, 756, 252], [694, 326, 756, 376], [934, 252, 976, 252], [934, 376, 976, 376], [600, 374, 600, 500]].forEach(([x1, y1, x2, y2]) => {
    ctx.addShape(slide, { x: x1, y: y1, w: Math.max(2, x2 - x1 || 2), h: Math.max(2, y2 - y1 || 2), fill: C.blue });
  });
  pill(slide, ctx, "LLM은 판정하지 않고 설명한다", 782, 506, 250, C.gray, C.ink);
  footer(slide, ctx, "Source: Oracle docs - OCI API Gateway, Data Science, Generative AI, AI Vector Search", 7);
  return slide;
}
