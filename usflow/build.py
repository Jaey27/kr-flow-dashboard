# -*- coding: utf-8 -*-
"""usflow/raw + cache + px → docs/usflow/*.json (화면이 읽는 자료) + usflow/brief.json (주간 코멘트·다른 세션용 요약)

행 형식: 주간 [번호, 매수$K, 매도$K, 부분(1=일부 날짜만 확인), 주간 주가 %]   일간 [번호, 매수$K, 매도$K]
번호 = meta.json 의 list 순서(cache/idx.json 에 덧붙이기만 하므로 지난 달 파일은 바뀌지 않는다)
"""
import bisect, html, json, re, sys
from datetime import date, datetime, timedelta
from pathlib import Path
import meta as M

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "usflow"
def small(nat, v, kind):         # 이보다 작은 결제는 화면 자료에서 뺀다(종합 TOP 50 하한이 주 $1M대라 순위에는 영향 없음)
    return v < (50_000 if nat == "US" else 200_000 if kind == "w" else 100_000)


def jl(p): return json.loads(p.read_text(encoding="utf-8"))


def write(p, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    s = json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    if not p.exists() or p.read_text(encoding="utf-8") != s:
        t = p.with_suffix(".tmp"); t.write_text(s, encoding="utf-8"); t.replace(p); return 1
    return 0


def prev_wd(d: date):       # SEIBro 날짜 → 미국 매매일(직전 평일)
    d -= timedelta(days=1)
    while d.weekday() > 4: d -= timedelta(days=1)
    return d


def alias():
    """ISIN이 바뀐 옛 코드 → 같은 티커의 새 코드(isin_fix.json 에 적은 것만). 두 코드의 매매를 한 종목으로 합친다"""
    fix, m = M.load(M.FIX, {}), M.load(M.MAP, {})
    new = {v["t"]: i for i, v in m.items() if i.endswith(".US") and v.get("x") == "US" and i not in fix}
    return {i: new[t] for i, t in fix.items() if t in new}


def merged(rows, al):
    for a, b in al.items():
        if a in rows:
            o = rows.pop(a); n = rows.get(b)
            rows[b] = [n[0], n[1], n[2] + o[2], n[3] + o[3]] if n else o
    return rows


def periods():
    al = alias()
    days = {f.stem: merged(jl(f)["rows"], al) for f in sorted((M.RAW / "d").glob("*.json"))}
    weeks = {}
    for f in sorted((M.RAW / "w").glob("*.json")):
        j = jl(f); merged(j["rows"], al); rows = {i: [nat, nm, b, s, 0] for i, (nat, nm, b, s) in j["rows"].items() if not small(nat, max(b, s), "w")}
        add = {}
        d = date.fromisoformat(j["s"])
        while d <= date.fromisoformat(j["e"]):
            for i, (nat, nm, b, s) in days.get(str(d), {}).items():
                if i not in j["rows"]:
                    a = add.setdefault(i, [nat, nm, 0, 0, 1]); a[2] += b; a[3] += s
            d += timedelta(days=1)
        rows.update({i: a for i, a in add.items() if not small(a[0], max(a[2], a[3]), "w")})
        weeks[f.stem] = {"s": j["s"], "rows": rows}
    days = {d: {i: r for i, r in rows.items() if not small(r[0], max(r[2], r[3]), "d")} for d, rows in days.items()}
    return weeks, {d: r for d, r in days.items() if r}


def kept():
    w, d = periods()
    u = {}
    for k, v in list(d.items()) + [(k, v["rows"]) for k, v in w.items()]:
        for i, r in v.items():
            if i not in u or k >= u[i][2]: u[i] = (r[0], r[1], k)
    return u


class Px:
    """SEIBro 기간과 맞춘 종가 찾기"""
    def __init__(s, i):
        f = M.PX / f"{i}.json"; j = jl(f) if f.exists() else {"px": []}
        s.p = j["px"]; s.d = [a for a, _ in s.p]; s.cur = j.get("cur")

    def at(s, d, slack=6):
        k = bisect.bisect_right(s.d, str(d)) - 1
        return s.p[k][1] if k >= 0 and (date.fromisoformat(str(d)) - date.fromisoformat(s.d[k])).days <= slack else None

    def around(s, d, n=5):
        k = bisect.bisect_right(s.d, str(d)) - 1
        v = [c for _, c in s.p[max(0, k - n):k + n + 1]] if k >= 0 else []
        return sum(v) / len(v) if v else None


def pct(a, b): return round((a / b - 1) * 100, 1) if a and b else None


def shares_at(q, d):
    """발행주식수(분기·연간 보고 시점 사이는 같은 비율로 늘었다고 보고 채움) → (주식수, 앞뒤 보고값 차이 배수)"""
    k = bisect.bisect_right([a for a, _ in q], str(d))
    if k == 0: return q[0][1], 1
    if k == len(q): return q[-1][1], 1
    (a, x), (b, y) = [(a, max(1, v)) for a, v in q[k - 1:k + 1]]
    t = (date.fromisoformat(str(d)) - date.fromisoformat(a)).days / (date.fromisoformat(b) - date.fromisoformat(a)).days
    return x ** (1 - t) * y ** t, max(x, y) / max(1, min(x, y))


def cap_then(cap, p, q, d):
    """첫 매수 시점 시총($M) = 현재 시총 × 주가 비율 × 주식수 비율. 표시 1 = 주식수 자료 없음(변화 없다고 가정)·증자 1.5배 초과라 오차 큼"""
    a = p.at(d) or next((c for x, c in p.p if 0 <= (date.fromisoformat(x) - d).days <= 10), None)
    if not (cap and a and p.p): return None, 0
    r, gap = (1, 2) if not q else (lambda z: (z[0] / q[-1][1], z[1]))(shares_at(q, d))
    if gap > 5: return None, 0                   # 그사이 주식수가 5배 넘게 바뀌면 추정이 무의미 → 미확인
    return float(f"{cap * a / p.p[-1][1] * r:.3g}"), int(gap > 1.5)


class Ledger:
    """한 종목의 매수·매도를 미국 매매일 종가로 쌓은 장부(달러). 일간에 안 잡힌 금액(주간 − 일간)은 그 주 평균 종가.
    25년 1월 이후 산 물량보다 많이 판 금액은 그전 보유분으로 보고 손익에서 뺀다."""
    def __init__(s, p, usd): s.p, s.usd, s.ev, s.wk, s.dy = p, usd, [], {}, {}

    def price(s, d):
        c = s.p.at(d); return c / s.usd(s.p.cur, d) if c and s.usd(s.p.cur, d) else None

    def week(s, k, days, buy, sell):       # days = [(미국 매매일, 매수, 매도)]
        px = {d: s.price(d) for d in (date.fromisoformat(k) - timedelta(days=x) for x in (7, 4, 3, 2, 1))}
        v = [c for c in px.values() if c]; avg = sum(v) / len(v) if v else None
        ev = [(d, b, x, px.get(d) or s.price(d) or avg) for d, b, x in days]
        rb, rs = max(0, buy - sum(e[1] for e in ev)), max(0, sell - sum(e[2] for e in ev))
        if rb + rs > 0: ev.append((date.fromisoformat(k) - timedelta(days=1), rb, rs, avg))
        ev = sorted((e for e in ev if e[3]), key=lambda e: e[0]); s.ev += ev; s.dy[k] = [[round(b / 1e3), round(x / 1e3), sig(c), sig(c)] for _d, b, x, c in ev if b + x >= 500]
        bq, sq = sum(e[1] / e[3] for e in ev), sum(e[2] / e[3] for e in ev)
        s.wk[k] = [round(buy / 1e3), round(sell / 1e3), sig(sum(e[1] for e in ev) / bq) if bq else None, sig(sum(e[2] for e in ev) / sq) if sq else None]

    def rough(s, starts):
        """한 주를 합쳐 계산하면 손익이 어긋나는 종목인가(주중에 판 뒤 다시 산 순서가 중요한 경우) → 그런 종목만 화면에 매일 기록을 준다"""
        def run(rows):
            q = cash = last = 0
            for b, x, bp, sp in rows:
                q += b / bp if bp else 0; z = min(x / sp, q) if sp else 0; q -= z; cash += b - z * (sp or 0); last = sp or bp or last
            return (q * last - cash) / 1e3
        for a in starts:
            w, d = run([v for k, v in s.wk.items() if k >= a]), run([x for k, v in s.dy.items() if k >= a for x in v])
            if abs(w - d) > max(0.1, abs(d) * 0.005): return True
        return False

    def pnl(s, end, marks):
        """이동평균법 → (실현, 평가, [marks 날짜 이후 손익], 산 금액으로 가중한 평균 매수단가). 그날 매수를 먼저 더하고 매도를 뺀다."""
        q = cost = real = bq = bs = 0; snap = {}; todo = sorted(marks)
        for d, b, x, c in sorted(s.ev, key=lambda e: e[0]):
            while todo and d > todo[0]: snap[todo.pop(0)] = (q, cost, real)
            q += b / c; cost += b; bq += b / c; bs += b; z = min(x / c, q)
            if z: a = cost / q; real += z * (c - a); q -= z; cost -= z * a
            if q * c < 1000: q = cost = 0         # 천 달러도 안 남으면 전량 매도로 본다
        for m in todo: snap[m] = (q, cost, real)
        out = []
        for m in marks:
            n, k, r = snap[m]; c = s.price(m) if n else 0
            out.append(None if c is None else real + q * end - cost - (r + n * c - k))
        return real, q * end - cost, out, bs / bq if bq else None


def sig(v): return float(f"{v:.5g}")


def runs(ws, allw):
    pos = {w: k for k, w in enumerate(allw)}; out = []
    for w in ws:
        if out and pos[w] == pos[out[-1][1]] + 1: out[-1][1] = w
        else: out.append([w, w])
    return out


def main():
    weeks, days = periods(); u = kept(); m = jl(M.MAP); cp = jl(M.CAPS); fx = jl(M.CACHE / "fx.json")
    fxl = {k: v[-1][1] for k, v in fx.items()} | {"USD": 1}
    krw = dict(fx["KRW"]); kd = sorted(krw)
    def krw_at(d): return krw[kd[max(0, bisect.bisect_right(kd, str(d)) - 1)]]
    idx = jl(M.CACHE / "idx.json") if (M.CACHE / "idx.json").exists() else []
    seen = set(idx); idx += [i for i in sorted(u) if i not in seen]; M.save(M.CACHE / "idx.json", idx)
    no = {i: k for k, i in enumerate(idx)}
    capx = {"US": ("NASDAQ", "NYSE", "AMEX"), "HK": ("HONG_KONG",), "JP": ("TOKYO",), "CN": ("SHANGHAI", "SHENZHEN")}
    hk = {k.lstrip("0"): v for k, v in cp["ex"]["HONG_KONG"].items()}
    st = {}
    for i, (nat, nm, _l) in u.items():
        g = m.get(i, {"t": "", "k": "", "n": ""}); t = g["t"]
        c = None
        for ex in capx.get(nat, ()):
            c = c or (hk.get(t) if ex == "HONG_KONG" else cp["ex"][ex].get(t) or cp["ex"][ex].get(t.replace("/", ".")) or cp["ex"][ex].get(t.replace("/", " ")))
        cap = round(c[2] / fxl[c[3]] / 1000) if c and c[2] and c[3] in fxl else None      # $M
        st[i] = {"t": t, "kr": c[0] if c else "", "en": (g["n"] or nm).title() if g["n"] else re.sub(r"\s+(SPLR|MRGR)\b.*$", "", html.unescape(nm)), "nat": nat, "ind": c[1] if c else "", "cap": cap,
                 "etf": int(M.is_etf(nm, g)), "sym": M.ysym(t, g.get("x", ""), nat)}
    px = {i: Px(i) for i in u}
    fxd = {k: ([a for a, _ in v], [b for _, b in v]) for k, v in fx.items()}
    def usd(cur, d):
        if cur in (None, "USD"): return 1
        if cur not in fxd: return None
        a, b = fxd[cur]; return b[max(0, bisect.bisect_right(a, str(d)) - 1)]
    shr = jl(M.SHR) if M.SHR.exists() else {}
    wk = sorted(weeks)
    # ── 순위(ETF 제외 순매수 TOP 50) → 편입 주
    inc = {"US": {}, "ALL": {}}; rank = {"US": {}, "ALL": {}}
    for e in wk:
        for sc in inc:
            r = [(v[2] - v[3], i) for i, v in weeks[e]["rows"].items() if not st[i]["etf"] and v[2] > v[3] and (sc == "ALL" or v[0] == "US")]
            for k, (_n, i) in enumerate(sorted(r, reverse=True)[:50], 1):
                inc[sc].setdefault(i, []).append(e); rank[sc][(i, e)] = k
    # ── 주간·일간 파일
    chg, byy, bym = 0, {}, {}
    for e in wk:
        W = weeks[e]; a, b = date.fromisoformat(e) - timedelta(days=1), date.fromisoformat(e) - timedelta(days=8)
        rows = [[no[i], round(v[2] / 1e3), round(v[3] / 1e3), v[4], pct(px[i].at(a), px[i].at(b))] for i, v in W["rows"].items()]
        rows.sort(key=lambda r: (r[2] - r[1], r[0]))
        byy.setdefault(e[:7], {})[e] = {"s": W["s"], "fx": round(krw_at(e), 1), "r": rows}
    for d, rows in days.items():
        r = sorted(([no[i], round(v[2] / 1e3), round(v[3] / 1e3)] for i, v in rows.items()), key=lambda r: (r[2] - r[1], r[0]))
        bym.setdefault(d[:7], {})[d] = {"us": str(prev_wd(date.fromisoformat(d))), "fx": round(krw_at(d), 1), "r": r}
    for y, o in byy.items(): chg += write(OUT / "w" / f"{y}.json", o)
    for y, o in bym.items(): chg += write(OUT / "d" / f"{y}.json", o)
    # ── 누적·수익률 (옛 엑셀 '대시보드' 시트)
    cum = {"US": [], "ALL": []}
    tot, won = {}, {}
    for e in wk:
        for i, v in weeks[e]["rows"].items(): tot[i] = tot.get(i, 0) + v[2] - v[3]; won[i] = won.get(i, 0) + (v[2] - v[3]) * krw_at(e)
    pos = {w: k for k, w in enumerate(wk)}
    dw = {}
    for d, rows in days.items():
        x = date.fromisoformat(d); e = str(x + timedelta(days=4 - x.weekday()))
        for i, v in rows.items(): dw.setdefault((i, e), []).append((prev_wd(x), v[2], v[3]))
    led, full = {}, {}
    for i in set(inc["US"]) | set(inc["ALL"]):
        L = led[i] = Ledger(px[i], usd)
        for e in wk:
            v = weeks[e]["rows"].get(i)
            if v: L.week(e, dw.get((i, e), []), v[2], v[3])
    cwk = {}                         # 기간 슬라이드용: 분기 파일(지난 분기는 바뀌지 않음) {주 번호들, 종목별 [주, 매수, 매도, 매수단가, 매도단가], 주말 종가}
    qs = [w for k, w in enumerate(wk) if k == 0 or w[5:7] in ("01", "04", "07", "10") and wk[k - 1][5:7] != w[5:7]]
    for i, L in led.items():
        fine = L.rough(qs)
        for e in wk:
            o = cwk.setdefault(f"{e[:4]}-{(int(e[5:7]) + 2) // 3}", {"k": [pos[w] for w in wk if w[:4] == e[:4] and (int(w[5:7]) + 2) // 3 == (int(e[5:7]) + 2) // 3], "f": {}, "p": {}})
            if e in L.wk: o["f"].setdefault(no[i], []).extend([pos[e], *x] for x in (L.dy[e] if fine and L.dy[e] else [L.wk[e]]))
            c = L.price(date.fromisoformat(e) - timedelta(days=1)); o["p"].setdefault(no[i], []).append(sig(c) if c else None)
    for k, o in cwk.items(): chg += write(OUT / "c" / f"{k}.json", o)
    for sc in cum:
        for i, ws in inc[sc].items():
            p = px[i]; cur = p.p[-1] if p.p else None
            live = cur and (date.today() - date.fromisoformat(cur[0])).days <= 12
            last = date.fromisoformat(cur[0]) if cur else None; L = led[i]
            end = L.price(last) if live else None
            y, m1 = (date(last.year - 1, 12, 31), last - timedelta(days=30)) if live else (None, None)
            g, h, (gy, gm), av = L.pnl(end, [y, m1]) if end else (None, None, (None, None), None)
            k = lambda v: None if v is None else round(v / 1e6, 1)          # noqa: E731
            # [번호, 편입 주, 누적 순매수 $K, 평균 매수단가 $, 현재가 $, 수익률, YTD 주가, 1M 주가, 누적 순매수 억원, 수익금 $M(실현+평가), YTD 수익금, 1M 수익금, 그중 실현]
            cum[sc].append([no[i], [pos[w] for w in ws], round(tot[i] / 1e3), av and sig(av), end and sig(end), pct(end, av), pct(cur[1], p.at(y)) if live else None, pct(cur[1], p.at(m1)) if live else None,
                            round(won[i] / 1e8), None if g is None else k(g + h), k(gy), k(gm), k(g)])
        cum[sc].sort(key=lambda r: -r[2])
    chg += write(OUT / "cum.json", cum)
    # ── 종목별 파일
    sw, sd = {}, {}
    for e in wk:
        for i, v in weeks[e]["rows"].items():
            sw.setdefault(i, []).append([e, round(v[2] / 1e3), round(v[3] / 1e3), rank["US"].get((i, e), 0), rank["ALL"].get((i, e), 0), v[4]])
    for d in sorted(days):
        us = str(prev_wd(date.fromisoformat(d)))
        for i, v in days[d].items(): sd.setdefault(i, []).append([us, round(v[2] / 1e3), round(v[3] / 1e3)])
    # 지난달까지는 s/종목.json(한 달에 한 번만 바뀜), 이번 달은 now.json 한 파일 → 매일 올리는 양을 작게 유지
    last_d = max(days); cut = last_d[:7] + "-01"; now = {}
    for i in u:
        full = (px[i].p, sw.get(i, []), sd.get(i, []))
        a, b = [[r for r in z if r[0] < cut] for z in full], [[r for r in z if r[0] >= cut] for z in full]
        chg += write(OUT / "s" / f"{i}.json", {"cur": px[i].cur, "px": a[0], "w": a[1], "d": a[2]})
        if any(b): now[i] = b
    chg += write(OUT / "now.json", now)
    weeks_done = [w for w in wk if w <= last_d]
    first = {}                       # 첫 매수 시점 = 순매수 TOP 50에 처음 든 주(없으면 자료에 처음 순매수로 잡힌 날)
    for sc in inc:
        for i, ws in inc[sc].items(): first[i] = min(first.get(i, "9"), str(date.fromisoformat(ws[0]) - timedelta(days=1)))
    for d in sorted(days):
        for i, v in days[d].items():
            if i not in first and v[2] > v[3]: first[i] = str(prev_wd(date.fromisoformat(d)))
    c0 = {i: [*cap_then(s["cap"], px[i], shr.get(i, {}).get("q"), date.fromisoformat(first[i])), first[i]] for i, s in st.items() if i in first and not s["etf"]}
    lst = [[i, s["t"], s["kr"], s["en"], s["nat"], s["ind"], s["cap"], s["etf"], s["sym"], *c0.get(i, [None, 0, ""])] if (s := st.get(i)) else [i, "", "", "", "", "", None, 1, "", None, 0, ""] for i in idx]
    chg += write(OUT / "meta.json", {"built": datetime.now().isoformat(timespec="minutes"), "last": last_d, "lastUS": str(prev_wd(date.fromisoformat(last_d))),
                                     "capAsof": cp["asof"][:10], "weeks": wk, "weekS": [weeks[w]["s"] for w in wk], "days": sorted(days),
                                     "open": [w for w in wk if w not in weeks_done], "fx": round(krw_at(last_d), 1), "fxw": [round(krw_at(w), 1) for w in wk], "list": lst})
    notes = HERE / "notes.json"
    chg += write(OUT / "notes.json", jl(notes) if notes.exists() else {})
    brief(weeks, weeks_done, st, px, inc, rank, tot, krw_at, days)
    print(f"[화면 자료] 주 {len(wk)} · 일 {len(days)} · 종목 {len(u)}(ETF {sum(s['etf'] for s in st.values())}) · 바뀐 파일 {chg} · 최신 {last_d}")
    bad = [i for i in u if not st[i]["t"]]
    print(f"[미확인] 티커 없음 {len(bad)} · 미국 개별 종목 시총 없음 {sum(1 for s in st.values() if s['nat']=='US' and not s['etf'] and not s['cap'])}")
    if len(weeks_done) < 1 or not st: raise RuntimeError("자료 없음")


def brief(weeks, done, st, px, inc, rank, tot, krw_at, days):
    """가장 최근에 끝난 주의 요약 → 주간 코멘트 루틴과 다른 세션이 읽는다."""
    e = done[-1]; prevs = [done[-1 - k] for k in range(1, 5) if len(done) > k]
    wd = [d for d in sorted(days) if weeks[e]["s"] <= d <= e]
    def row(i, v):
        dn = {str(prev_wd(date.fromisoformat(d))): round((days[d][i][2] - days[d][i][3]) / 1e6, 2) for d in wd if i in days[d]}      # 미국 매매일별 순매수
        db = {str(prev_wd(date.fromisoformat(d))): days[d][i][2] for d in wd if i in days[d]}; pk = max(db, key=db.get) if db else None
        s, p = st[i], px[i]; a = date.fromisoformat(e) - timedelta(days=1)
        ws = [w for w in inc["ALL"].get(i, []) if w <= e]
        return {"isin": i, "ticker": s["t"], "name": s["kr"] or s["en"], "en": s["en"], "nat": s["nat"], "industry": s["ind"], "cap_usd_m": s["cap"],
                "net_usd_m": round((v[2] - v[3]) / 1e6, 2), "daily_net_usd_m": dn, "day_peak": pk, "day_peak_pct": round(min(1, db[pk] / v[2]) * 100) if pk and v[2] else None, "buy_usd_m": round(v[2] / 1e6, 2), "sell_usd_m": round(v[3] / 1e6, 2), "partial": v[4],
                "sell_over_buy_pct": round(v[3] / v[2] * 100, 1) if v[2] else None, "net_over_cap_pct": round((v[2] - v[3]) / 1e6 / s["cap"] * 100, 3) if s["cap"] else None,
                "prev_net_usd_m": [round((weeks[w]["rows"][i][2] - weeks[w]["rows"][i][3]) / 1e6, 2) if i in weeks[w]["rows"] else None for w in prevs],
                "first_week_in_top50": ws[0] if ws else None, "weeks_in_top50": len(ws), "px_week_pct": pct(p.at(a), p.at(a - timedelta(days=7))),
                "px_4w_pct": pct(p.at(a), p.at(a - timedelta(days=28))), "rank_us": rank["US"].get((i, e)), "rank_all": rank["ALL"].get((i, e))}
    R = [row(i, v) for i, v in weeks[e]["rows"].items() if not st[i]["etf"]]
    ind = {}
    for r in R:
        x = ind.setdefault(r["industry"] or "미분류", [0, 0, 0]); x[0] += r["net_usd_m"]; x[1] += r["buy_usd_m"]; x[2] += 1
    M.save(HERE / "brief.json", {
        "week_end": e, "week_start": weeks[e]["s"], "note": "SEIBro 월~금 결제일 = 미국 매매일 직전 금~목. ETF 제외. 단위 백만달러. partial=1 은 일부 날짜만 확인된 값",
        "usdkrw": krw_at(e), "net_top50": sorted((r for r in R if r["net_usd_m"] > 0), key=lambda r: -r["net_usd_m"])[:50],
        "net_sell_top20": sorted((r for r in R if r["net_usd_m"] < 0), key=lambda r: r["net_usd_m"])[:20],
        "one_sided": sorted((r for r in R if r["net_usd_m"] >= 1 and (r["sell_over_buy_pct"] or 0) < 5), key=lambda r: -r["net_usd_m"])[:25],
        "first_time": sorted((r for r in R if r["first_week_in_top50"] == e), key=lambda r: -r["net_usd_m"])[:25],
        "cap_1_10b": sorted((r for r in R if r["cap_usd_m"] and 1000 <= r["cap_usd_m"] <= 10000 and r["net_usd_m"] > 0), key=lambda r: -r["net_usd_m"])[:25],
        "industry_net": [[k, round(a, 1), round(b, 1), n] for k, (a, b, n) in sorted(ind.items(), key=lambda t: -t[1][0])]})


if __name__ == "__main__":
    sys.exit(main())
