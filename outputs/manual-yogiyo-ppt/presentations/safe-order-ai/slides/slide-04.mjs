import { C, bg, title, footer, metric, simpleBar } from "./common.mjs";

export async function slide04(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "EVIDENCE", "1,756건 중 바로 개입 가능한 지점은 체크아웃 오류였다.", "빈도보다 중요한 것은 결제 화면에서 즉시 해결 행동을 만들 수 있는가입니다.");
  metric(slide, ctx, 76, 250, 200, "1,756", "전체 수집", "리뷰·커뮤니티 통합");
  metric(slide, ctx, 302, 250, 200, "240", "앱/결제/쿠폰", "checkout reliability");
  metric(slide, ctx, 528, 250, 200, "240", "pain/want", "문제 신호 전부 해당");
  metric(slide, ctx, 754, 250, 200, "88", "high severity", "고심각도 신호");
  metric(slide, ctx, 980, 250, 200, "89.7", "선정 점수", "사업성+구현성");
  simpleBar(slide, ctx, 154, 470, 450, "앱/결제/쿠폰 오류", 240, 240, C.red);
  simpleBar(slide, ctx, 154, 510, 450, "환불/취소/고객센터", 157, 240, C.blue);
  simpleBar(slide, ctx, 154, 550, 450, "배달 신뢰/시간/누락", 140, 240, C.blue);
  simpleBar(slide, ctx, 154, 590, 450, "가격/배달비/혜택", 171, 240, "#9CA3AF");
  footer(slide, ctx, "Source: outputs/food_delivery_research/business_feasibility_selection.json", 4);
  return slide;
}
