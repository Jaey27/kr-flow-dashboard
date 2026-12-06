"""실업수당 청구(주간) · JOLTS 채용률·해고율(월간) → data/claims.json (경제지표 탭 '실업수당 청구 · JOLTS' 카드)

    python scripts/claims_data.py

- FRED(UA=curl, 키 없음). 2020-01 부터.
    주간(주 마지막 토요일 날짜, 계절조정): ICSA 신규 청구 · CCSA 연속 청구 · IC4WSA 신규 4주 평균   (단위: 건 → 천 건으로 저장)
    월간(계절조정, 비율 %): JTSHIR 채용률 · JTSLDR 해고율(layoffs & discharges) · JTSQUR 자발적 이직률(quits) · JTSJOR 구인율
                     JTSJOL 구인 건수(천 건)
- 신규 청구는 매주 목요일(미 동부 08:30, 직전 토요일로 끝난 주), 연속 청구는 그보다 1주 늦은 주.
- JOLTS 는 기준월 다음다음 달 초에 나온다(10월분 → 12월 초).
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "claims.json"
START = "2020-01-01"
WEEKLY = {"icsa": "ICSA", "ccsa": "CCSA", "ic4w": "IC4WSA"}
MONTHLY = {"hires": "JTSHIR", "layoffs": "JTSLDR", "quits": "JTSQUR", "open_rate": "JTSJOR", "openings": "JTSJOL"}


def fred(sid: str) -> dict[str, float]:
    req = urllib.request.Request(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={START}", headers={"User-Agent": "curl/8.4.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = r.read().decode("utf-8").strip().splitlines()[1:]
    out = {}
    for row in rows:
        d, _, v = row.partition(",")
        if v not in ("", "."):
            out[d] = float(v)
    return out


def main() -> int:
    W = {k: fred(s) for k, s in WEEKLY.items()}
    M = {k: {d[:7]: v for d, v in fred(s).items()} for k, s in MONTHLY.items()}
    weeks = sorted(set(W["icsa"]) | set(W["ccsa"]))
    months = sorted(set().union(*[v.keys() for v in M.values()]))
    k1 = lambda v: None if v is None else round(v / 1000, 1)  # noqa: E731  건 → 천 건
    out = {"src": "FRED · DOL 주간 실업수당 청구(ICSA·CCSA·IC4WSA) · BLS JOLTS(JTSHIR·JTSLDR·JTSQUR·JTSJOR·JTSJOL)",
           "fetched": date.today().isoformat(), "weeks": weeks,
           "icsa": [k1(W["icsa"].get(d)) for d in weeks], "ccsa": [k1(W["ccsa"].get(d)) for d in weeks], "ic4w": [k1(W["ic4w"].get(d)) for d in weeks],
           "months": months, **{k: [M[k].get(m) for m in months] for k in MONTHLY}}
    # 불변식: 단위(천 건)·최신값 존재 — 신규 청구는 2020 봄을 빼면 수십만 건대, 연속 청구는 백만 건대
    li = next(v for v in reversed(out["icsa"]) if v is not None)
    lc = next(v for v in reversed(out["ccsa"]) if v is not None)
    assert 50 < li < 1500 and 500 < lc < 30000, f"청구 단위 이상: 신규 {li} · 연속 {lc}(천 건)"
    assert out["hires"][-1] is not None or out["hires"][-2] is not None, "JOLTS 채용률 최신값 없음"
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    lw = max(d for d in weeks if W["icsa"].get(d) is not None)
    lm = max(m for m in months if M["hires"].get(m) is not None)
    print(f"[claims] 신규 {lw} {li}천 · 연속 {lc}천 · JOLTS {lm} 채용률 {M['hires'][lm]}% 해고율 {M['layoffs'].get(lm)}% 이직률 {M['quits'].get(lm)}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
