#!/usr/bin/env python3
"""자산 원장 검증 — 검사 7종 + 바닥 4종. 표준 라이브러리만 쓴다.

    python3 tools/tag_verify.py --ledger examples/ledger
    python3 tools/tag_verify.py --selftest

검사와 바닥의 뜻은 docs/checks-and-floors.md 에 있다.
검사 6·7 은 걸린 항목의 이름을 찍지 않는다. 줄 번호만 낸다.
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

UNDECIDED = "미정"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")
PHONE = re.compile(r"(?<!\d)(\+?\d{1,3}[ -])?\(?0?\d{1,3}\)?[ -]\d{3,4}[ -]\d{4}(?!\d)")


def load_jsonl(path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            row = json.loads(line)
            row["_line"] = n
            rows.append(row)
    return rows


def load(ledger_dir):
    d = Path(ledger_dir)
    return {
        "assets": load_jsonl(d / "assets.jsonl"),
        "routines": load_jsonl(d / "routines.jsonl"),
        "vocab": json.loads((d / "vocab.json").read_text(encoding="utf-8")),
        "floors": json.loads((d / "floors.json").read_text(encoding="utf-8")),
        "counts": json.loads((d / "counts.json").read_text(encoding="utf-8")),
    }


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k != "_line":
                yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def verify(led):
    """(코드, 메시지) 목록을 돌려준다. 비어 있으면 통과."""
    ng = []
    assets, routines = led["assets"], led["routines"]
    vocab, floors, counts = led["vocab"], led["floors"], led["counts"]

    def declared(category, value):
        return value in vocab.get(category, {})

    # 검사 5 — 입력 최소 개수. 아무것도 못 읽고 통과하는 것을 먼저 막는다.
    if len(assets) < floors.get("min_assets", 1):
        ng.append(("C5", f"자산 {len(assets)}개 — 최소 {floors.get('min_assets', 1)}개가 나와야 한다"))

    seen = set()
    unmeaning = undecided = 0
    for a in assets:
        aid, line = a.get("id", ""), a["_line"]
        r, h = a.get("R", {}), a.get("H", {})

        # 검사 7 — 회사 소속 · 기밀은 원장에 못 들어온다. 이름을 찍지 않는다.
        if h.get("affiliation") == "회사" or h.get("sensitivity") == "기밀":
            ng.append(("C7", f"assets.jsonl {line}번 줄 — 회사 소속 또는 기밀 자산은 원장에 들이지 않는다"))
            continue

        # 검사 6 — 모양으로 막는다(메일 · 전화번호). 걸린 문자열은 찍지 않는다.
        if any(EMAIL.search(s) or PHONE.search(s) for s in strings(a)):
            ng.append(("C6", f"assets.jsonl {line}번 줄 — 메일 또는 전화번호 모양의 값이 있다"))
            continue

        # 검사 1 — 필수 라벨
        missing = [k for k in ("locus", "measured_at") if not r.get(k)]
        missing += [k for k in ("scope", "sensitivity", "affiliation", "authored_by") if not h.get(k)]
        if missing:
            ng.append(("C1", f"{aid} — 라벨 누락: {', '.join(missing)}"))

        # 검사 2 — 어휘 미선언
        prefix = aid.split(":", 1)[0] if ":" in aid else ""
        if not declared("id_prefix", prefix):
            ng.append(("C2", f"{aid} — id 접두가 어휘에 없다"))
        for cat, val in (("locus", r.get("locus")), ("sensitivity", h.get("sensitivity")),
                         ("affiliation", h.get("affiliation")), ("authored_by", h.get("authored_by"))):
            if val and not declared(cat, val):
                ng.append(("C2", f"{aid} — {cat} 값 「{val}」이 어휘에 없다"))
        for s in h.get("scope") or []:
            if not declared("scope", s):
                ng.append(("C2", f"{aid} — scope 값 「{s}」이 어휘에 없다"))

        # 검사 3 — id 중복
        if aid in seen:
            ng.append(("C3", f"{aid} — 같은 id가 두 번 있다"))
        seen.add(aid)

        # 검사 4 — 적은이. 사람은 confirm 을 지나야 하고, 세션은 근거가 있어야 한다.
        who = h.get("authored_by")
        if who == "사람" and not h.get("confirmed_at"):
            ng.append(("C4", f"{aid} — 적은이가 사람인데 confirmed_at 이 없다"))
        if who == "세션" and h.get("meaning") and not h.get("basis"):
            ng.append(("C4", f"{aid} — 세션이 적은 의미에 근거(basis)가 없다"))

        unmeaning += 0 if h.get("meaning") else 1
        undecided += 1 if UNDECIDED in (h.get("sensitivity"), h.get("affiliation")) else 0

    # 루틴 — 닫힌 어휘 세 축, id 중복, 모양
    rids, unresolved = set(), 0
    for rt in routines:
        rid = rt.get("id", "")
        if any(EMAIL.search(s) or PHONE.search(s) for s in strings(rt)):
            ng.append(("C6", f"routines.jsonl {rt['_line']}번 줄 — 메일 또는 전화번호 모양의 값이 있다"))
            continue
        for cat, key in (("routine_domain", "domain"), ("locus", "locus"), ("invocation", "invocation")):
            if not declared(cat, rt.get(key)):
                ng.append(("C2", f"{rid} — {key} 값 「{rt.get(key)}」이 어휘에 없다"))
        if rid in rids:
            ng.append(("C3", f"{rid} — 같은 루틴 id가 두 번 있다"))
        rids.add(rid)
        unresolved += sum(1 for p in (rt.get("reads") or []) + (rt.get("writes") or []) if p not in seen)

    # 검사 7(이어서) — 회사 자료는 개수만. 선언된 갈래의 0 이상 정수만 올 수 있다.
    for key, val in counts.items():
        if not declared("count_key", key):
            ng.append(("C7", "counts.json — 선언되지 않은 갈래가 있다"))
        elif isinstance(val, bool) or not isinstance(val, int) or val < 0:
            ng.append(("C7", f"counts.json — {key} 에는 0 이상의 정수만 올 수 있다"))

    # 바닥 — 나빠지면 막힌다. 값을 바꾸는 것은 사람이 floors.json 에 이유를 적고 한다.
    if unmeaning > floors.get("max_unmeaning", 0):
        ng.append(("F1", f"의미 없는 자산 {unmeaning}개 — 바닥 {floors.get('max_unmeaning', 0)}"))
    if undecided > floors.get("max_undecided", 0):
        ng.append(("F2", f"미정 라벨 자산 {undecided}개 — 바닥 {floors.get('max_undecided', 0)}"))
    for rid in floors.get("required_routine_ids", []):
        if rid not in rids:
            ng.append(("F3", f"{rid} — 있어야 하는 루틴이 사라졌다"))
    if unresolved > floors.get("max_unresolved_pointers", 0):
        ng.append(("F4", f"루틴 포인터 미해소 {unresolved}회 — 바닥 {floors.get('max_unresolved_pointers', 0)}"))

    stats = {"assets": len(assets), "unmeaning": unmeaning, "undecided": undecided,
             "routines": len(routines), "unresolved": unresolved}
    return ng, stats


def selftest(ledger_dir):
    """지키려는 것을 일부러 깨서, 해당 검사가 빨개지는지 본다."""
    base = load(ledger_dir)
    ng, _ = verify(base)
    if ng:
        print("selftest: 기준 원장이 먼저 통과해야 한다")
        return 1

    def a0(l): return l["assets"][0]
    breaks = [
        ("C1", lambda l: a0(l)["H"].pop("sensitivity")),
        ("C2", lambda l: a0(l)["R"].update(locus="어딘가")),
        ("C3", lambda l: l["assets"].append(copy.deepcopy(a0(l)))),
        ("C4", lambda l: a0(l)["H"].update(authored_by="사람", confirmed_at="")),
        ("C5", lambda l: l["assets"].clear()),
        ("C6", lambda l: a0(l)["H"].update(not_this="문의는 someone@example.com")),
        ("C7", lambda l: a0(l)["H"].update(affiliation="회사")),
        ("C7", lambda l: l["counts"].update({next(iter(l["counts"])): "많음"})),
        ("F1", lambda l: [a["H"].update(meaning="") for a in l["assets"]]),
        ("F2", lambda l: [a["H"].update(sensitivity=UNDECIDED) for a in l["assets"]]),
        ("F3", lambda l: l["routines"].clear()),
        ("F4", lambda l: l["routines"][0].update(reads=["doc:없는-자산"] * 99)),
    ]
    failed = 0
    for code, mutate in breaks:
        led = copy.deepcopy(base)
        mutate(led)
        codes = {c for c, _ in verify(led)[0]}
        ok = code in codes
        failed += 0 if ok else 1
        print(f"  {'잡음' if ok else '못 잡음'}  {code}")
    print(f"selftest: {len(breaks) - failed}/{len(breaks)} 잡음")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description="자산 원장 검증")
    ap.add_argument("--ledger", default="examples/ledger")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest(args.ledger)
    ng, s = verify(load(args.ledger))
    print(f"자산 {s['assets']} · 의미 빈칸 {s['unmeaning']} · 미정 {s['undecided']} · "
          f"루틴 {s['routines']} · 포인터 미해소 {s['unresolved']} · NG {len(ng)}")
    for code, msg in ng:
        print(f"  NG {code}  {msg}")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
