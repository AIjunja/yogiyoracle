# Project Context

이 문서는 요기요 X 오라클 해커톤 준비 과정에서 현재까지 합의한 판단과 산출물을 이어받기 위한 컨텍스트입니다.

## 시작 배경

MS AI 엔지니어 양성과정의 1차 프로젝트 주제를 별도로 만들기보다, 실제 공모전/해커톤 주제에 맞춰 진행하기로 했습니다. 데이콘 등 ML 공모전 탐색 후, **요기요 X 오라클 해커톤**을 중심으로 방향을 잡았습니다.

공식 해커톤 주제:

> AI를 활용하여 요기요 앱 사용 경험을 향상시킬 수 있는 아이디어

## 해커톤 이해

요기요는 앱 사용 경험 개선, 고객/사장님 경험 개선, 주문 과정 효율화에 관심이 있습니다. 오라클은 클라우드/AI 인프라, 기술 멘토링, 엔터프라이즈 환경 제공 관점에서 붙어 있습니다.

따라서 단순 아이디어보다 **요기요 앱 UX 문제 + Oracle/OCI 기술 적용 구조 + 사업적 성과**가 같이 보여야 합니다.

## 사용자 리서치

수집 범위:

- Google Play: 요기요, 배달의민족, 쿠팡이츠 리뷰 각 360건
- DCInside: 음식 배달 관련 글 360건
- Reddit: food delivery 관련 316건

제약:

- X/Threads는 인증/API/토큰 제약으로 수집하지 못했습니다.
- Reddit은 rate limit으로 title/metadata 중심 light 수집이 포함되어 있습니다.

## 라벨링 기준

주요 라벨:

- `checkout_app_reliability`: 앱/결제/쿠폰 오류
- `issue_resolution`: 환불/취소/고객센터
- `delivery_reliability`: 배달 신뢰/시간/누락
- `price_fee_benefit`: 가격/배달비/혜택
- `review_trust_quality`: 리뷰/품질/가게 신뢰
- `app_usability_ui`: 앱 사용성/UI
- `menu_discovery`: 메뉴 탐색/추천
- `membership_benefit`: 멤버십/구독 혜택
- `driver_workflow_earnings`: 라이더/운영 이슈
- `general_positive_experience`, `other`

## 핵심 데이터 결과

전체 라벨링 데이터: 1,756건

상위 Pain Point 판단:

1. 앱/결제/쿠폰 오류
   - n=240
   - pain/want=240
   - high=88
   - negative=79
   - Google Play 평균 별점=2.12
2. 환불/취소/고객센터
   - n=157
   - high=107
   - 평균 별점=1.39
3. 배달 신뢰/시간/누락
   - n=140
   - high=54
   - 평균 별점=2.23

## AI 아이템 후보

최종 후보군:

1. AI 주문 전 체크아웃 오류 방지
2. AI 문제 해결·환불 안내 도우미
3. AI 배달 리스크 예측
4. AI 리뷰 신뢰 요약
5. AI 최종금액·혜택 최적화

사업성, 즉시 적용성, AI 적합성 기준으로 1번이 최종 선정됐습니다.

## 최종 선정 아이템

**요기요 안심주문 AI**

정의:

> 결제 직전 쿠폰 적용, 최종금액 변동, 배달 가능 조건, 주소/요청사항 누락, 주문 실패 위험을 OCI 기반 AI로 점검해 주문 이탈과 고객 불신을 줄이는 체크아웃 안전망

선정 이유:

- 데이터 신호가 명확합니다.
- 결제 직전이라는 사업 성과와 가까운 지점에 개입합니다.
- 추천/챗봇보다 요기요 앱 사용 경험 개선 주제에 직접 맞습니다.
- MVP 구현이 가능합니다.
- Oracle/OCI 기술 스택을 억지로 붙이지 않고 자연스럽게 연결할 수 있습니다.

## Oracle/OCI 연결 논리

Oracle은 단순히 LLM을 붙이는 용도가 아니라, 다음 흐름 전체를 구성하는 인프라로 사용합니다.

```text
요기요 앱 결제 화면
→ OCI API Gateway
→ OCI Functions 또는 OKE 기반 Risk Orchestrator
→ Oracle Autonomous DB의 주문/쿠폰 룰 조회
→ OCI Data Science 리스크 모델 호출
→ OCI Generative AI / Generative AI Agents 설명 생성
→ Oracle AI Vector Search 정책/리뷰/FAQ 근거 검색
→ 안심주문 카드와 CTA 반환
```

핵심 원칙:

- 금액/쿠폰 판정은 룰 엔진과 DB가 담당합니다.
- LLM은 확정 판단이 아니라 설명과 CTA 문구 생성을 담당합니다.
- RAG는 정책/FAQ/유사 이슈 근거를 제공해 환각을 줄입니다.
- 이벤트 로그는 추후 전환율/오탐률/CS 감소율 측정에 사용합니다.

## 제출 문서 방향

처음 문서는 아이디어 설명 수준으로 약하다는 피드백이 있었고, 이후 Oracle 연동과 기술 스택을 대폭 보강한 **Oracle 강화판**을 작성했습니다.

강화판 포함 내용:

- 데이터 기반 선정 근거
- PRD
- OCI 아키텍처
- Oracle 서비스별 역할
- 실시간 요청 흐름
- MVP 기술 스택 vs OCI 확장 스택
- 모델/데이터 설계
- ML 운영·평가 설계
- API 예시
- 4주 구현 계획
- 사업성, USP, AIDA
- 성공 지표와 리스크

## 발표 디자인 방향

요기요 공식 자료를 기반으로 다음 톤을 잡았습니다.

- 요기요 레드/화이트/블랙 기반
- Oracle/OCI 레이어는 블루 계열로 구분
- 과한 AI 네온/로봇 이미지 지양
- 결제 전 안심 카드 UI를 핵심 시각 장치로 사용
- 10-12장 설득형 발표 덱 권장

발표 핵심 문장:

> 요기요 안심주문 AI는 사후 고객센터가 아니라 결제 전 AI 안전망입니다.

## 다음 사람이 바로 할 일

1. `outputs/yogiyo_safe_order_ai_v2/요기요_안심주문AI_종합기획서_Oracle강화판.pdf` 읽기
2. `outputs/yogiyo_presentation_design.md` 기준으로 PPT 제작
3. `outputs/food_delivery_research/business_feasibility_selection.json`으로 선정 근거 확인
4. 데모 구현 시 `/safe-order/check` API부터 만들기
5. 발표에서는 AI보다 “주문 실패 예방, 결제 완료율, CS 감소”를 먼저 말하기
