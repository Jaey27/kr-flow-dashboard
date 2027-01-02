# -*- coding: utf-8 -*-
"""매일 실행 묶음: 수집 → 티커·시총·주가 → 화면 자료 → GitHub Pages 게시 → everything button 기록

    python -X utf8 usflow/run.py            # 전체 (작업 스케줄러 SeibroTop50, 매일 07:40·19:40)
    python -X utf8 usflow/run.py notes      # 주간 코멘트만 확인해서 게시 (usflow/notes_new.json → notes.json)
    python -X utf8 usflow/run.py publish    # 게시만
"""
import json, subprocess, sys, time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOG = HERE / "logs"
AGENT = Path.home() / "_workflow" / "everything_button" / "agent.py"
BAN = Path.home() / "_workflow" / "서학개미" / "공개금지어.txt"
PATHS = ["docs/usflow.html", "docs/usflow", "usflow/collect.py", "usflow/meta.py", "usflow/build.py", "usflow/run.py", "usflow/notes.json",
         "usflow/README.md", "usflow/cache/idx.json", "usflow/cache/isin_map.json", "usflow/cache/isin_fix.json"]


def say(s):
    print(s, flush=True)
    with open(LOG / f"{datetime.now():%Y%m}.log", "a", encoding="utf-8") as f: f.write(f"{datetime.now():%m-%d %H:%M:%S} {s}\n")


def sh(a, must=True, t=1500):
    r = subprocess.run(a, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t, creationflags=0x08000000)
    out = (r.stdout + r.stderr).strip()
    if r.returncode and must: raise RuntimeError(f"{' '.join(map(str, a[:4]))} → {r.returncode}: {out[-400:]}")
    return r.returncode, out


def step(name, *args):
    t = time.time(); rc, out = sh([sys.executable, "-X", "utf8", str(HERE / name), *args], must=False)
    for ln in [x for x in out.splitlines() if x.startswith("[")][-8:]: say("  " + ln)
    say(f"{name} {'정상' if not rc else '실패 ' + str(rc)} · {time.time()-t:.0f}초")
    if rc and not any(x.startswith("[") for x in out.splitlines()[-3:]): say("  " + out[-500:])
    return rc


def publish(msg):
    have = [p for p in PATHS if (ROOT / p).exists()]
    for i in range(4):
        sh(["git", "add", "--", *have])
        ch = sh(["git", "diff", "--cached", "--name-only"])[1].split()
        if ch and set(ch) != {"docs/usflow/meta.json"}: sh(["git", "commit", "-q", "-m", msg])
        elif ch: sh(["git", "reset", "-q"]); sh(["git", "checkout", "-q", "--", "docs/usflow/meta.json"])
        sh(["git", "pull", "-q", "--rebase", "--autostash", "origin", "main"])
        if sh(["git", "rev-list", "--count", "origin/main..HEAD"])[1].strip() == "0": say("게시할 변경 없음"); return 0
        rc, out = sh(["git", "push", "-q", "origin", "HEAD:main"], must=False)
        if not rc: say(f"게시 완료 · 파일 {len(ch)}개"); return len(ch)
        say(f"push 재시도 {i+1}: {out[-150:]}"); time.sleep(10)
    raise RuntimeError("push 4번 실패")


def notes():
    """루틴이 쓴 새 코멘트를 검사한 뒤에만 합친다."""
    f = HERE / "notes_new.json"
    n = json.loads(f.read_text(encoding="utf-8")); me = json.loads((ROOT / "docs/usflow/meta.json").read_text(encoding="utf-8"))
    keys = {s[0]: s for s in me["list"]}; bad = []
    ban = [x.strip().lower() for x in BAN.read_text(encoding="utf-8").splitlines() if x.strip()]      # 공개 화면에 나가면 안 되는 말(이 PC에만 둠). 파일이 없으면 게시하지 않음
    txt = json.dumps(n, ensure_ascii=False).replace("\\\\", "\\").lower(); hit = [x for x in ban if x in txt]
    if hit: bad.append("공개 화면 금지어: " + ", ".join(hit))
    for w, x in n.items():
        if w not in me["weeks"]: bad.append(f"없는 주 {w}")
        if not x.get("head") or not x.get("asof") or not x.get("stocks"): bad.append(f"{w} head·asof·stocks 빠짐")
        for s in x.get("stocks", []) + x.get("sectors", []):
            if s.get("k") and s["k"] not in keys: bad.append(f"{s.get('n')} 종목번호 없음 {s['k']}")
            if s.get("k") and keys.get(s["k"], [0] * 8)[7]: bad.append(f"{s['n']} 은 ETF")
            if not s.get("n") or not s.get("t") or len(s["t"]) > 260: bad.append(f"{s.get('n')} 문장이 없거나 260자 초과({len(s.get('t',''))})")
            if s.get("g") not in ("확인", "추정", "이유 미확인", None): bad.append(f"{s['n']} 구분값 {s.get('g')}")
            if s.get("g") in ("확인", "추정") and not s.get("src"): bad.append(f"{s['n']} 출처 없음")
            for u in s.get("src", []):
                if len(u) != 2 or not str(u[1]).startswith("http"): bad.append(f"{s['n']} 출처 형식 {u}")
    if bad: say("[코멘트 검사 실패] " + " / ".join(bad)); return 5
    f2 = HERE / "notes.json"; old = json.loads(f2.read_text(encoding="utf-8")) if f2.exists() else {}
    old.update(n); s = json.dumps(old, ensure_ascii=False, indent=1, sort_keys=True)
    f2.write_text(s, encoding="utf-8"); (ROOT / "docs/usflow/notes.json").write_text(json.dumps(old, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    me["built"] = datetime.now().isoformat(timespec="minutes"); (ROOT / "docs/usflow/meta.json").write_text(json.dumps(me, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    publish(f"usflow: 주간 코멘트 {max(n)}"); f.replace(HERE / "logs" / f"notes_{max(n)}.json"); return 0


def record(job, st, reason="", n="", asof=""):
    if AGENT.exists():
        a = [sys.executable, "-X", "utf8", str(AGENT), "완료", job, st] + ([reason[:150]] if reason else []) + ([f"건수={n}"] if n else []) + ([f"기준일={asof}"] if asof else [])
        say("기록: " + sh(a, must=False, t=60)[1][-120:])


def main():
    LOG.mkdir(exist_ok=True); m = sys.argv[1] if len(sys.argv) > 1 else "all"
    try:
        if m == "publish": publish("usflow: update"); return 0
        if m == "notes":
            rc = notes(); record("seibro-weekly-comment", "OK" if not rc else "FAIL", "" if not rc else "코멘트 검사 실패", asof=str(datetime.now().date())); return rc
        say("=== 시작"); c = step("collect.py"); k = step("meta.py"); b = step("build.py")
        if b: raise RuntimeError("화면 자료 제작 실패 → 게시하지 않음")
        me = json.loads((ROOT / "docs/usflow/meta.json").read_text(encoding="utf-8"))
        publish(f"usflow: SEIBro TOP50 {me['last']}")
        record("pc-seibro", "부분" if c or k else "OK", "수집 일부 실패" if c else "티커·시총·주가 일부 실패" if k else "", f"{len(me['days'])}일", me["last"])
        return 4 if c or k else 0
    except Exception as e:  # noqa: BLE001
        say("[실패] " + repr(e)[:400]); record("seibro-weekly-comment" if m == "notes" else "pc-seibro", "FAIL", repr(e)[:120]); return 1


if __name__ == "__main__":
    sys.exit(main())
