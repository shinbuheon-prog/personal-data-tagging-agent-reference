---
description: 한 자리의 메타데이터만 꺼내 묶는다. 기본은 쓰지 않고 무엇이 달라지는지만 센다.
argument-hint: "<자리> [--write]"
---

1. `ledger-verifier` 에이전트로 검사를 먼저 돌린다. 빨가면 여기서 멈춘다.
2. `$ARGUMENTS`의 자리 하나에 대해 `metadata-export` 스킬로 일곱 값만 꺼낸다. 차단 규칙은 `.claude/tagging.local.md`의 `block`을 쓴다.
3. `locus-scanner` 에이전트가 묶고 `R` 블록을 채운다.
4. `--write`가 없으면 "묶음 n · 새 것 n · 달라진 것 n · 건너뛴 것 n"만 보고한다. 있으면 `scans/<자리>.json`에 쓴다.
