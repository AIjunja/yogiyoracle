# 요기요 안심주문 AI 종합 기획서 Oracle 강화판

## 0. 한 문장 정의

**요기요 안심주문 AI는 결제 직전 쿠폰 적용, 최종금액 변동, 배달 가능 조건, 주소/요청사항 누락, 주문 실패 위험을 OCI 기반 AI로 점검해 주문 이탈과 고객 불신을 줄이는 체크아웃 안전망이다.**

## 1. 왜 이 아이템인가 - 데이터 기반 선정

- 분석 데이터: 공개 사용자 반응 1,756건
- Google Play: 1080건, DCInside: 360건, Reddit: 316건
- `앱/결제/쿠폰 오류` 라벨: 240건
- pain/want 신호: 240건
- 고심각도 신호: 88건
- 사업성·즉시 적용성·AI 적합성 통합 점수: 89.7점

| 후보 | 선정점수 | 데이터 근거 | 판단 |
|---|---|---|---|
| AI 주문 전 체크아웃 오류 방지 | 89.7 | n=240, pain/want=240, high=88, 별점=2.12 | 최종 선정 |
| AI 문제 해결·환불 안내 | 77.7 | 별점 1.39, high 107 | 아픔은 크지만 정책/CS 연동 부담 |
| AI 배달 리스크 예측 | 71.1 | n=140, high 54 | 실시간 배차 데이터 의존 |
| AI 리뷰 신뢰 요약 | 68.5 | n=187 | 구현은 쉬우나 직접 이탈 지점과 거리가 있음 |
| AI 최종금액·혜택 최적화 | 68.4 | n=171 | 체크아웃 AI의 보조 기능으로 포함 |

## 2. PRD

### 2.1 제품 목표
- 결제 직전 주문 실패 가능성을 줄여 주문 완료율을 높인다.
- 쿠폰/혜택/최종금액 관련 혼란을 줄여 CS 비용과 부정 리뷰를 줄인다.
- 사용자가 주문 전에 위험을 이해하고 수정할 수 있게 만든다.

### 2.2 핵심 사용자
- 쿠폰/무료배달/멤버십 혜택을 적극적으로 쓰는 가격 민감 사용자
- 빠르게 반복 주문하지만 실패 경험 이후 불안이 커진 사용자
- 배달 지연/취소/환불 경험으로 앱 신뢰가 낮아진 사용자

### 2.3 P0 요구사항
| ID | 요구사항 | 수용 기준 |
|---|---|---|
| FR-1 | 결제 직전 주문 스냅샷 생성 | cart_id, coupon_id, address_id, payment_id, merchant_status를 API 요청에 포함 |
| FR-2 | 쿠폰/혜택 적용 조건 검증 | 최소주문금액, 중복불가, 시간 제한, 멤버십 조건을 판정 |
| FR-3 | 최종금액 변동 탐지 | 장바구니 예상금액과 결제 직전 금액 차이를 원인별로 분해 |
| FR-4 | 주문 실패 위험 스코어 | low/medium/high와 위험 사유를 반환 |
| FR-5 | LLM 기반 설명 생성 | 사용자에게 1~2문장으로 이유와 해결 CTA를 제시 |
| FR-6 | 피드백 로깅 | 경고 노출, 수정 클릭, 주문 성공/실패를 이벤트로 저장 |

### 2.4 비기능 요구사항
- 결제 화면 응답 목표: 룰 기반 결과 500ms 내, AI 설명 포함 2초 내
- LLM 장애 시 룰 기반 경고와 고정 템플릿으로 graceful fallback
- 개인정보 최소 사용: 모델 학습에는 사용자 식별자 제거 후 이벤트 특징만 사용
- 환불/정책 안내는 확정 표현 금지, 가능성·필요 증빙·문의 경로만 안내

## 3. OCI 기반 아키텍처

```mermaid
flowchart LR
  A["요기요 앱<br/>결제 화면"] --> B["OCI API Gateway<br/>/safe-order/check"]
  B --> C["Risk Orchestrator<br/>OCI Functions 또는 OKE"]
  C --> D["Oracle DB / Autonomous DB<br/>주문 스냅샷·쿠폰 룰"]
  C --> E["OCI Data Science<br/>Model Deployment"]
  C --> F["OCI Generative AI<br/>설명 생성·임베딩·리랭크"]
  F --> G["Oracle AI Vector Search<br/>정책·리뷰 근거 검색"]
  H["OCI Object Storage<br/>리뷰·라벨·정책 문서"] --> G
  C --> I["OCI Logging/Monitoring<br/>전환·오류 지표"]
  C --> A
```

| OCI 서비스 | 이 프로젝트에서의 역할 | 왜 필요한가 |
|---|---|---|
| OCI API Gateway | 모바일 앱에서 들어오는 안심주문 체크 API 엔드포인트 | 인증, 라우팅, 요청 제한, 백엔드 추상화 |
| OCI Functions / OKE | Risk Orchestrator 실행 | 초기 MVP는 Functions, 본선 확장은 OKE로 컨테이너 운영 |
| Oracle Autonomous Database / Oracle AI Database | 주문 스냅샷, 쿠폰 룰, 이벤트 저장 | 관계형 데이터와 AI 검색을 한 DB 계열에서 확장 가능 |
| Oracle AI Vector Search | 정책/리뷰/과거 이슈 유사도 검색 | 키워드가 아니라 의미 기반으로 유사 이슈 검색 |
| OCI Generative AI | 설명 생성, 임베딩, 리랭크 | Chat/Embedding/Rerank 모델을 활용해 사용자 설명과 RAG 구성 |
| OCI Generative AI Agents | 정책/FAQ/혜택 문서 RAG 에이전트 | 지식 기반과 LLM을 결합한 안내형 에이전트 구성 |
| OCI Data Science | 분류/리스크 모델 학습과 배포 | Model Deployment로 HTTP 예측 엔드포인트 운영 |
| OCI Object Storage | 원천 리뷰, 라벨 데이터, 정책 문서, 모델 산출물 저장 | 정형/비정형 데이터를 저렴하게 저장하고 RAG 소스로 연결 |
| OCI Logging/Monitoring | API 오류, 경고율, 주문 성공률 관측 | 실험과 운영 품질 관리 |

## 4. Oracle 연동 상세 설계

### 4.1 실시간 요청 흐름
| 단계 | 요기요/서비스 동작 | OCI 연동 | 결과 |
|---|---|---|---|
| 1 | 사용자가 결제 화면 진입 | 앱이 /safe-order/check 호출 | 주문 스냅샷 생성 |
| 2 | 쿠폰·주소·결제수단·가게상태 전달 | OCI API Gateway가 인증/라우팅/요청 제한 | Risk Orchestrator로 전달 |
| 3 | 룰 엔진이 확정 오류 판정 | Oracle Autonomous DB의 coupon_rule/order_context 조회 | 확정 오류와 금액 변동 원인 산출 |
| 4 | ML 모델이 실패 가능성 예측 | OCI Data Science Model Deployment 호출 | risk_level, issue_probability 반환 |
| 5 | 근거 문서와 유사 이슈 검색 | Oracle AI Vector Search + OCI Embeddings | 정책/리뷰/FAQ 근거 검색 |
| 6 | 사용자 메시지 생성 | OCI Generative AI 또는 Generative AI Agents | 짧은 설명과 CTA 생성 |
| 7 | 결과 노출 후 행동 로깅 | Oracle DB + OCI Logging/Monitoring | 전환/수정/실패 데이터 축적 |

### 4.2 구현 기술 스택
| 계층 | MVP 기술 | Oracle/OCI 확장 | 해커톤에서 보여줄 것 |
|---|---|---|---|
| Frontend | React/Next.js 결제 화면 목업 | 요기요 앱 결제 화면 내 체크 카드 | 위험 카드, CTA, 금액 변화 설명 |
| API | FastAPI | OCI API Gateway + Functions | 단일 /safe-order/check 엔드포인트 |
| Orchestrator | Python service | OCI Functions 또는 OKE | 룰/모델/RAG 결과를 병합 |
| Database | PostgreSQL/SQLite | Oracle Autonomous Database | 쿠폰 룰, 주문 스냅샷, 이벤트 저장 |
| ML | scikit-learn/LightGBM | OCI Data Science Model Deployment | 체크아웃 이슈 분류와 리스크 스코어 |
| RAG | FAISS/로컬 검색 | Oracle AI Vector Search | 정책/FAQ/유사 이슈 의미 검색 |
| LLM | 프롬프트 템플릿 | OCI Generative AI Chat/Embeddings/Rerank | 사용자용 설명 생성 |
| Ops | CSV 로그 | OCI Logging/Monitoring | 경고율·전환율·오탐률 관측 |

### 4.3 Oracle을 붙이는 이유
- 단순 챗봇이 아니라 결제 직전 트랜잭션, 룰, 모델, RAG, 관측을 한 흐름으로 묶어야 한다.
- Oracle DB는 금액·쿠폰·주문 상태 같은 정형 데이터를 안정적으로 관리하고, Vector Search는 정책/리뷰 같은 비정형 근거 검색을 맡는다.
- OCI Data Science는 분류/리스크 모델을 HTTP 엔드포인트로 배포할 수 있어 앱 API에서 바로 호출하기 쉽다.
- OCI Generative AI는 확정 판정이 아니라 사용자가 이해할 수 있는 설명과 행동 버튼 문구를 생성하는 레이어로 제한해 환각 리스크를 낮춘다.

## 5. 모델 설계

| 모델/엔진 | 입력 | 출력 | MVP 구현 |
|---|---|---|---|
| 혜택 룰 엔진 | 쿠폰, 포인트, 멤버십, 장바구니 금액 | 적용 가능/불가와 사유 | Python 룰 엔진 + Oracle DB 룰 테이블 |
| 체크아웃 이슈 분류기 | 리뷰/문의/이벤트 텍스트 | 쿠폰 오류, 결제 오류, UI 불편 등 | TF-IDF + Logistic Regression 또는 LightGBM |
| 주문 실패 리스크 모델 | 가게 상태, 시간대, 거리, 결제/주소 특징 | low/medium/high | 샘플 피처 기반 리스크 스코어링 |
| RAG 검색 | 사용자 상황과 오류 코드 | 관련 정책/FAQ/유사 이슈 | Oracle AI Vector Search + OCI Embeddings |
| LLM 설명 레이어 | 룰 결과, 리스크 점수, 검색 근거 | 사용자용 설명과 CTA | OCI Generative AI Chat 모델 |

### API 예시
```json
{
  "request": {
    "cart_id": "cart_123",
    "user_context": {
      "membership": "yogiyo_plus",
      "address_validated": true
    },
    "cart": {
      "subtotal": 18500,
      "delivery_fee": 3000,
      "coupon_id": "WELCOME5000"
    },
    "merchant": {
      "open": true,
      "delivery_available": true
    },
    "payment": {
      "method": "card",
      "expected_total": 16500
    }
  },
  "response": {
    "safe_order_score": 72,
    "risk_level": "medium",
    "issues": [
      {
        "type": "coupon_condition",
        "message": "쿠폰 최소주문금액이 2,000원 부족합니다.",
        "cta": "메뉴 추가하기"
      },
      {
        "type": "amount_changed",
        "message": "결제 예정금액이 장바구니보다 2,000원 높습니다.",
        "cta": "금액 상세 보기"
      }
    ],
    "llm_explanation": "현재 쿠폰 조건이 충족되지 않아 결제금액이 예상보다 높아질 수 있습니다. 메뉴를 2,000원 이상 추가하면 쿠폰을 적용할 수 있어요."
  }
}
```

## 6. 데이터 설계

| 테이블/저장소 | 핵심 필드 | 목적 |
|---|---|---|
| checkout_precheck_event | event_id, cart_id, risk_level, issue_type, shown_at, clicked_cta, order_success | AI 점검 노출과 주문 결과 학습 |
| coupon_rule | coupon_id, min_order_amount, stackable, valid_time, member_only | 혜택 룰 엔진 |
| order_context_snapshot | cart_total, final_total, address_valid, merchant_open, delivery_available | 리스크 모델 피처 |
| support_policy_docs | policy_id, text, effective_date, embedding | RAG 근거 문서 |
| review_issue_embedding | review_id, issue_label, embedding, created_at | 유사 이슈 검색과 설명 근거 |

## 7. ML 운영·평가 설계

| 영역 | 설계 | 평가 지표 |
|---|---|---|
| 라벨 데이터 | 수집 리뷰와 커뮤니티 글을 checkout_app_reliability, issue_resolution 등으로 분류 | macro F1, 라벨별 precision/recall |
| 이슈 분류 모델 | 텍스트를 쿠폰, 결제, 주소, 앱오류, 금액변동 등으로 세분화 | F1, high severity recall |
| 리스크 모델 | 장바구니/쿠폰/주소/가게상태/시간대 특징으로 주문 실패 위험 예측 | AUC, calibration, high-risk precision |
| RAG 품질 | 정책 문서와 유사 리뷰를 검색해 설명 근거로 사용 | top-k hit rate, 근거 문서 정확도 |
| LLM 설명 | 룰 결과와 검색 근거만 입력해 짧은 안내 생성 | 금액/정책 환각률, CTA 클릭률 |
| 운영 모니터링 | 경고 노출 이후 수정/결제/이탈 이벤트 추적 | 전환율 상승, 오탐 신고율, CS 감소율 |

## 8. MVP와 본선 확장

| 구분 | 예선/MVP | 본선/OCI 확장 |
|---|---|---|
| API | FastAPI 로컬 서버 | OCI API Gateway + Functions 또는 OKE |
| DB | SQLite/PostgreSQL | Oracle Autonomous Database |
| 모델 | scikit-learn 분류기 | OCI Data Science Model Deployment |
| RAG | 로컬 FAISS 또는 단순 검색 | Oracle AI Vector Search + OCI Generative AI Agents |
| LLM | 프롬프트 기반 설명 | OCI Generative AI Chat/Embedding/Rerank |
| 관측 | CSV 로그 | OCI Logging/Monitoring |

## 9. 사업성

- 결제 완료율 개선: 결제 직전 이탈을 줄이는 가장 직접적인 위치에 개입한다.
- CS 비용 절감: 쿠폰/결제/취소 문의를 사전 예방한다.
- 프로모션 ROI 개선: 쿠폰이 실제로 적용되는 경험을 명확히 만들어 혜택 신뢰도를 높인다.
- 재방문율 방어: 주문 실패 경험 이후 이탈하는 사용자의 불신을 낮춘다.

성과 산식:
- 추가 주문 수 = 결제 진입 세션 × 안심주문 노출군 전환율 상승폭
- CS 절감 = 쿠폰/결제/취소 문의 수 × 예방 가능 비율 × 건당 처리 비용
- 신뢰 개선 = 안심주문 노출군 재주문율 - 미노출군 재주문율

A/B 테스트 설계:
- Control: 기존 결제 화면
- Treatment A: 룰 기반 안심주문 카드
- Treatment B: 룰 + AI 설명 + CTA
- Primary metric: 결제 진입 대비 주문 완료율
- Guardrail metric: 경고 노출 후 결제 포기율

## 10. USP

**요기요 안심주문 AI는 사후 고객센터가 아니라 결제 전 AI 안전망이다.**
- 메뉴 추천보다 결제 완료에 가까운 지점에서 작동한다.
- 쿠폰/금액/주소/배달 가능성처럼 실제 주문 실패 원인을 직접 다룬다.
- 룰 엔진과 AI 설명을 분리해 정확성과 사용성을 동시에 확보한다.
- OCI의 Data Science, Generative AI, Vector Search, API Gateway를 한 흐름으로 활용한다.

## 11. AIDA

| 단계 | 메시지 | 제품 장치 | 사업 효과 |
|---|---|---|---|
| Attention | 쿠폰 적용됐는데 결제 순간 금액이 바뀐 적 있나요? | 안심주문 체크 배지 | 문제 인식 |
| Interest | AI가 쿠폰, 최종금액, 주소, 배달 가능성을 한 번에 확인합니다. | 체크 결과 카드 | 기능 이해 |
| Desire | 주문 실패와 고객센터 문의를 줄이고 안전한 주문 상태로 바꿔줍니다. | 수정 CTA와 이유 설명 | 신뢰 상승 |
| Action | 안심주문으로 확인하고 결제하기 | 결제 버튼 옆 CTA | 주문 완료율 개선 |

## 12. 성공 지표

- Primary: 결제 진입 대비 주문 완료율
- Guardrail: 경고 노출 후 결제 포기율
- Product: 경고 후 수정 CTA 클릭률, 수정 후 주문 성공률
- Ops: 쿠폰/결제/취소 관련 CS 문의율
- Trust: 해당 라벨의 앱 리뷰 부정 비중과 평균 별점 변화

## 13. 리스크

| 리스크 | 대응 |
|---|---|
| AI가 과도하게 경고해 전환 방해 | 확정 오류와 추정 리스크를 UI에서 명확히 구분 |
| 혜택 룰 변경으로 설명 오류 | Oracle DB의 룰 테이블을 단일 진실 소스로 사용 |
| LLM 환각 | LLM은 룰/검색 결과만 설명하고 금액 판정은 하지 않음 |
| 개인정보 우려 | 사용자 식별자를 모델 학습에서 제거하고 최소 이벤트만 저장 |
| 운영 데이터 부족 | MVP는 룰 기반 + 라벨 데이터 분류로 시작하고 본선에서 요기요/오라클 환경 데이터로 확장 |

## 14. 참고 자료
- [요기요 X 오라클 해커톤 공식 안내](https://wesangcareer.ninehire.site/yogiyo_hackathon)
- [OCI Generative AI Overview](https://docs.oracle.com/en-us/iaas/Content/generative-ai/overview.htm)
- [OCI Generative AI Agents Overview](https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/overview.htm)
- [OCI Generative AI Embeddings](https://docs.oracle.com/en-us/iaas/Content/generative-ai/use-playground-embed.htm)
- [Oracle AI Vector Search Overview](https://docs.oracle.com/en/database/oracle/oracle-database/26/vecse/overview-ai-vector-search.html)
- [OCI Data Science Model Deployments](https://docs.oracle.com/iaas/data-science/using/model-dep-about.htm)
- [OCI API Gateway + Functions backend](https://docs.oracle.com/en-us/iaas/Content/APIGateway/Tasks/apigatewayusingfunctionsbackend.htm)
- [OCI Object Storage Overview](https://docs.oracle.com/en-us/iaas/Content/Object/Concepts/objectstorageoverview.htm)
