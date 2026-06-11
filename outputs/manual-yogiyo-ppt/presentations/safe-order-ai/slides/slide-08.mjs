import { C, FONT, bg, title, footer, card } from "./common.mjs";

export async function slide08(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "TECH STACK", "MVP는 가볍게, 본선에서는 OCI로 확장한다.", "동일한 기능 흐름을 유지하면서 로컬 MVP를 OCI 운영 구조로 치환합니다.");
  const rows = [
    ["API", "FastAPI", "OCI API Gateway + Functions"],
    ["DB", "SQLite / PostgreSQL", "Oracle Autonomous DB"],
    ["ML", "scikit-learn / LightGBM", "OCI Data Science Model Deployment"],
    ["RAG", "FAISS / local search", "Oracle AI Vector Search"],
    ["LLM", "Prompt template", "OCI Generative AI Chat / Embeddings"],
    ["Ops", "CSV logs", "OCI Logging / Monitoring"],
  ];
  card(slide, ctx, 128, 234, 1024, 368, C.white);
  ctx.addShape(slide, { x: 128, y: 234, w: 1024, h: 46, fill: C.ink });
  ["계층", "예선 MVP", "본선 OCI 확장"].forEach((h, i) => {
    ctx.addText(slide, { text: h, x: [158, 370, 720][i], y: 247, w: [120, 220, 330][i], h: 20, fontSize: 14, bold: true, color: C.white, typeface: FONT.bold });
  });
  rows.forEach((r, i) => {
    const y = 280 + i * 52;
    ctx.addShape(slide, { x: 128, y, w: 1024, h: 1, fill: C.line });
    ctx.addText(slide, { text: r[0], x: 158, y: y + 17, w: 120, h: 20, fontSize: 14, bold: true, color: C.red, typeface: FONT.bold });
    ctx.addText(slide, { text: r[1], x: 370, y: y + 17, w: 260, h: 20, fontSize: 14, color: C.muted, typeface: FONT.body });
    ctx.addText(slide, { text: "→", x: 660, y: y + 14, w: 30, h: 20, fontSize: 20, color: C.blue, typeface: FONT.bold });
    ctx.addText(slide, { text: r[2], x: 720, y: y + 17, w: 360, h: 20, fontSize: 14, bold: true, color: C.blue, typeface: FONT.bold });
  });
  footer(slide, ctx, "Source: PRD technical stack mapping; OCI official docs", 8);
  return slide;
}
