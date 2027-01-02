# -*- coding: utf-8 -*-
"""종목 정보 붙이기: ISIN → 티커·종류(OpenFIGI) · 한글명·업종·시총(네이버 해외주식) · 환율·주가(Yahoo).

    python -X utf8 usflow/meta.py            # 새 ISIN 티커 + 시총 목록 + 주가(최근 목록에 나온 종목은 매번, 나머지는 7일 지난 것)
"""
import json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import httpx

HERE = Path(__file__).resolve().parent
RAW, CACHE, PX = HERE / "raw", HERE / "cache", HERE / "px"
MAP = CACHE / "isin_map.json"
CAPS = CACHE / "caps.json"
SHR = CACHE / "shares.json"
FIX = CACHE / "isin_fix.json"
H = {"User-Agent": "Mozilla/5.0"}
ETF_WORDS = ("ETF", "ETN", "PROSHARES", "DIREXION", "ISHARES", "SPDR", "VANGUARD", "GRANITESHARES", "GRNTSHR", "T-REX", "DEFIANCE", "MICROSECTORS",
             "VOLATILITY SHARES", "YIELDMAX", "ROUNDHILL", "GLOBAL X", "TRADR", "LEVERAGE SHARES", "REX SHARES", "KODEX", "CSOP", "INVESTMENT MANAGERS SERIES", "T2X", "2X", "3X")
ETF_TYPES = ("ETP", "Mutual Fund", "Open-End Fund", "Closed-End Fund", "Unit Investment Trust", "Fund of Funds")
EXCH = {"US": ["US"], "HK": ["HK"], "JP": ["JP", "JT"], "CN": ["CH", "CG", "CS"], "VN": ["VN", "VM", "VH"]}


def load(p, d):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else d


def save(p, o):
    t = p.with_suffix(".tmp"); t.write_text(json.dumps(o, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); t.replace(p)


def universe():
    """ISIN → (국가, 이름, 마지막 등장일)"""
    u = {}
    for k in "wd":
        for f in sorted((RAW / k).glob("*.json")):
            for i, (nat, nm, _b, _s) in json.loads(f.read_text(encoding="utf-8"))["rows"].items():
                if i not in u or f.stem >= u[i][2]:
                    u[i] = (nat, nm, f.stem)
    return u


def figi(u):
    m = load(MAP, {}); again = (date.today() - timedelta(days=14)).isoformat()
    def qid(i):          # 병합·분할로 번호가 바뀐 종목은 이름 끝에 새 ISIN이 붙어 옴(SPLR … US123…) → 그 번호로 한 번 더 찾음
        new = re.findall(r"\b([A-Z]{2}[A-Z0-9]{9}\d)\b", u[i][1]) if i in m else []
        return new[-1] if new else i.split(".")[0]
    todo = [i for i in u if i not in m or (not m[i]["t"] and (m[i].get("miss", "") < again or ("alt" not in m[i] and qid(i) != i.split(".")[0])))]
    print(f"[티커] 새 ISIN {len(todo)}개")
    for k in range(0, len(todo), 10):
        part = todo[k:k + 10]
        for _ in range(5):
            r = YC.post("https://api.openfigi.com/v3/mapping", json=[{"idType": "ID_ISIN", "idValue": qid(i)} for i in part], timeout=40)
            if r.status_code == 429:
                time.sleep(float(r.headers.get("ratelimit-reset", 10)) + 1); continue
            break
        r.raise_for_status()
        for i, j in zip(part, r.json()):
            alt = i in m
            d = j.get("data") or []
            pick = None
            for ex in EXCH.get(u[i][0], []) + ["US"]:
                pick = next((x for x in d if x.get("exchCode") == ex), None)
                if pick: break
            pick = pick or (d[0] if d else None)
            m[i] = {"t": pick["ticker"], "x": pick["exchCode"], "k": pick["securityType"], "n": pick["name"]} if pick else {"t": "", "x": "", "k": "", "n": "", "miss": str(date.today()), **({"alt": 1} if alt else {})}
        if k % 200 == 0:
            save(MAP, m); print(f"  {k+len(part)}/{len(todo)}", flush=True)
        if int(r.headers.get("ratelimit-remaining", 5)) <= 1:
            time.sleep(float(r.headers.get("ratelimit-reset", 10)) + 1)
    for i, t in load(FIX, {}).items():           # 회사 이전·병합으로 ISIN이 바뀐 옛 코드 → 지금 티커로 연결(이름을 눈으로 확인한 것만)
        if i in u: m[i] = {"t": t, "x": "US", "k": "Common Stock", "n": u[i][1]}
    save(MAP, m)
    return m


def is_etf(name, info):
    up = (name + " " + info.get("n", "")).upper()
    return info.get("k") in ETF_TYPES or any(re.search(r"\b" + re.escape(w), up) for w in ETF_WORDS)


def caps():
    """네이버 해외주식 시총 목록(거래소별 100개씩). marketValue 단위 = 현지통화 천."""
    jobs = []
    for ex in ("NASDAQ", "NYSE", "AMEX", "HONG_KONG", "TOKYO", "SHANGHAI", "SHENZHEN"):
        j = page(ex, 1); jobs += [(ex, p) for p in range(2, -(-j["totalCount"] // 100) + 1)]
        out = CAPTMP.setdefault(ex, {}); put(out, j)
    with ThreadPoolExecutor(3) as tp:
        for (ex, _p), j in zip(jobs, tp.map(lambda a: page(*a), jobs)):
            put(CAPTMP[ex], j)
    tot = {k: len(v) for k, v in CAPTMP.items()}
    print("[시총]", tot)
    if tot["NASDAQ"] < 3000 or tot["NYSE"] < 2000:
        raise RuntimeError(f"시총 목록이 너무 짧음 {tot}")
    save(CAPS, {"asof": datetime.now().isoformat(timespec="minutes"), "ex": CAPTMP})


CAPTMP = {}


def page(ex, p):
    for i in range(4):
        try:
            r = YC.get(f"https://api.stock.naver.com/stock/exchange/{ex}/marketValue", params={"page": p, "pageSize": 100}, headers=H, timeout=30)
            r.raise_for_status(); time.sleep(0.15); return r.json()
        except Exception:
            if i == 3: raise
            time.sleep(3 * (i + 1))


def put(out, j):
    for s in j["stocks"]:
        mv = (s.get("marketValue") or "").replace(",", "")
        out[s["symbolCode"]] = [s["stockName"], (s.get("industryCodeType") or {}).get("industryGroupKor") or "", int(float(mv)) if mv[:1].isdigit() else 0, (s.get("currencyType") or {}).get("code", "")]


def ysym(t, x, nat):
    if not t: return ""
    if nat == "HK": return t.zfill(4) + ".HK"
    if nat == "JP": return t + ".T"
    if nat == "CN": return t + (".SS" if t[0] in "69" else ".SZ")
    return t.replace("/", "-")


YC = httpx.Client(headers=H, timeout=30)      # 연결 재사용(매번 새로 열면 종목당 2초 이상)


def yahoo(sym, start="2024-12-01"):
    p1 = int(datetime.fromisoformat(start).replace(tzinfo=timezone.utc).timestamp())
    for i in range(3):
        try:
            r = YC.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}", params={"period1": p1, "period2": int(time.time()), "interval": "1d"})
            if r.status_code == 404: return None
            r.raise_for_status()
            x = r.json()["chart"]["result"][0]
            off = x["meta"].get("gmtoffset", 0); cl = (x["indicators"]["quote"][0] or {}).get("close") or []
            px = {}
            for t, c in zip(x.get("timestamp") or [], cl):
                if c is not None: px[datetime.fromtimestamp(t + off, tz=timezone.utc).date().isoformat()] = float(f"{c:.5g}")
            return {"sym": sym, "cur": x["meta"].get("currency"), "ln": x["meta"].get("longName") or "", "px": sorted(px.items())}
        except Exception as e:  # noqa: BLE001
            if i == 2: return {"err": repr(e)[:120]}
            time.sleep(4 * (i + 1))


def shares(u, m):
    """분기·연간 발행주식수(Yahoo, 분할 반영). 첫 매수 시점 시총 추정용. 45일마다 새로 받음"""
    s = load(SHR, {}); fixed = load(FIX, {}); again = (date.today() - timedelta(days=45)).isoformat()
    todo = [(i, y) for i, (nat, nm, last) in u.items() if not is_etf(nm, m[i]) and (y := ysym(m[i]["t"], m[i]["x"], nat)) and (s.get(i, {}).get("at", "") < again or i in fixed and s[i].get("y") != y)]
    print(f"[주식수] {len(todo)}종목", flush=True)

    def one(a):
        i, y = a; time.sleep(0.2)
        try:
            r = YC.get(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{y}",
                       params={"symbol": y, "type": "quarterlyOrdinarySharesNumber,annualOrdinarySharesNumber", "period1": 1672531200, "period2": int(time.time())})
            if r.status_code == 404: return i, {}
            r.raise_for_status(); o = {}
            for x in r.json()["timeseries"]["result"] or []:
                for v in x.get(x["meta"]["type"][0]) or []:
                    if v: o[v["asOfDate"]] = round(v["reportedValue"]["raw"])
            return i, o
        except Exception as e:  # noqa: BLE001
            return i, repr(e)[:80]
    bad = 0
    with ThreadPoolExecutor(4) as tp:
        for n, (i, o) in enumerate(tp.map(one, todo), 1):
            if isinstance(o, dict): s[i] = {"at": str(date.today()), "y": dict(todo)[i], "q": sorted(o.items())}
            else: bad += 1
            if n % 300 == 0: print(f"  {n}/{len(todo)} 오류 {bad}", flush=True); save(SHR, s)
    save(SHR, s); print(f"[주식수 끝] 있음 {sum(1 for v in s.values() if v['q'])} · 없음 {sum(1 for v in s.values() if not v['q'])} · 오류 {bad}")


def prices(u, m, every=False):
    recent = (date.today() - timedelta(days=12)).isoformat()
    old = time.time() - 7 * 86400
    todo = []; fixed = load(FIX, {})
    for i, (nat, nm, last) in u.items():
        s = ysym(m[i]["t"], m[i]["x"], nat)
        f = PX / f"{i}.json"
        if i in fixed and f.exists() and load(f, {}).get("sym") != s: todo.append((i, s, f)); continue      # 티커 연결이 바뀐 종목
        if f.exists() and f.stat().st_mtime > time.time() - 3 * 3600 and not every: continue      # 3시간 안에 받은 것은 그대로
        if s and (every or last >= recent or not f.exists() or f.stat().st_mtime < old):
            todo.append((i, s, f))
    print(f"[주가] {len(todo)}종목")

    def one(a):
        i, s, f = a
        r = yahoo(s); time.sleep(0.25)
        if r and "px" in r and r["px"]: save(f, r); return "ok"
        if not f.exists() and r is None: save(f, {"sym": s, "cur": None, "ln": "", "px": []})
        return "없음" if r is None or "px" in (r or {}) else "오류"
    res = {}
    with ThreadPoolExecutor(4) as tp:
        for n, r in enumerate(tp.map(one, todo), 1):
            res[r] = res.get(r, 0) + 1
            if n % 200 == 0: print(f"  {n}/{len(todo)} {res}", flush=True)
    print("[주가 끝]", res)
    fx = {c: yahoo(s) for c, s in {"KRW": "KRW=X", "HKD": "HKD=X", "JPY": "JPY=X", "CNY": "CNY=X"}.items()}
    if all(v and v.get("px") for v in fx.values()):
        save(CACHE / "fx.json", {k: v["px"] for k, v in fx.items()})
    else:
        print("[환율] 실패 → 직전 값 유지")
    if todo and res.get("오류", 0) > len(todo) * 0.3:
        raise RuntimeError(f"주가 오류가 많음 {res}")


if __name__ == "__main__":
    import build; u = build.kept(); m = figi(u)
    if "--no-caps" not in sys.argv: caps()
    if "--no-px" not in sys.argv: prices(u, m)
    shares(u, m)
