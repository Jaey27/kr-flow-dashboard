"""워시 '잭슨홀 프레임워크' 지표 — PCE 세부 항목 중 가격이 3% 넘게 오른 항목의 비중 + 기준금리 (12/10 Jae 요청, 경제지표 탭 PCE 카드 아래)

워시 원문(정의):
  - 잭슨홀 연설(2026-08-28): "disaggregate the 199 individual components of the PCE price measure.
    Over the past 12 months, 54 percent ... showed price increases above 3 percent ... post-pandemic highs of about 77 percent
    ... 32 percent in the two decades that preceded the pandemic ... six months ... 49 percent showed annualized price increases above 3 percent."
  - 12월 FOMC 기자회견(2026-12-09): "199 individual components ... Fifty-two percent ... above 3 percent ... 32 percent level"

재현 방법(연준이 쓴 199개 목록은 공개되지 않음):
  - BEA 표 2.4.5U(명목)에서 하위 항목이 없는 맨 아래 항목(본문 1~341행, 해외 조정·NPISH 아래 행 제외 안 함) → 같은 행의 2.4.4U 가격지수
  - 항목 수로 센 비중(가중치 없음). 12개월 = 전년 동월 대비 > 3%, 6개월 = 6개월 변화의 연율((p/p6)^2 - 1) > 3%
  - 검증(12/10): 2000~19 평균 32.2% (워시 32%) · 팬데믹 후 고점 74% 2022-07 (워시 약 77%) · 2026-06 53%/50% (잭슨홀 54%/49%)
    · 2026-10 51% (12/9 회견 52%) → 수준은 1~3%p 안에서 맞음

기준금리: 뉴욕 연은 EFFR API 의 목표금리(2008-12 전 = 단일 목표, 이후 = 목표 범위 상단), 월말 값. 기록은 2000-07부터.

  python scripts/pce_breadth.py          # 기준금리는 매번, 비중은 BEA 파일이 바뀌었을 때만 다시 계산
  python scripts/pce_breadth.py --force
출력 data/pce_breadth.json (render_macro.py 가 경제지표 탭 「잭슨홀 프레임워크」 카드에 넣는다). 표준 라이브러리만 쓴다.
"""
import csv
import io
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pce_breadth.json"
NYFED = "https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate=2000-01-01&endDate={end}"
BASE = "https://apps.bea.gov/national/Release/TXT/"
UA = {"User-Agent": "Mozilla/5.0"}
LAST_LINE = 341            # 2.4.5U 본문 마지막 품목 행(342행 = 비영리단체 최종소비, 그 아래는 총산출·부록)
SKIP = {"LA000630"}        # 159행 '임차 주거(집주인 내구재 포함)' — 자식 표시는 없지만 155·157·158행을 묶은 집계 행
START = "2000-01"
WARSH = [  # 원문 숫자(검증·화면 비교용)
    {"date": "2026-08-28", "where": "잭슨홀 연설", "s12": 54, "s6": 49},
    {"date": "2026-12-09", "where": "12월 FOMC 기자회견", "s12": 52, "s6": None},
]


def get(url, method="GET", timeout=600):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=method), timeout=timeout)


def leaves():
    """2.4.5U 맨 아래 항목의 행 번호 → (2.4.4U 가격지수 코드, 이름)"""
    with get(BASE + "SeriesRegister.txt", timeout=120) as r:
        rows = list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))

    def line(row, table):
        for x in row["TableId:LineNo"].split("|"):
            if x.startswith(table + ":"):
                return int(x.split(":")[1])
        return None

    nom = {row["%SeriesCode"]: row for row in rows if line(row, "U20405")}
    price = {line(row, "U20404"): row["%SeriesCode"] for row in rows if line(row, "U20404")}
    parents = {p for row in nom.values() for p in row["SeriesCodeParents"].split("|")}
    out = {}
    for code, row in nom.items():
        ln = line(row, "U20405")
        if ln <= LAST_LINE and code not in parents and code not in SKIP and ln in price:
            out[price[ln]] = row["SeriesLabel"]
    if not 180 <= len(out) <= 260:   # 표 구조가 바뀌면 멈춘다(엉뚱한 목록으로 계산하지 않게)
        raise SystemExit(f"맨 아래 항목 수가 이상함: {len(out)}")
    return out


def fed_funds():
    """월말 기준금리: 2008-12 전 단일 목표, 이후 목표 범위 상단(뉴욕 연은 EFFR 기록의 targetRate 칸)."""
    from datetime import date
    with get(NYFED.format(end=date.today().isoformat()), timeout=120) as r:
        rows = json.loads(r.read().decode("utf-8"))["refRates"]
    out = {}
    for x in sorted(rows, key=lambda x: x["effectiveDate"]):
        v = x.get("targetRateTo", x.get("targetRateFrom"))
        if v is not None:
            out[x["effectiveDate"][:7]] = (float(v), x["effectiveDate"])   # 같은 달은 뒤 값이 덮음 = 월말
    if len(out) < 300:
        raise SystemExit(f"기준금리 기록이 너무 짧음: {len(out)}개월")
    return out


def breadth(lm):
    items = leaves()
    lv = {c: {} for c in items}
    with get(BASE + "NipaDataM.txt") as r:
        for raw in r:
            s = raw.decode("utf-8", "ignore")
            code = s.split(",", 1)[0]
            if code in lv:
                _, per, val = s.strip().split(",", 2)
                if per[:4] >= "1998":
                    try:
                        lv[code][f"{per[:4]}-{per[5:]}"] = float(val.strip('"').replace(",", ""))
                    except ValueError:
                        pass
    allm = sorted({m for v in lv.values() for m in v})
    months, s12, s6, n = [], [], [], []

    def back(ym, k):
        y, m = int(ym[:4]), int(ym[5:]) - k
        while m <= 0:
            y, m = y - 1, m + 12
        return f"{y}-{m:02d}"

    for ym in allm:
        if ym < START:
            continue
        cnt = a12 = a6 = 0
        for v in lv.values():
            p, p12, p6 = v.get(ym), v.get(back(ym, 12)), v.get(back(ym, 6))
            if p is None or not p12 or not p6:
                continue
            cnt += 1
            a12 += (p / p12 - 1) * 100 > 3
            a6 += ((p / p6) ** 2 - 1) * 100 > 3
        if cnt < 150:          # 그 달 자료가 대부분 비어 있으면 넣지 않음
            continue
        months.append(ym); n.append(cnt)
        s12.append(round(a12 / cnt * 100, 1)); s6.append(round(a6 / cnt * 100, 1))

    def avg(arr, a, b):
        v = [x for m, x in zip(months, arr) if a <= m <= b]
        return round(sum(v) / len(v), 1)

    def peak(arr):
        v = [(x, m) for m, x in zip(months, arr) if m >= "2020-01"]
        x, m = max(v)
        return {"v": x, "ym": m}

    out = {"last_modified": lm, "source": "BEA NIPA 표 2.4.4U·2.4.5U (NipaDataM.txt · SeriesRegister.txt)",
           "n_items": len(items), "months": months, "n": n, "s12": s12, "s6": s6,
           "pre12": avg(s12, "2000-01", "2019-12"), "pre6": avg(s6, "2000-01", "2019-12"),
           "peak12": peak(s12), "peak6": peak(s6), "warsh": WARSH}
    # 검증 게이트: 워시가 밝힌 2000~19 평균(32%)에서 크게 벗어나면 쓰지 않는다
    if not 28 <= out["pre12"] <= 36:
        raise SystemExit(f"2000~19 평균이 워시 기준(32%)과 너무 다름: {out['pre12']}")
    return out


def main():
    force = "--force" in sys.argv
    with get(BASE + "NipaDataM.txt", method="HEAD", timeout=60) as r:
        lm = r.headers.get("Last-Modified", "")
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    if not force and old and lm and old.get("last_modified") == lm:
        out = old
        print("BEA 파일 그대로 — 비중은 기존 값, 기준금리만 갱신")
    else:
        out = breadth(lm)
    ff = fed_funds()
    out["ffr"] = {m: v for m, (v, _) in ff.items()}
    out["ffr_last"] = max(d for _, d in ff.values())
    out["ffr_source"] = "뉴욕 연은 EFFR API 목표금리(2008-12 전 단일 목표, 이후 범위 상단), 월말"
    out["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    k = len(out["months"]) - 1
    print(f"pce_breadth {out['months'][k]} 12개월 {out['s12'][k]}% · 6개월 {out['s6'][k]}% · 항목 {out['n_items']}개 · "
          f"2000~19 평균 {out['pre12']}/{out['pre6']} · 기준금리 {out['ffr_last']} {max(out['ffr'].items())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
