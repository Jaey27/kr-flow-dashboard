"""미국 경제지표 시장 예상치(컨센서스) 원장 → data/consensus.json (경제지표 탭 '고용 세부' 카드의 예상치·예상 대비)

    python scripts/consensus_data.py

- 원천: ForexFactory 주간 캘린더 JSON (https://nfs.faireconomy.media/ff_calendar_thisweek.json, 키·로그인 없음)
  · 이번 주(일~토, 미 동부) 일정만 준다. 지난주 파일은 없다 → 매일 받아서 원장에 쌓는다. 원장이 끊기면 그 주 예상치는 영영 없다.
  · 실제치(actual)는 비어 있다 → 실제치는 각 카드의 원천(BLS 등)에서 가져온다.
  · 발표 시각이 지난 항목은 예상치를 더 고치지 않는다(발표 직전 값으로 고정).
- 수기 보완: data/manual/consensus_manual.json
  · "ff": 원장이 생기기 전 주의 ForexFactory 스냅샷(원문 그대로)
  · "items": ForexFactory에 없는 항목(민간 고용·임금 YoY 등)이나 바로잡을 값. 기준월(ref)·출처(src) 필수. 같은 칸이면 items 가 이긴다.
- 고용 지표는 발표월의 전월을 기준월로 본다(셧다운 등으로 밀린 달은 items 에 ref 를 직접 적어 바로잡는다).
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "consensus.json"
MAN = ROOT / "data" / "manual" / "consensus_manual.json"
FF_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
FF_SRC = "ForexFactory 주간 캘린더"

# ForexFactory 제목 → 고용 카드 칸. 단위: nfp·private = 천 명, 나머지 = %
EMP_KEYS = {
    "Non-Farm Employment Change": "nfp",
    "Unemployment Rate": "ur",
    "Average Hourly Earnings m/m": "ahe_mom",
}


def num(s: str | None) -> float | None:
    """'92K' → 92, '-6K' → -6, '7.44M' → 7440, '4.1%' → 4.1 (K·M 은 천 단위로 맞춤)."""
    if not s:
        return None
    m = re.fullmatch(r"\s*([<>]?)\s*(-?\d+(?:\.\d+)?)\s*([KMB%]?)\s*", s)
    if not m or m.group(1):
        return None
    v, u = float(m.group(2)), m.group(3)
    return round(v * {"K": 1, "M": 1000, "B": 1_000_000}.get(u, 1), 4)


def ff_fetch() -> list[dict]:
    req = urllib.request.Request(FF_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def ref_month(iso: str) -> str:
    d = datetime.fromisoformat(iso)
    y, m = (d.year, d.month - 1) if d.month > 1 else (d.year - 1, 12)
    return f"{y}-{m:02d}"


def merge(led: dict, rows: list[dict], seen: str, src: str) -> int:
    now = datetime.now(timezone.utc)
    n = 0
    for x in rows:
        if x.get("country") != "USD" or x.get("impact") not in ("High", "Medium"):
            continue
        k = f"{x['date']}|{x['title']}"
        old = led.get(k)
        when = datetime.fromisoformat(x["date"])
        if old and when <= now and old.get("forecast"):
            old["last_seen"] = seen  # 발표 뒤엔 예상치 고정
            continue
        led[k] = {"date": x["date"], "title": x["title"], "impact": x["impact"], "forecast": x.get("forecast") or "",
                  "previous": x.get("previous") or "", "first_seen": (old or {}).get("first_seen", seen), "last_seen": seen, "src": src}
        n += 1
    return n


def main() -> int:
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    led = {f"{e['date']}|{e['title']}": e for e in old.get("events", [])}
    man = json.loads(MAN.read_text(encoding="utf-8")) if MAN.exists() else {}
    for snap in man.get("ff", []):
        merge(led, snap["rows"], snap["seen"], f"{FF_SRC} ({snap['seen'][:10]} 스냅샷)")
    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="minutes")
    ok = True
    try:
        n = merge(led, ff_fetch(), stamp, FF_SRC)
        print(f"[consensus] ForexFactory 이번 주 USD 항목 {n}건 갱신")
    except Exception as e:  # 원천 실패 = 원장은 그대로 두고 다음 실행에서 다시
        ok = False
        print(f"[consensus] ForexFactory 실패: {e}")

    emp: dict[str, dict] = {}
    for e in led.values():
        key = EMP_KEYS.get(e["title"])
        v = num(e["forecast"])
        if key and v is not None:
            emp.setdefault(ref_month(e["date"]), {})[key] = {"v": v, "src": e["src"], "release": e["date"][:10]}
    for it in man.get("items", []):
        assert it.get("ref") and it.get("key") and it.get("src") and it.get("v") is not None, f"수기 예상치에 ref·key·v·src 필요: {it}"
        emp.setdefault(it["ref"], {})[it["key"]] = {"v": it["v"], "src": it["src"], "release": it.get("release", "")}

    out = {"src": f"{FF_SRC} ({FF_URL}) + data/manual/consensus_manual.json", "updated": stamp, "ff_ok": ok,
           "events": sorted(led.values(), key=lambda e: (e["date"], e["title"])), "emp": dict(sorted(emp.items()))}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    last = max(emp) if emp else None
    print(f"[consensus] 원장 {len(led)}건 · 고용 예상치 최신 기준월 {last}: {emp.get(last)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
