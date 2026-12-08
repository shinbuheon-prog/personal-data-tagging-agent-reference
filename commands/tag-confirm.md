---
description: 등록 제안에 사람이 답한 것만 원장에 들인다. 전부 아니면 전무로 합친다.
argument-hint: "<자리>"
---

`intake-review` 스킬을 따른다.

1. `ledger/proposals/<자리>.jsonl`에서 사람이 `decision: 들인다`로 바꾼 줄만 고른다. 에이전트가 대신 바꾸지 않는다.
2. 고른 줄에 어휘에 없는 값, 겹치는 `id`, 「미정」인 `sensitivity`·`affiliation`이 하나라도 있으면 **아무것도 쓰지 않고** 거부한다.
3. 통과하면 `G`를 `H`로 옮기고 `authored_by: 사람`, `confirmed_at`을 적어 `assets.jsonl`에 합친다. 정렬은 `id` 순이다.
4. `/tag-verify`를 돌려 결과를 보고한다.
