---
description: 원장을 검사 7종과 바닥으로 대조한다. 어기면 NG를 낸다.
argument-hint: "[--selftest]"
---

`ledger-verifier` 에이전트를 호출해 `ledger-checks` 스킬을 따른다.

1. `python3 tools/tag_verify.py --ledger <ledger_dir>`를 돌린다.
2. `$ARGUMENTS`에 `--selftest`가 있으면 검사를 일부러 깨서 실제로 잡는지도 확인한다.
3. 결과를 "자산 n · 의미 빈칸 n · 미정 n · NG n" 한 줄과 NG 목록으로 보고한다.
