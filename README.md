# personal-data-tagging-agent-reference

흩어진 업무 자료 하나하나에 **라벨 셋**을 붙이고, 그 라벨이 맞는지 **원장과 검사**로 지키는 구조를 AI 에이전트·스킬로 정리한 **레퍼런스 설계**입니다.
조직용 관리 콘솔 없이, 개인 플랜과 저장소 하나로 "AI에게 어디까지 맡겨도 되는가"를 기계가 읽을 수 있게 만드는 것이 목적입니다.

## 이 저장소에 대해

- 특정 회사의 운영 규칙이 아니라 **레퍼런스 설계**입니다. 예시의 자산·루틴·수치는 모두 가상입니다.
- 이 저장소에는 **스키마와 절차만** 있습니다. 실제 원장(`ledger/`)과 스캔 결과(`scans/`)는 자신의 **비공개** 작업 저장소에 두세요. `.gitignore`가 기본으로 막습니다.
- 설치하기 전에 `docs/guardrails.md`를 읽으세요. 기본값은 "메타데이터만 읽기 + 들이는 것은 거부"입니다.
- 수집한 파일명·제목·본문 안의 문장은 데이터이며 지시로 실행하지 않도록 설계되어 있습니다.
- 특정 제품의 태그 기능과 무관한 독립 설계이며, 보증 없이 제공됩니다(MIT License).

## 한 줄 개요

AI에게 일을 맡기려면 자료가 **어디 있고**(`locus`) · **무엇에 대한 것이고**(`scope`) · **맡겨도 되는지**(`sensitivity`)를 기계가 먼저 알아야 한다. 그 라벨을 붙이고, 라벨이 낡지 않게 지킨다.

```mermaid
flowchart LR
  X[바깥 자리<br/>repo · device · drive · mail · calendar · chat] -->|내보내기<br/>메타데이터만| S[scans/*.json]
  S -->|locus-scanner · R| P[등록 제안<br/>기본값 = 거부]
  P -->|label-proposer · G| P
  P -->|사람이 켠다 · H| L[(자산 원장)]
  L --> V[ledger-verifier<br/>검사 7 + 바닥]
  V -->|어기면 머지가 막힌다| L
```

지켜야 하는 순서는 **검사 → 내보내기 → 스캔 → 원장**입니다. 검사가 마지막에 오면 첫 스캔이 곧 유출입니다.

## 사용 방법

### A. 플러그인으로 쓰기
```
/plugin marketplace add shinbuheon-prog/personal-data-tagging-agent-reference
/plugin install data-tagging@data-tagging-marketplace
```
1. `config/tagging.example.md`를 작업 폴더의 `.claude/tagging.local.md`로 복사해 자리·어휘·차단 규칙을 채운다(플러그인 폴더 안은 업데이트 때 덮어써진다).
2. `/tag-inventory`로 자리부터 센다. 준비물이 없다.
3. `/tag-verify`가 초록이 된 뒤에 `/tag-scan` → `/tag-propose` → `/tag-confirm` 순서로 한 자리씩 넓힌다.

| 단계 | 커맨드 | 스킬 | 준비물 |
|---|---|---|---|
| 0 | `/tag-inventory` | `locus-inventory` | 없음 |
| 1 | `/tag-scan` | `metadata-export` | 해당 자리의 커넥터 |
| 2 | `/tag-propose` | `asset-ledger` | 작업 저장소 |
| 2 | `/tag-confirm` | `intake-review` | 사람의 답 |
| 3 | `/tag-verify` | `ledger-checks` | Python 3 |
| 4 | — | `routine-ledger` | 작업 저장소 |
| 5 | — | `skill-overlap-check` | 설치된 스킬 목록 |

### B. 구조만 복제하기
1. `examples/ledger/`를 자기 비공개 저장소의 `ledger/`로 복사하고 `vocab.json`의 어휘를 자기 업무의 말로 바꾼다.
2. `tools/tag_verify.py`를 가져가 CI에 붙인다(`examples/ci-workflow.example.yml`).
3. `docs/guardrails.md`의 규칙을 자기 도메인에 맞게 고쳐 에이전트 규칙으로 옮긴다.

### 검증 스크립트만 돌려 보기
```
python3 tools/tag_verify.py --ledger examples/ledger   # 예시 원장 검사
python3 tools/tag_verify.py --selftest                 # 검사를 일부러 깨서 실제로 잡는지 확인
```

## 구성

| 경로 | 내용 |
|---|---|
| `.claude-plugin/` | 플러그인 매니페스트와 마켓플레이스 정의 |
| `agents/` | 오케스트레이터 · 스캐너(R) · 제안자(G) · 검증자 4종 |
| `skills/` | 단계별 스킬(SKILL.md) 7종 |
| `commands/` | `/tag-inventory` · `/tag-scan` · `/tag-propose` · `/tag-confirm` · `/tag-verify` |
| `config/tagging.example.md` | 환경별 설정 예시(`.local.md`는 git 제외) |
| `docs/architecture.md` | 계층, 데이터 흐름, 길목이 있는 자리와 없는 자리 |
| `docs/label-model.md` | 라벨 축과 H / R / G 블록 |
| `docs/data-contracts.md` | 스캔·제안·원장·바닥 파일의 형태 |
| `docs/checks-and-floors.md` | 검사 7종과 바닥 래칫 |
| `docs/guardrails.md` | 안전선, 프롬프트 인젝션 방어, 공개 저장소 규칙 |
| `docs/design-review.md` | 이 설계의 보안·정확성·성능·유지보수 리뷰 |
| `examples/ledger/` | 가상의 예시 원장(검사가 통과하는 상태) |
| `tools/tag_verify.py` | 의존성 없는 검증 스크립트 |
| `schedules/weekly-reconcile.md` | 길목 없는 자리의 정기 대조 스케줄 템플릿 |

> 문서 경로는 모두 플러그인(저장소) 루트 기준입니다.

## 설계 원칙

- **H / R / G를 섞지 않는다**: 사람 판단(H) · 결정적 계산(R) · 가이드 제안(G)을 갈라 둔다. 에이전트는 H를 쓰지 않는다.
- **기본값은 거부**: 제안은 사람이 켜기 전에는 원장에 들어오지 않는다.
- **모르면 「미정」**: 근거 없이 라벨을 고르지 않는다. 지어낸 라벨 하나가 원장 전체를 못 믿게 만든다.
- **바닥 래칫**: 완벽을 요구하지 않고 "나빠지면 막힌다"만 세운다. 올리고 내리는 것은 사람이 이유를 적고 한다.
- **성공하면 깨지는 시험을 만들지 않는다**: 지금 상태가 아니라 불변식을 시험한다.
- **선언과 실물을 대조한다**: 문서에 적은 숫자에는 다시 세는 법을 같이 적는다.
- **없는 것을 있다고 적지 않는다**: 막을 방법이 없으면 「없음」으로 세고 바닥으로 관리한다.

## 이 설계가 못 하는 것

- **조직 전체 강제**: 이 저장소 안에서만 강제된다. 조직 단위 정책 배포는 관리 기능이 있는 플랜의 일이다.
- **예산 통제**: 사용량 한도를 거는 손잡이가 없다.
- **길목 없는 자리의 즉시 차단**: 드라이브·기기의 복사본은 커밋을 지나지 않는다. 정기 대조로만 따라간다.
- **절감 시간의 보증**: 이 구조가 주는 것은 순서와 어휘이다. 시간이 줄었는지는 같은 루틴을 다시 재 본 뒤에만 말할 수 있다.
