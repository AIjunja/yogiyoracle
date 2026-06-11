import { createRequire } from "node:module";
import fs from "node:fs/promises";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = process.cwd();
const outDir = path.join(root, "outputs", "yogiyo_safe_order_ai_submission_v3", "assets", "sources");

const sources = [
  {
    id: "hackathon",
    title: "요기요 X 오라클 해커톤 공식 안내",
    url: "https://wesangcareer.ninehire.site/yogiyo_hackathon",
    filename: "source-hackathon.png",
    note: "대회 주제와 제출 맥락 근거"
  },
  {
    id: "yogiyo_ai_ux",
    title: "요기요 AI 기반 앱 UI/UX 개편 공식 뉴스룸",
    url: "https://www.wesang.com/newsroom/press?nid=477&page=21",
    filename: "source-yogiyo-ai-ux.png",
    note: "요기요가 AI 개인화와 탐색 효율을 공식 방향으로 제시한 근거"
  },
  {
    id: "oci_genai",
    title: "OCI Generative AI 공식 문서",
    url: "https://docs.oracle.com/en-us/iaas/Content/generative-ai/home.htm",
    filename: "source-oci-genai.png",
    note: "사용자 설명 생성, 임베딩, 엔터프라이즈 AI 운영 근거"
  },
  {
    id: "oracle_vector_search",
    title: "Oracle AI Vector Search 공식 문서",
    url: "https://docs.oracle.com/en/database/oracle/oracle-database/26/vecse/overview-ai-vector-search.html",
    filename: "source-oracle-vector-search.png",
    note: "정책/FAQ/과거 오류 사례 유사도 검색 근거"
  },
  {
    id: "oci_data_science",
    title: "OCI Data Science Model Deployments 공식 문서",
    url: "https://docs.oracle.com/iaas/data-science/using/model-dep-about.htm",
    filename: "source-oci-data-science.png",
    note: "주문 실패 위험 모델을 HTTP 엔드포인트로 배포하는 근거"
  }
];

await fs.mkdir(outDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({
  viewport: { width: 1440, height: 900 },
  deviceScaleFactor: 1
});

for (const source of sources) {
  try {
    await page.goto(source.url, { waitUntil: "networkidle", timeout: 45000 });
    await page.waitForTimeout(1400);
    await page.screenshot({
      path: path.join(outDir, source.filename),
      fullPage: false
    });
    source.status = "captured";
  } catch (error) {
    source.status = "failed";
    source.error = String(error.message || error);
  }
}

await browser.close();

await fs.writeFile(
  path.join(outDir, "source_manifest.json"),
  JSON.stringify({ capturedAt: new Date().toISOString(), sources }, null, 2),
  "utf8"
);

console.log(JSON.stringify({ outDir, sources }, null, 2));
