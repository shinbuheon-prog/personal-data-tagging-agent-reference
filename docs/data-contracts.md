# 데이터 계약

스킬과 에이전트 사이를 오가는 파일의 형태. 모든 목록은 `id` 순으로 정렬해 쓴다 — 다시 구우면 0줄 diff가 나야 한다.

## ExportRow — 내보내기 한 줄
```
id · name · kind · bytes · created · modified · parent
```
탭 구분, 머리행 없음. 이 일곱 값 외에는 꺼내지 않는다. 비공개 작업 폴더에만 두고 커밋하지 않는다.

## Scan — `scans/<자리>.json`
```json
{
  "locus": "drive",
  "measured_at": "2026-01-05",
  "input_rows": 133,
  "skipped": 4,
  "bundles": [
    { "id": "doc:reading-notes",
      "R": { "locus": "drive", "path_hint": "Notes/reading/", "bytes": 90211,
             "fingerprint": "sha256:…", "measured_at": "2026-01-05", "bundle_size": 9 } }
  ]
}
```
- `input_rows`가 0이면 스캔은 실패다.
- `skipped`는 개수만이다. 건너뛴 이름은 어디에도 없다.

## Proposal — `ledger/proposals/<자리>.jsonl`
```json
{ "id": "doc:reading-notes",
  "R": { "…": "Scan과 같다" },
  "G": { "meaning": "읽은 자료의 요약 노트 묶음", "not_this": "미정", "scope": ["research"],
         "sensitivity": "미정", "affiliation": "개인", "basis": "폴더 이름과 파일 종류",
         "decision": "거부" } }
```
- `decision`은 `거부` / `들인다`. 에이전트는 `거부`로만 쓴다. `들인다`는 사람이 고친다.

## Asset — `ledger/assets.jsonl`
`docs/label-model.md`의 R / H / G 구조. 등록된 줄의 `G`는 비어 있다.

## Routine — `ledger/routines.jsonl`
```json
{ "id": "routine:weekly-reconcile", "domain": "관리", "locus": "repo", "invocation": "수동",
  "cadence": "주 1회", "minutes": 20,
  "reads": ["doc:reading-notes"], "writes": [],
  "last_run": "2026-01-02", "grace_days": 10, "no_record_reason": "" }
```
- `reads`/`writes`는 자산 `id`다. 원장에 없는 `id`는 "미해소 포인터"로 센다.
- `last_run`을 못 찾으면 `기록 없음`으로 적고 `no_record_reason`에 이유를 적는다.

## Vocab — `ledger/vocab.json`
`{ "<갈래>": { "<값>": "<정의>" } }`. 갈래: `locus` · `scope` · `sensitivity` · `affiliation` · `authored_by` · `id_prefix` · `routine_domain` · `invocation` · `count_key`.

## Floors — `ledger/floors.json`
```json
{ "min_assets": 5, "max_unmeaning": 1, "max_undecided": 0, "max_unresolved_pointers": 1,
  "required_routine_ids": ["routine:ledger-verify"],
  "notes": [ { "date": "…", "floor": "…", "value": 1, "why": "…" } ] }
```
값을 바꾸면 `notes`에 이유를 한 줄 더한다.

## Counts — `ledger/counts.json`
`{ "<count_key>": <0 이상의 정수> }`. 회사 소속 자료는 여기에 개수로만 존재한다. 문자열·목록·이름은 올 수 없다.

## VerifyResult — 검증 출력
```
자산 n · 의미 빈칸 n · 미정 n · 루틴 n · 포인터 미해소 n · NG n
  NG <코드>  <메시지>
```
종료 코드 0은 통과, 1은 NG다.
