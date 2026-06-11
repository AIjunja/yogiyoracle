# Yogiyo x Oracle Hackathon Research Pack

요기요 X 오라클 해커톤 주제 발굴부터 사용자 리서치, 데이터 라벨링, AI 아이템 선정, PRD/아키텍처/사업성 문서, 발표 디자인 가이드까지 이어지는 작업 산출물 저장소입니다.

이 저장소만 받으면 팀원이 같은 맥락에서 바로 이어서 기획서/PPT/데모 구현을 시작할 수 있도록 구성했습니다.

## 최종 선정 아이템

**요기요 안심주문 AI**

결제 직전 쿠폰 적용, 최종금액 변동, 배달 가능 조건, 주소/요청사항 누락, 주문 실패 위험을 OCI 기반 AI로 점검해 주문 이탈과 고객 불신을 줄이는 체크아웃 안전망입니다.

## 왜 이 아이템인가

공개 사용자 반응 1,756건을 수집/라벨링한 결과, 사업성과 구현 가능성을 기준으로 **AI 주문 전 체크아웃 오류 방지**가 최종 1순위로 선정됐습니다.

핵심 근거:

- 전체 수집 데이터: 1,756건
- Google Play 리뷰: 1,080건
- DCInside: 360건
- Reddit: 316건
- 앱/결제/쿠폰 오류 라벨: 240건
- pain/want 신호: 240건
- high severity 신호: 88건
- 최종 선정 점수: 89.7점

## 주요 산출물

### 제출/기획 문서

- `outputs/yogiyo_safe_order_ai_v2/요기요_안심주문AI_종합기획서_Oracle강화판.pdf`
- `outputs/yogiyo_safe_order_ai_v2/요기요_안심주문AI_종합기획서_Oracle강화판.md`
- `outputs/yogiyo_safe_order_ai_v2/oci_architecture.png`

### 발표 디자인 가이드

- `outputs/yogiyo_presentation_design.md`

요기요 공식 자료 기반으로 색상, 타이포그래피, 슬라이드 구조, 컴포넌트, 발표자 톤, 출처 표기 방식까지 정리한 PPT 제작용 디자인 문서입니다.

### 공식/준공식 참고 자료 링크 모음

- `outputs/yogiyo_official_source_list.md`

위대한상상 공식 서비스 페이지, 요기요 뉴스룸, 사장님포털, 사장님용 PDF, Delivery Hero 시절 IR 자료를 정리했습니다.

### 사용자 리서치/라벨링 데이터

- `outputs/food_delivery_research/labeled_food_delivery_user_voice.csv`
- `outputs/food_delivery_research/labeling_summary.md`
- `outputs/food_delivery_research/pain_point_ranking.json`
- `outputs/food_delivery_research/business_feasibility_selection.json`
- `outputs/food_delivery_research/ai_opportunity_selection.md`

## 작업 흐름

1. 요기요 X 오라클 해커톤 취지 파악
2. 데이콘/공모전 방식과 비교 후 요기요 해커톤 집중 결정
3. 음식 주문 앱 관련 사용자 반응 수집
4. Google Play, DCInside, Reddit 데이터 통합
5. 사용자 반응 라벨링
6. Pain Point 도출
7. AI 적용 가능 영역 후보화
8. 사업성/구현 난이도 기반 최종 아이템 선정
9. Oracle/OCI 연동 아키텍처 설계
10. PRD, USP, AIDA, 사업성 문서화
11. 공식 요기요 자료 기반 발표 디자인 가이드 작성

## 재현 방법

Python 3.10+ 환경에서 실행합니다. 현재 스크립트는 표준 라이브러리 외에 일부 문서 생성/이미지 라이브러리를 사용합니다.

필요 패키지 예시:

```bash
pip install pandas pillow reportlab pymupdf beautifulsoup4 requests
```

주요 스크립트:

```bash
python tools/collect_food_delivery_reviews.py
python tools/collect_food_delivery_communities.py
python tools/collect_reddit_light_food_delivery.py
python tools/analyze_food_delivery_research.py
python tools/label_food_delivery_user_voice.py
python tools/select_ai_opportunities_from_labels.py
python tools/build_yogiyo_safe_order_ai_v2_document.py
```

주의:

- X/Threads는 인증/API 제약으로 수집하지 못했습니다.
- Reddit은 요청 제한으로 light 수집 모드의 제목/메타데이터 중심 데이터가 포함되어 있습니다.
- Google Play/커뮤니티 데이터는 공개 페이지 기반 리서치용입니다.
- 제출 전에는 최신 공식 자료와 해커톤 요구사항을 다시 확인하는 것이 좋습니다.

## Oracle/OCI 활용 방향

제안 아키텍처의 핵심 OCI 구성:

- OCI API Gateway: `/safe-order/check` 엔드포인트
- OCI Functions 또는 OKE: Risk Orchestrator
- Oracle Autonomous Database: 주문 스냅샷, 쿠폰 룰, 이벤트 저장
- OCI Data Science: 체크아웃 이슈 분류/리스크 모델 배포
- OCI Generative AI: 사용자 설명 생성, 임베딩, 리랭크
- OCI Generative AI Agents: 정책/FAQ 기반 RAG 안내
- Oracle AI Vector Search: 정책/리뷰/과거 이슈 의미 검색
- OCI Object Storage: 원천 데이터, 라벨 데이터, 정책 문서, 모델 산출물 저장
- OCI Logging/Monitoring: 전환율, 경고율, 오탐률, CS 지표 관측

## 참고 공식 자료

- [요기요 X 오라클 해커톤 공식 안내](https://wesangcareer.ninehire.site/yogiyo_hackathon)
- [위대한상상 공식 홈페이지](https://www.wesang.com/)
- [위대한상상 SERVICE](https://www.wesang.com/service)
- [요기요 앱 UI/UX 개편 보도자료](https://www.wesang.com/newsroom/press?nid=639)
- [요기요 AI 해커톤 보도자료](https://www.wesang.com/newsroom/press?nid=638)
- [요기요 사장님포털 서비스 소개](https://partner.yogiyo.co.kr/content/view/%EC%9A%94%EA%B8%B0%EC%9A%94%EC%84%9C%EB%B9%84%EC%8A%A4-%EC%9A%94%EA%B8%B0%EC%9A%94%EC%83%81%ED%92%88-%EC%9A%94%EA%B8%B0%EC%9A%94%EC%A3%BC%EB%AC%B8%EC%A4%91%EA%B0%9C-%EC%9A%94%EA%B8%B0%EC%9A%94%EC%9D%B5%EC%8A%A4%ED%94%84%EB%A0%88%EC%8A%A4)
- [OCI Generative AI](https://docs.oracle.com/en-us/iaas/Content/generative-ai/overview.htm)
- [OCI Generative AI Agents](https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/overview.htm)
- [Oracle AI Vector Search](https://docs.oracle.com/en/database/oracle/oracle-database/26/vecse/overview-ai-vector-search.html)
- [OCI Data Science Model Deployments](https://docs.oracle.com/en-us/iaas/Content/data-science/using/model-dep-about.htm)
