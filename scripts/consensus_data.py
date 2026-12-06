"""미국 경제지표 시장 예상치(컨센서스)·첫 발표치 → data/consensus.json (경제지표 탭 카드들의 예상치·예상 대비)

    python scripts/consensus_data.py            # 평소(최근분만 다시 받음)
    python scripts/consensus_data.py --full     # TradingView 기준월 캐시를 2020-01부터 다시 받음

원천(키·로그인 없음)
1) Investing.com 지표 차트 JSON  https://sbcharts.investing.com/events_charts/us/{id}.json
   · 발표마다 forecast(예상) · actual · revised. ★ actual 은 '다음 발표 때 고쳐진 값'으로 덮이고, revised 에 '첫 발표치'가 남는다
     (확인: 2020-02-07 NFP actual 273 / revised 225 = 첫 발표 225K, 2026-11 발표분 Sep 29→60→3). 그래서 첫 발표치 = revised 있으면 revised, 없으면 actual.
   · 가끔 한 발표가 빠진다(2026-11-10 CPI YoY 등) → 아래 2)·3)으로 메움.
2) TradingView 경제 캘린더 (cpi_dashboard 와 같은 원천)  발표일 → 기준월(referenceDate) 매칭용 + 예상치 보조.
   · actual 은 최신 수정치라 첫 발표치로 쓰지 않는다.
3) ForexFactory 이번 주 JSON (지난주 파일 없음 → 매일 원장 events 에 쌓고, 발표 뒤 고정). 1)에 빠진 최근 예상치 보조.
4) data/manual/consensus_manual.json  "ff": 원장 시작 전 FF 스냅샷 / "items": 수기(ref·key·v·src 필수, 가장 우선).

기준월: 월간 = TradingView referenceDate(같은 발표일) → 없으면 발표월 − 1(JOLTS − 2).
        주간 실업수당 청구 = 발표일 직전 토요일(신규), 그보다 1주 전(연속). FRED ICSA·CCSA 날짜(주 마지막 토요일)와 같다.
값 단위: 고용·청구·JOLTS 구인 = 천 명/천 건, 나머지 = %.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "consensus.json"
MAN = ROOT / "data" / "manual" / "consensus_manual.json"
CACHE = ROOT / "data" / "consensus_cache"
WEB_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
INV = "https://sbcharts.investing.com/events_charts/us/{}.json"
TV = "https://economic-calendar.tradingview.com/events"
FF_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
START = date(2020, 1, 1)

# key, Investing id, TradingView 제목, ForexFactory 제목, 기준월 규칙(m=발표월−1, m2=−2, w0=직전 토요일, w1=그 1주 전), Investing·TV 배수
SPEC = [
    ("nfp", 227, "Non Farm Payrolls", "Non-Farm Employment Change", "m", 1),
    ("private", 528, "Nonfarm Payrolls Private", None, "m", 1),
    ("ur", 300, "Unemployment Rate", "Unemployment Rate", "m", 1),
    ("ahe_mom", 8, "Average Hourly Earnings MoM", "Average Hourly Earnings m/m", "m", 1),
    ("ahe_yoy", 1777, "Average Hourly Earnings YoY", None, "m", 1),
    ("icsa", 294, "Initial Jobless Claims", "Unemployment Claims", "w0", 1),
    ("ccsa", 522, "Continuing Jobless Claims", None, "w1", 1),
    ("jolts_open", 1057, "JOLTs Job Openings", "JOLTS Job Openings", "m2", 1000),
    ("ppi_mom", 238, "PPI MoM", "PPI m/m", "m", 1),
    ("ppi_yoy", 734, "PPI YoY", None, "m", 1),
    ("ppi_core_mom", 62, "Core PPI MoM", "Core PPI m/m", "m", 1),
    ("ppi_core_yoy", 735, "Core PPI YoY", None, "m", 1),
    ("ppi_xfet_mom", 2049, "PPI Ex Food Energy and Trade Services MoM", None, "m", 1),
    ("ppi_xfet_yoy", 2048, "PPI Ex Food Energy and Trade Services YoY", None, "m", 1),
    ("rs_mom", 256, "Retail Sales MoM", "Retail Sales m/m", "m", 1),
    ("rs_xauto", 63, "Retail Sales Ex Autos MoM", "Core Retail Sales m/m", "m", 1),
    ("rs_ctrl", 1506, "Retail Sales Control Group", None, "m", 1),
    ("rs_xautogas", 1507, "Retail Sales Ex Gas/Autos MoM", None, "m", 1),
    ("pce_mom", 904, "PCE Price Index MoM", None, "m", 1),
    ("pce_yoy", 906, "PCE Price Index YoY", None, "m", 1),
    ("pce_core_mom", 61, "Core PCE Price Index MoM", "Core PCE Price Index m/m", "m", 1),
    ("pce_core_yoy", 905, "Core PCE Price Index YoY", None, "m", 1),
]
TV_TITLES = {s[2]: s[0] for s in SPEC}
FF_TITLES = {s[3]: s[0] for s in SPEC if s[3]}
RULE = {s[0]: s[4] for s in SPEC}


def get(url: str, **hdr) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": WEB_UA, **hdr})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def num(s) -> float | None:
    """ForexFactory 문자열 '92K' → 92, '7.44M' → 7440, '4.1%' → 4.1 (K·M 은 천 단위)."""
    if s is None or s == "":
        return None
    if isinstance(s, (int, float)):
        return float(s)
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*([KMB%]?)\s*", str(s).replace(",", ""))
    if not m:
        return None
    return round(float(m.group(1)) * {"K": 1, "M": 1000, "B": 1_000_000}.get(m.group(2), 1), 4)


def ref_of(key: str, rel: date, tvref: dict) -> str:
    r = RULE[key]
    if r in ("w0", "w1"):
        sat = rel - timedelta(days=((rel.weekday() - 5) % 7) or 7)
        return (sat - timedelta(days=7 if r == "w1" else 0)).isoformat()
    for d in (rel, rel - timedelta(days=1), rel + timedelta(days=1)):
        if (key, d.isoformat()) in tvref:
            return tvref[(key, d.isoformat())]
    lag = 2 if r == "m2" else 1
    y, m = rel.year, rel.month - lag
    while m < 1:
        y, m = y - 1, m + 12
    return f"{y}-{m:02d}"


# ---------------------------------------------------------------- 원천별 수집
def tv_events(full: bool) -> tuple[list[dict], bool]:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / "tv.json"
    ev = {} if full or not p.exists() else {e["id"]: e for e in json.loads(p.read_text(encoding="utf-8"))}
    cur = START if not ev else date.fromisoformat(max(e["date"] for e in ev.values())[:10]) - timedelta(days=60)
    end, ok = date.today() + timedelta(days=21), True
    while cur < end:
        nxt = cur + timedelta(days=45)
        try:
            body = get(f"{TV}?from={cur.isoformat()}T00:00:00.000Z&to={nxt.isoformat()}T00:00:00.000Z&countries=US", Origin="https://www.tradingview.com")
            for e in json.loads(body).get("result", []):
                if e.get("title") in TV_TITLES:
                    ev[e["id"]] = {k: e.get(k) for k in ("id", "title", "date", "actual", "forecast", "referenceDate")}
        except Exception as x:  # 한 구간 실패 = 캐시 값 유지
            ok = False
            print(f"[consensus] TradingView {cur} 실패: {x}")
        cur = nxt
        time.sleep(0.4)
    out = sorted(ev.values(), key=lambda e: e["date"])
    p.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out, ok


def inv_rows(iid: int) -> tuple[list[dict], bool]:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"inv_{iid}.json"
    try:
        # Python urllib 은 Cloudflare 가 403(TLS 지문) → curl 로 받는다(12/06 확인, 같은 UA로 curl 200)
        body = subprocess.run(["curl", "-s", "-f", "--max-time", "60", "-A", WEB_UA, INV.format(iid)], capture_output=True, check=True).stdout
        attr = json.loads(body)["attr"]
        p.write_text(json.dumps(attr, ensure_ascii=False), encoding="utf-8")
        return attr, True
    except Exception as x:
        print(f"[consensus] Investing {iid} 실패: {x} → 캐시")
        return (json.loads(p.read_text(encoding="utf-8")) if p.exists() else []), False


def ff_merge(led: dict, rows: list[dict], seen: str, src: str) -> int:
    now, n = datetime.now(timezone.utc), 0
    for x in rows:
        if x.get("country") != "USD" or x.get("impact") not in ("High", "Medium"):
            continue
        k = f"{x['date']}|{x['title']}"
        old = led.get(k)
        if old and datetime.fromisoformat(x["date"]) <= now and old.get("forecast"):
            old["last_seen"] = seen  # 발표 뒤엔 예상치 고정
            continue
        led[k] = {"date": x["date"], "title": x["title"], "impact": x["impact"], "forecast": x.get("forecast") or "",
                  "previous": x.get("previous") or "", "first_seen": (old or {}).get("first_seen", seen), "last_seen": seen, "src": src}
        n += 1
    return n


# ---------------------------------------------------------------- 조립
def main() -> int:
    full = "--full" in sys.argv
    stamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="minutes")
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    man = json.loads(MAN.read_text(encoding="utf-8")) if MAN.exists() else {}

    # FF 원장
    led = {f"{e['date']}|{e['title']}": e for e in old.get("events", [])}
    for snap in man.get("ff", []):
        ff_merge(led, snap["rows"], snap["seen"], f"ForexFactory ({snap['seen'][:10]} 스냅샷)")
    try:
        ff_merge(led, json.loads(get(FF_URL)), stamp, "ForexFactory")
        ff_ok = True
    except Exception as x:
        ff_ok = False
        print(f"[consensus] ForexFactory 실패: {x}")

    tv, tv_ok = tv_events(full)
    tvref = {(TV_TITLES[e["title"]], e["date"][:10]): (e.get("referenceDate") or "")[:7] for e in tv if e.get("referenceDate")}

    cons: dict[str, dict[str, dict]] = {s[0]: {} for s in SPEC}
    put = lambda key, ref, **kw: cons[key].setdefault(ref, {}).update({k: v for k, v in kw.items() if v is not None})  # noqa: E731

    # 우선순위 낮은 것부터 채우고 높은 것이 덮는다: TV 예상 < FF 예상 < Investing < 수기
    for e in tv:
        key = TV_TITLES[e["title"]]
        rel = date.fromisoformat(e["date"][:10])
        if rel < START or e.get("forecast") is None:
            continue
        sc = dict((s[0], s[5]) for s in SPEC)[key]
        put(key, ref_of(key, rel, tvref), f=round(e["forecast"] * sc, 4), rel=rel.isoformat(), src="TradingView")
    for e in led.values():
        key = FF_TITLES.get(e["title"])
        v = num(e["forecast"])
        if key and v is not None:
            rel = date.fromisoformat(e["date"][:10])
            put(key, ref_of(key, rel, tvref), f=v, rel=rel.isoformat(), src=e["src"])
    inv_ok = 0
    for key, iid, _, _, _, sc in SPEC:
        rows, ok = inv_rows(iid)
        inv_ok += ok
        seen: dict[str, str] = {}
        for r in rows:
            rel = datetime.fromtimestamp(r["timestamp"] / 1000, timezone.utc).date()
            if rel < START:
                continue
            ref = ref_of(key, rel, tvref)
            if ref in seen and seen[ref] != rel.isoformat():
                print(f"[consensus] ⚠ {key} 기준월 {ref} 가 두 발표({seen[ref]}, {rel})에 걸림 → 나중 것 사용")
            seen[ref] = rel.isoformat()
            a1 = r.get("revised") if r.get("revised") is not None else r.get("actual")
            f = r.get("forecast")
            put(key, ref, f=None if f is None else round(f * sc, 4), a1=None if a1 is None else round(a1 * sc, 4), rel=rel.isoformat(),
                src="Investing" if f is not None else None)
        time.sleep(0.6)
    for it in man.get("items", []):
        assert it.get("ref") and it.get("key") in cons and it.get("src") and it.get("v") is not None, f"수기 예상치에 ref·key·v·src 필요: {it}"
        put(it["key"], it["ref"], f=it["v"], src=it["src"], rel=it.get("release"))

    # 점검: 예상치 없는 칸 정리, 최근 발표 누락 경고
    for key in cons:
        cons[key] = {r: v for r, v in sorted(cons[key].items()) if v.get("f") is not None or v.get("a1") is not None}
    for key in ("nfp", "ur", "icsa", "ppi_mom", "rs_mom", "pce_core_mom"):
        last = max(cons[key]) if cons[key] else None
        if not last or not cons[key][last].get("f"):
            print(f"[consensus] ⚠ {key} 최근 예상치 없음 (최근 기준 {last})")

    out = {"src": "Investing.com 지표 차트(예상·첫 발표치) · TradingView 경제 캘린더(기준월·보조 예상) · ForexFactory 이번 주(보조) · data/manual/consensus_manual.json",
           "updated": stamp, "ok": {"investing": f"{inv_ok}/{len(SPEC)}", "tradingview": tv_ok, "forexfactory": ff_ok},
           "cons": cons, "events": sorted(led.values(), key=lambda e: (e["date"], e["title"]))}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = {k: len(v) for k, v in cons.items()}
    print(f"[consensus] Investing {inv_ok}/{len(SPEC)} · TV {'OK' if tv_ok else '일부 실패'} · FF {'OK' if ff_ok else '실패'} · 항목별 기준월 수 {n}")
    print(f"[consensus] NFP {max(cons['nfp'])}: {cons['nfp'][max(cons['nfp'])]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
