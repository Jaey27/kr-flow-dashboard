# -*- coding: utf-8 -*-
"""SEIBro 해외주식 종목별 결제 TOP50 수집 (공개 조회, 로그인 없음).

    python -X utf8 usflow/collect.py                 # 최근 것만(기본: 최근 10일·3주 다시 받기 + 빠진 날 채우기)
    python -X utf8 usflow/collect.py --since 2025-01-01 --workers 2   # 처음 한 번 전체

- 정렬 3가지(매수 1 · 매도 2 · 순매수 4) × 국가(US·HK·JP·CN, 주간은 ALL 추가). 한 번에 50종목이 공개 한도.
- 주간 = SEIBro 날짜 월~금 (미국 매매일로는 직전 금 ~ 목). 옛 SEIBRO TRACKER 엑셀과 같은 기준.
- 저장: usflow/raw/{w,d}/날짜.json = {"rows": {"ISIN.국가": [국가, 이름, 매수, 매도]}, "cut": {"US4": 50위 값}, "n": {...}}  (단위 USD)
"""
import argparse, html, json, re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
import httpx

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
B = "https://seibro.or.kr"
URL = B + "/websquare/engine/proworks/callServletService.jsp"
PAGE = B + "/websquare/control.jsp?w2xPath=/IPORTAL/user/ovsSec/BIP_CNTS10013V.xml&menuNo=921"
RE = re.compile(r'<NATION_NM value="([^"]*)"/><ISIN value="([^"]*)"/><KOR_SECN_NM value="([^"]*)"/><SUM_FRSEC_BUY_AMT value="([^"]*)"/>'
                r'<SUM_FRSEC_SELL_AMT value="([^"]*)"/><SUM_FRSEC_TOT_AMT value="[^"]*"/><SUM_FRSEC_NET_BUY_AMT value="([^"]*)"')
NAT = {"미국": "US", "홍콩": "HK", "일본": "JP", "중국": "CN", "베트남": "VN", "유로시장": "EU", "영국": "UK", "독일": "DE", "프랑스": "FR", "캐나다": "CA", "호주": "AU", "대만": "TW", "싱가포르": "SG", "네덜란드": "NL", "스위스": "CH", "인도네시아": "ID"}
SORTS = ("1", "2", "4")
_loc = threading.local()


def cli():
    if not hasattr(_loc, "c"):
        _loc.c = httpx.Client(headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126", "Referer": PAGE}, timeout=60)
        _loc.c.get(PAGE)
    return _loc.c


def query(s: date, e: date, sort: str, co: str):
    x = ('<reqParam action="getImptFrcurStkSetlAmtList" task="ksd.safe.bip.cnts.OvsSec.process.OvsSecIsinPTask"><MENU_NO value="921"/>'
         '<CMM_BTN_ABBR_NM value="total_search,openall,print,hwp,word,pdf,seach,"/><W2XPATH value="/IPORTAL/user/ovsSec/BIP_CNTS10013V.xml"/>'
         f'<PG_START value="1"/><PG_END value="50"/><START_DT value="{s:%Y%m%d}"/><END_DT value="{e:%Y%m%d}"/><S_TYPE value="2"/>'
         f'<S_COUNTRY value="{co}"/><D_TYPE value="{sort}"/></reqParam>')
    for i in range(4):
        try:
            r = cli().post(URL, content=x.encode(), headers={"Content-Type": 'application/xml; charset="UTF-8"'})
            r.raise_for_status()
            if "<vector" not in r.text:
                raise RuntimeError("응답 형식이 다름: " + r.text[:120])
            time.sleep(0.3)
            return RE.findall(r.text)
        except Exception:
            if i == 3:
                raise
            time.sleep(4 * (i + 1))
            _loc.__dict__.pop("c", None)


def grab(kind: str, s: date, e: date) -> int:
    rows, cut, n = {}, {}, {}
    for co in (("US", "HK", "JP", "CN", "ALL") if kind == "w" else ("US", "HK", "JP", "CN")):
        for so in SORTS:
            got = query(s, e, so, co)
            n[co + so] = len(got)
            for nat, isin, nm, b, sl, net in got:
                b, sl, net = int(b or 0), int(sl or 0), int(net or 0)
                if abs(b - sl - net) > 2:            # SEIBro 반올림 1달러 차이 허용
                    raise RuntimeError(f"매수-매도≠순매수 {isin} {s} {b} {sl} {net}")
                nc = NAT.get(nat, "ZZ")
                key = f"{isin.split()[0][:12]}.{nc}"      # 같은 ISIN 이 여러 시장에서 거래된다(SPY 미국·일본, GLD 미국·홍콩)
                old = rows.get(key)
                if old and (abs(old[2] - b) > 2 or abs(old[3] - sl) > 2):
                    raise RuntimeError(f"정렬마다 값이 다름 {key} {s}: {old} vs {b},{sl}")
                rows[key] = [nc, html.unescape(nm).strip(), b, sl]
            if len(got) == 50:
                b, sl, net = (int(v or 0) for v in got[-1][3:6])
                cut[co + so] = {"1": b, "2": sl, "4": net}[so]
    f = RAW / kind / f"{e}.json"
    if rows or (date.today() - e).days > 3:      # 아직 안 올라온 날은 저장하지 않는다
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps({"s": str(s), "e": str(e), "fetched": datetime.now().isoformat(timespec="minutes"), "cut": cut, "n": n, "rows": rows},
                                  ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        tmp.replace(f)
    return len(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=None)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--kind", default="wd")
    a = ap.parse_args()
    today = date.today()
    since = date.fromisoformat(a.since or "2025-01-01")
    jobs = []
    fri = today - timedelta(days=(today.weekday() - 4) % 7)          # 가장 최근 금요일
    cur = fri + timedelta(days=7) if today.weekday() < 5 else None    # 진행 중인 주
    if "w" in a.kind:
        for e in ([cur] if cur else []) + [fri - timedelta(days=7 * i) for i in range(200)]:
            if e < since:
                break
            if not (RAW / "w" / f"{e}.json").exists() or (today - e).days <= 17:
                jobs.append(("w", e - timedelta(days=4), e))
    if "d" in a.kind:
        d = today
        while d >= since:
            if d.weekday() < 5 and (not (RAW / "d" / f"{d}.json").exists() or (today - d).days <= 10):
                jobs.append(("d", d, d))
            d -= timedelta(days=1)
    fail, t0 = [], time.time()

    def run(j):
        try:
            return j, grab(*j), None
        except Exception as ex:  # noqa: BLE001
            return j, 0, repr(ex)[:200]

    with ThreadPoolExecutor(a.workers) as ex:
        for i, (j, n, err) in enumerate(ex.map(run, jobs), 1):
            if err:
                fail.append((j[0], str(j[2]), err)); print("[실패]", j[0], j[2], err, flush=True)
            if i % 20 == 0 or i == len(jobs):
                print(f"[수집] {i}/{len(jobs)} {j[0]} {j[2]} {n}종목 · {time.time()-t0:.0f}초", flush=True)
            if len(fail) >= 12:
                print("[중단] 실패 12건 → 사이트 상태 확인 필요", flush=True); ex.shutdown(cancel_futures=True); break
    print(f"[수집 끝] 작업 {len(jobs)} · 실패 {len(fail)}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
