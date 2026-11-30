# W23 설계 소유자 결정 기록 (2026-11-29)

소유자(lunarpulse_, Discord message id `1576771027914989712`)가
`docs/design/w23-adapter-decision.md` §8의 승인 요청 8개 항목에 대해
**"전부 승인 진행해"**로 답했다.

- **① W3 어댑터 교체**: 승인. §1 래퍼를 새 이미지의 `/opt/foundry/die`에
  패키징하고 호스트 설치는 기존 호출자용으로 유지한다. rustain 전송 계층
  수정가 필요하면 별도 식별된 소스/바이너리 변경으로 승인 대상이 된다.
- **② 네트워크·데이터 공개**: 승인. 모든 자식 `network=none`, 단일 모델
  소켓, 브로커 경유 TLS egress 단일 provider origin. 승인된 데이터만 브로커를
  통해서 호스트를 떠날 수 있다. GitHub/API 읽기·레지스트리·발행은 별도 요청.
- **③ 자격증명 관리자**: 승인. Die측 브로커가 die.env·provider 키를 독점.
- **④ 실행 프로파일·지출 정책**: 구조 승인(작업당 최대 2호출·수정 0·
  zero-call inspector·기존 Git check·송신 전 내구 예약·모호 결과 전액 홀드).
  **C(마이크로USD)·provider/모델·토큰 상한은 grant 발급 시점에 소유자가
  지정한다** — 미설정 필드는 발급을 막는다(설계 문서 §3 원칙 그대로).
- **⑤ 툴체인·워크스페이스**: 승인. 고정 오프라인 툴체인·vendored 의존성·
  `cargo check --locked --offline` Die 액션·§4 자원 상한.
- **⑥ 시간·실패 정책**: 승인. §5 예산안(600초 lease·480초 launcher·60/65초
  전송 deadline)을 자격시험용 가설로 채택. 실측 후보에서 증거 재획득.
- **⑦ 제품 연속성·자격시험 범위**: 승인. selected-pack 경로·zero-call
  inspector·회복 가능한 collected 핸드오프·조건부 B5 성공 관측 포함,
  W32 동결 전 의도된 후보에서 자격시험.
- **⑧ 단일 실실행 승인**: 원칙만 승인 — 자격시험 통과 후 개별 grant로
  별도 발급. 인간 결과 승인·push/PR은 계속 별개 결정.

이 결정은 설계 승인이며 실제 작업 실행·provider 지출은 §8-8의 별도 grant가
있어야만 가능하다. 결정 시점의 인수 체인: `508fca10`→`e3631b1`→`a4e07fd`→
`7ce910d`→`554b8ca` (전부 origin push 완료).
