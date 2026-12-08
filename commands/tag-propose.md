---
description: 스캔 결과에 라벨 제안(G)을 달아 등록 제안 파일을 만든다. 전부 「거부」 상태로 나온다.
argument-hint: "<자리>"
---

1. `scans/<자리>.json`이 없으면 `/tag-scan <자리> --write`를 먼저 하라고 알린다.
2. `label-proposer` 에이전트가 `asset-ledger` 스킬의 규칙으로 제안을 만든다.
3. `ledger/proposals/<자리>.jsonl`에 쓰고 "제안 n · 미정 n · 이미 있음 n"을 보고한다. 원장(`assets.jsonl`)은 건드리지 않는다.
