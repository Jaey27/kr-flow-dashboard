# CDS 급변 처리 시험(네트워크 불필요): python scripts/test_cds.py
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import risk_history as H, risk_data as D
b={f"2026-12-{d:02d}":[["i",30,1150+d],["i",30,1160+d]] for d in(1,2,3,4,7)}
def t(n,x,f):
    ok,dr,w=H.aggregate("CRWV",{**b,**x});r=[[d,v['bp'],'i'] for d,v in sorted(ok.items())];print('OK ' if f(ok,dr,w,D.clean_cds(r)) else 'FAIL',n,'| 확인중',w,'| 제외',dr)
t('단독 급락 → 확인 중',{"2026-12-08":[["i",300,668]]},lambda o,d,w,c:w and w['d']=="2026-12-08" and not d)
t('다음날 정상 → 제외',{"2026-12-08":[["i",300,668]],"2026-12-09":[["i",30,1170]]},lambda o,d,w,c:not w and d and "2026-12-08" not in o)
t('다음날도 급등 → 둘 다 인정',{"2026-12-08":[["i",1,2600]],"2026-12-09":[["i",1,2700]]},lambda o,d,w,c:not w and not d and [x[0] for x in c][-2:]==["2026-12-08","2026-12-09"])
t('당일 다른 체결 2건 급등 → 즉시 인정',{"2026-12-08":[["i",1,1900],["i",1,1950]]},lambda o,d,w,c:not w and o["2026-12-08"]["bp"]==1925)
t('+30% 급등 → 바로 표시',{"2026-12-08":[["i",1,1500]]},lambda o,d,w,c:o["2026-12-08"]["bp"]==1500)
