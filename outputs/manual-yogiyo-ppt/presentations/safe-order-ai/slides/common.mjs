export const C = {
  red: "#FA0050",
  ink: "#111111",
  muted: "#6B7280",
  gray: "#F7F7F8",
  line: "#E5E7EB",
  blue: "#2563EB",
  blueSoft: "#EAF1FF",
  yellow: "#FFCC33",
  green: "#16A34A",
  greenSoft: "#EAF8EF",
  orange: "#F97316",
  orangeSoft: "#FFF3E8",
  white: "#FFFFFF",
  dark: "#171717",
};

export const FONT = {
  body: "Noto Sans KR",
  bold: "Noto Sans KR",
  mono: "Roboto",
};

export function bg(slide, ctx, color = C.white) {
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: color });
}

export function title(slide, ctx, kicker, claim, sub = "") {
  ctx.addText(slide, {
    text: kicker,
    x: 72,
    y: 44,
    w: 210,
    h: 24,
    fontSize: 12,
    bold: true,
    color: C.red,
    typeface: FONT.bold,
    valign: "mid",
    name: "kicker-label",
  });
  ctx.addShape(slide, { x: 72, y: 76, w: 42, h: 4, fill: C.red });
  ctx.addText(slide, {
    text: claim,
    x: 72,
    y: 88,
    w: 780,
    h: 76,
    fontSize: 34,
    bold: true,
    color: C.ink,
    typeface: FONT.bold,
    valign: "top",
  });
  if (sub) {
    ctx.addText(slide, {
      text: sub,
      x: 74,
      y: 184,
      w: 720,
      h: 44,
      fontSize: 17,
      color: C.muted,
      typeface: FONT.body,
    });
  }
}

export function footer(slide, ctx, source, page) {
  if (source) {
    ctx.addText(slide, {
      text: source,
      x: 72,
      y: 684,
      w: 740,
      h: 18,
      fontSize: 9,
      color: "#9CA3AF",
      typeface: FONT.body,
    });
  }
  ctx.addText(slide, {
    text: String(page).padStart(2, "0"),
    x: 1168,
    y: 680,
    w: 40,
    h: 18,
    fontSize: 10,
    color: "#9CA3AF",
    typeface: FONT.body,
    align: "right",
  });
}

export function card(slide, ctx, x, y, w, h, fill = C.white, line = C.line) {
  return ctx.addShape(slide, {
    x,
    y,
    w,
    h,
    fill,
    line: { style: "solid", fill: line, width: 1 },
  });
}

export function label(slide, ctx, text, x, y, w, color = C.muted, size = 12, bold = false) {
  return ctx.addText(slide, {
    text,
    x,
    y,
    w,
    h: 24,
    fontSize: size,
    bold,
    color,
    typeface: bold ? FONT.bold : FONT.body,
    valign: "mid",
  });
}

export function metric(slide, ctx, x, y, w, value, labelText, note, accent = C.red) {
  card(slide, ctx, x, y, w, 154, C.white);
  ctx.addShape(slide, { x, y, w, h: 5, fill: accent });
  ctx.addText(slide, {
    text: value,
    x: x + 18,
    y: y + 22,
    w: w - 36,
    h: 48,
    fontSize: 37,
    bold: true,
    color: accent,
    typeface: FONT.bold,
  });
  ctx.addText(slide, {
    text: labelText,
    x: x + 20,
    y: y + 72,
    w: w - 40,
    h: 28,
    fontSize: 16,
    bold: true,
    color: C.ink,
    typeface: FONT.bold,
  });
  ctx.addText(slide, {
    text: note,
    x: x + 20,
    y: y + 112,
    w: w - 40,
    h: 24,
    fontSize: 11,
    color: C.muted,
    typeface: FONT.body,
  });
}

export function pill(slide, ctx, text, x, y, w, fill, color = C.ink) {
  ctx.addShape(slide, { x, y, w, h: 30, fill, line: { style: "solid", fill, width: 0 } });
  ctx.addText(slide, {
    text,
    x: x + 10,
    y: y + 5,
    w: w - 20,
    h: 20,
    fontSize: 11,
    bold: true,
    color,
    typeface: FONT.bold,
    align: "center",
    valign: "mid",
  });
}

export function phoneFrame(slide, ctx, x, y, w, h) {
  ctx.addShape(slide, { x, y, w, h, fill: "#161616", line: { style: "solid", fill: "#161616", width: 0 } });
  ctx.addShape(slide, { x: x + 10, y: y + 10, w: w - 20, h: h - 20, fill: C.white });
  ctx.addShape(slide, { x: x + w / 2 - 34, y: y + 14, w: 68, h: 6, fill: "#222222" });
  return { x: x + 10, y: y + 10, w: w - 20, h: h - 20 };
}

export function safeOrderCard(slide, ctx, x, y, w, variant = "warning") {
  const accent = variant === "danger" ? C.red : variant === "ok" ? C.green : C.orange;
  const soft = variant === "danger" ? "#FFF0F5" : variant === "ok" ? C.greenSoft : C.orangeSoft;
  card(slide, ctx, x, y, w, 184, C.white);
  pill(slide, ctx, variant === "ok" ? "안심하고 결제할 수 있어요" : "확인하면 더 안전해요", x + 18, y + 18, 176, soft, accent);
  ctx.addText(slide, {
    text: "쿠폰 조건 확인 필요",
    x: x + 20,
    y: y + 58,
    w: w - 40,
    h: 28,
    fontSize: 20,
    bold: true,
    color: C.ink,
    typeface: FONT.bold,
  });
  ctx.addText(slide, {
    text: "최소주문금액이 2,000원 부족합니다.\n메뉴를 추가하면 5,000원 쿠폰을 적용할 수 있어요.",
    x: x + 20,
    y: y + 88,
    w: w - 40,
    h: 46,
    fontSize: 13,
    color: C.muted,
    typeface: FONT.body,
  });
  ctx.addShape(slide, { x: x + 20, y: y + 136, w: 120, h: 28, fill: C.red });
  ctx.addText(slide, {
    text: "메뉴 추가하기",
    x: x + 20,
    y: y + 140,
    w: 120,
    h: 18,
    fontSize: 11,
    bold: true,
    color: C.white,
    typeface: FONT.bold,
    align: "center",
  });
}

export function simpleBar(slide, ctx, x, y, w, labelText, value, max, color = C.red) {
  label(slide, ctx, labelText, x, y - 2, 170, C.ink, 13, true);
  ctx.addShape(slide, { x: x + 178, y: y + 3, w, h: 14, fill: "#EFEFF1" });
  ctx.addShape(slide, { x: x + 178, y: y + 3, w: Math.round((w * value) / max), h: 14, fill: color });
  ctx.addText(slide, { text: String(value), x: x + 188 + w, y: y - 3, w: 50, h: 22, fontSize: 12, bold: true, color, typeface: FONT.bold });
}
