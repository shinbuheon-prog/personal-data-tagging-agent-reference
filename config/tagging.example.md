# 태깅 설정 예시

작업 폴더의 `.claude/tagging.local.md`로 복사해 채운다. 이 파일은 커밋하지 않는다.

```yaml
owner: me                    # 원장의 H.owner 기본값
language: ko
ledger_dir: ledger           # 비공개 작업 저장소 안의 원장 위치
scans_dir: scans

loci:                        # 세어 볼 자리. vocab.json의 locus와 같은 낱말을 쓴다
  - repo
  - device
  - drive
  - mail
  - calendar
  - chat

scope:                       # 주제 갈래. 정의는 vocab.json에 적는다
  - ops
  - research

block:                       # 두 겹 차단. 이 값들은 절대 커밋하지 않는다
  folder_ids: []             # 통째로 건너뛸 폴더 id
  name_patterns: []          # 이름에 들어 있으면 건너뛸 낱말(고객사·담당자 이름 등)

company_material: counts-only   # 회사 소속 자료는 원장에 들이지 않고 자리별 개수만 둔다

export:
  fields: [id, name, kind, bytes, created, modified, parent]   # 이 일곱 값만. 내용은 읽지 않는다
  window_days: 30

reconcile:
  cadence: weekly            # 길목 없는 자리의 정기 대조 주기
```

## 주의
- `block.*`에 적는 이름 목록은 그 자체가 민감 정보다. 로컬 설정에만 두고, 저장소의 검사는 **모양**(메일·전화번호 형태)으로만 만든다.
- 비밀값(API 키·토큰)은 이 파일에도 쓰지 않는다. 비밀 저장소에만 둔다.
