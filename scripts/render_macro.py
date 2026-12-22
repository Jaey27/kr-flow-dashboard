# -*- coding: utf-8 -*-
"""매크로 탭(미 금리·실질/BEI·텀프리미엄·원/달러·Brent·연준 확률·금리 판정) 조각.

render.py 가 index.html 을 구울 때 MACRO_CSS / MACRO_HTML / macro_script() 를 끼워 넣는다.
데이터는 data/macro.json(scripts/macro_data.py). 없으면 탭에 '데이터 없음'만 표시한다.
수급 탭과 날짜축이 달라(미 채권시장 영업일) 기간 바를 따로 쓴다.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MACRO_PATH = ROOT / "data" / "macro.json"

# 링크 서랍(기본 접힘). 공개 페이지라 claude.ai 아티팩트는 로그인한 본인만 열린다.
LINKS = [
    ("수급·자사주", [
        ("자사주 바이백 대시보드 (삼성전자·SK하이닉스)", "https://jaey27.github.io/buyback-dashboard/", "윈도우 수동 갱신 · 삼성 15조 완료(10/6)"),
        ("이격도 대시보드", None, "미배포(7/1 로컬 커밋만) · 예탁금·신용은 이 페이지 '시장 수급' 탭과 같음"),
        ("ETF 자금유출입 트래커", None, "텔레그램 평일 08:30 자동 발송(맥미니)"),
    ]),
    ("금리·국채", [
        ("MacroMicro — ACM 10Y 텀프리미엄", "https://en.macromicro.me/charts/45452/us-10-treasury-term-premium", "원천 = NY Fed ACM(이 탭과 같은 데이터)"),
        ("MacroMicro — 10Y 금리 구성(실질·BEI·TP)", "https://en.macromicro.me/charts/86836/us-10y-treasury-yield-composition", ""),
        ("MacroMicro — 10Y vs TIPS", "https://en.macromicro.me/search?q=10Y%20Treasury%20vs%20TIPS", ""),
        ("NY Fed ACM 원자료", "https://www.newyorkfed.org/research/data_indicators/term-premia-tabs", "1영업일 지연"),
        ("국채 숫자 눈금자", "https://claude.ai/artifact/1YVZ2tAs873qQ9x2hEqtME", "아티팩트(9/10)"),
        ("롱본드 수급 레이더", "https://claude.ai/code/artifact/f62274d4-dbae-4fce-a326-3bd1581c468e", "아티팩트"),
        ("롱본드 갈림길", "https://claude.ai/artifact/Ja9yTBJ3vSQEYkZBfG9Bbc", "아티팩트(9/3)"),
        ("미국채 수급 아티팩트집", "https://claude.ai/artifact/XPqaBcitVEqe26JN4gHwZf", "아티팩트(9/13)"),
        ("실질금리 vs AI 일별 분해", "https://claude.ai/artifact/TtmcWygLh8RdApWBscfxFy", "아티팩트(10/14)"),
    ]),
    ("정치·지정학", [
        ("블루스윕 반영도 점검", "https://claude.ai/artifact/Bc7p7WQ4yvgG6fBMGqeuBB", "아티팩트(10/14 기준)"),
        ("전쟁·금리 매크로 노트", "https://claude.ai/artifact/XgEXRAad4aUE1PSvLPj9L9", "아티팩트"),
        ("전쟁과 금리 케이스스터디", "https://claude.ai/artifact/QTU2SewAwbw4Gi7psr1629", "아티팩트"),
    ]),
]

MACRO_CSS = r"""
#tab-macro .card{margin-bottom:16px}
.mx-subnav{display:flex;gap:4px;flex-wrap:wrap;margin:0 0 12px}.mx-subnav .nav-link{font-size:12.5px;padding:5px 14px}
.mx-bar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 14px}
.mx-bar .lbl{font-size:12px;color:var(--text-dim)}
.mx-bar label{font-size:12px;color:var(--text-dim);display:inline-flex;gap:6px;align-items:center;cursor:pointer}
.mx-bar .asof{margin-left:auto;font-size:11px;color:var(--text-muted)}
.ec-learn{margin-top:12px;border:1px solid rgba(151,252,228,.16);border-radius:12px;background:rgba(151,252,228,.03)}
.ec-learn>summary{cursor:pointer;padding:10px 14px;font-weight:700;font-size:13px;color:var(--hl-teal);list-style:none}
.ec-learn>summary::before{content:"\25B8  "}.ec-learn[open]>summary::before{content:"\25BE  "}
.ec-learn>summary span{font-weight:400;font-size:11.5px;color:var(--text-muted);margin-left:6px}
.ec-lb{padding:0 16px 14px;font-size:13px;line-height:1.7;color:var(--text-dim)}
.ec-lb h4{margin:14px 0 4px;font-size:13px;color:var(--text);font-weight:800}.ec-lb p{margin:0}.ec-lb ul{margin:0;padding-left:18px}.ec-lb li{margin:2px 0}.ec-lb b{color:var(--text)}
.fund-cal td{vertical-align:top;line-height:1.35;cursor:pointer}.fund-cal td.l{cursor:default}.fund-cal td:hover{outline:1px solid rgba(151,252,228,.35)}
.fund-cal .b{color:#ffb070;font-weight:700}.fund-cal .e{color:#c7b8ff;font-weight:700}.fund-cal .px{font-style:italic;text-decoration:underline dashed}.fund-cal .plan{font-weight:500;opacity:.8;text-decoration:underline dotted}.fund-cal span[data-k]{cursor:pointer}.fund-cal .c{color:var(--text-dim)}.fund-cal .x{color:var(--text-muted);font-size:10.5px}
.fund-cal th.now{color:var(--hl-teal)}.fund-det{margin-top:8px;padding:10px 12px;border:1px solid rgba(151,252,228,.16);border-radius:10px;font-size:12.5px;line-height:1.6}
.fund-det a{color:var(--hl-teal)}.rk-st{display:inline-block;padding:0 6px;border-radius:6px;font-size:11px;font-weight:700}
.rk-grp{font-size:12.5px;font-weight:800;color:var(--hl-teal);letter-spacing:.01em;margin:18px 2px 8px;padding-top:6px;border-top:1px solid rgba(151,252,228,.14)}
.mx-tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:16px}
@media (max-width:1100px){.mx-tiles{grid-template-columns:repeat(3,1fr)}}
@media (max-width:560px){.mx-tiles{grid-template-columns:1fr 1fr}}
.mx-t{background:var(--surface);border:1px solid rgba(151,252,228,.08);border-left:3px solid rgba(157,179,176,.45);border-radius:12px;padding:10px 12px;min-width:0}
.mx-t .k{font-size:11px;color:var(--text-muted);line-height:1.35}
.mx-t .v{font-size:20px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.02em;margin:2px 0}
.mx-t .d{font-size:11.5px;color:var(--text-dim);font-variant-numeric:tabular-nums;white-space:nowrap}
.mx-t .d b{font-weight:700}
.mx-t .pb{position:relative;height:4px;border-radius:2px;background:rgba(157,179,176,.15);margin:7px 0 3px}
.mx-t .pb i{position:absolute;top:-3px;width:2px;height:10px;background:#c9d6d4;border-radius:1px}
.mx-t .pl{font-size:10.5px;color:var(--text-muted);display:grid;grid-template-columns:1fr auto 1fr;gap:6px;font-variant-numeric:tabular-nums}.mx-t .pl span:last-child{text-align:right}
.mx-t .lv{font-size:10.5px;color:var(--text-muted);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mx-t[data-ch]{cursor:pointer}.mx-t[data-ch]:hover{border-color:rgba(151,252,228,.3)}.card.mx-flash{box-shadow:0 0 0 2px var(--hl-teal)}
.mx-up{color:var(--up)} .mx-dn{color:var(--down)}
.mx-verdict{font-size:14px;line-height:1.6}
.mx-verdict .tag{display:inline-block;padding:1px 9px;border-radius:999px;background:rgba(151,252,228,.12);color:var(--hl-teal);font-weight:700;margin-right:6px}
.mx-contrib{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.mx-contrib span{font-size:11.5px;padding:2px 8px;border-radius:6px;background:rgba(157,179,176,.10);color:var(--text-dim);font-variant-numeric:tabular-nums}
.mx-tbl{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums;margin-top:10px}
.mx-tbl th,.mx-tbl td{padding:5px 8px;border-bottom:1px solid rgba(151,252,228,.07);text-align:right;white-space:nowrap}
.mx-tbl th:first-child,.mx-tbl td:first-child,.mx-tbl td.l,.mx-tbl th.l{text-align:left}
.mx-tbl th{color:var(--text-muted);font-weight:600}
.mx-fed{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
@media (max-width:900px){.mx-fed{grid-template-columns:1fr}}
.mx-fed h4{font-size:12.5px;margin-bottom:4px;color:var(--text)}
.mx-fed .row{display:grid;grid-template-columns:78px 1fr 120px;gap:6px;align-items:center;font-size:11.5px;margin:3px 0;font-variant-numeric:tabular-nums}
.mx-fed .bar{height:8px;border-radius:4px;background:rgba(157,179,176,.12);overflow:hidden}
.mx-fed .bar i{display:block;height:100%;background:#9db3b0}
.mx-fed .row.top .bar i{background:var(--hl-teal-dim)}
.mx-fed .row .n{text-align:right;color:var(--text-dim)}
.mx-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:900px){.mx-grid{grid-template-columns:1fr}}
.mx-grid .card{margin-bottom:0}
.mx-box{position:relative;height:250px}
.mx-links{margin-top:16px}
.mx-links summary{cursor:pointer;font-size:13px;font-weight:700;color:var(--text-dim);padding:12px 16px;list-style:none}
.mx-links summary::-webkit-details-marker{display:none}
.mx-links summary::before{content:'▸ ';color:var(--hl-teal-dim)}
.mx-links[open] summary::before{content:'▾ '}
.mx-links .body{padding:0 16px 14px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media (max-width:900px){.mx-links .body{grid-template-columns:1fr}}
.mx-links h5{font-size:11.5px;color:var(--text-muted);margin:4px 0 6px}
.mx-links li{list-style:none;font-size:12.5px;margin:5px 0;line-height:1.45}
.mx-links li a{color:var(--hl-teal)}
.mx-links li .n{display:block;font-size:11px;color:var(--text-muted)}
.mx-empty{padding:30px;text-align:center;color:var(--text-dim)}
.mx-note{font-size:12px;color:var(--text-dim);margin-top:10px;line-height:1.55;padding:8px 12px;border-left:3px solid rgba(151,252,228,.25);background:rgba(151,252,228,.04);border-radius:6px}
.mx-sum{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 8px}.mx-sum span{font-size:12.5px;padding:4px 10px;border-radius:8px;background:rgba(157,179,176,.10);font-variant-numeric:tabular-nums}
.ov-btn{padding:3px 10px;border-radius:999px;font-size:11.5px;color:var(--text-dim);background:rgba(151,252,228,.04);border:1px solid rgba(151,252,228,.12);cursor:pointer}.ov-btn.on{color:var(--bg-0);background:#9db3b0;border-color:#9db3b0;font-weight:700}
.rk-below{color:var(--down);font-size:10px;margin-right:3px}.rk-fit td,.rk-fit th{white-space:normal!important;vertical-align:top}.rk-fit .rk-wrap{min-width:160px;max-width:none}.rk-src{font-size:10.5px;color:var(--hl-teal);text-decoration:none;font-weight:500;white-space:nowrap}.rk-src:hover,.rk-name:hover{text-decoration:underline}.rk-name{color:var(--text);text-decoration:none}
.rk-grow td{background:rgba(151,252,228,.06);color:var(--hl-teal);font-weight:700;font-size:11.5px}.rk-sub{font-size:11px;color:var(--text-muted);font-weight:400}.rk-tag{font-size:10px;padding:0 5px;border-radius:4px;background:rgba(157,179,176,.15);color:var(--text-muted)}.rk-wrap{white-space:normal!important;min-width:180px;max-width:300px}.rk-hy{grid-template-columns:repeat(6,1fr)}@media (max-width:1100px){.rk-hy{grid-template-columns:repeat(3,1fr)}}#tab-risk .card-tools{max-width:100%;min-width:0;flex-wrap:wrap}#tab-risk .card-tools .seg{flex-wrap:wrap;border-radius:14px}#tab-risk .card-head > div:first-child{min-width:0}#rk-grp,#rk-ism,#rk-cg,#rk-dcm,#rk-dcg{max-width:100%;overflow-x:auto}@media (max-width:560px){.rk-hy{grid-template-columns:1fr 1fr}}
.ec-tbl td.next{color:var(--hl-teal);font-weight:700}
.ec-rbar{padding:10px 16px}.ec-rrow{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:13px}.ec-rrow .card-sub{margin:0}
.ec-ym{font:inherit;font-size:12px;padding:3px 6px;border-radius:6px;background:var(--surface-2);color:var(--text);border:1px solid var(--border)}

/* 전체화면(차트 카드) — iOS 는 요소 Fullscreen API 가 없어 CSS 오버레이로 처리 */
.fs-btn{padding:3px 9px;border-radius:999px;font-size:13px;line-height:1.2;color:var(--text-dim);background:rgba(151,252,228,.04);border:1px solid rgba(151,252,228,.12);cursor:pointer}
.fs-btn:hover{color:var(--hl-teal)}
.card.fs .cl-btn{display:none}
.card.fs{position:fixed!important;inset:0;z-index:1000;margin:0!important;border-radius:0;overflow:auto;background:#000;
  padding:max(12px,env(safe-area-inset-top)) max(12px,env(safe-area-inset-right)) max(12px,env(safe-area-inset-bottom)) max(12px,env(safe-area-inset-left))}
.card.fs .chart-box,.card.fs .mx-box,.card.fs .rank-box{height:calc(100dvh - 150px)!important;min-height:220px}
body.fs-lock{overflow:hidden}
.card.cl > :not(.card-head){display:none!important}.card.cl .card-head{margin-bottom:0}.card.cl .card-tools > :not(.cl-btn){display:none}
"""


def _links_html() -> str:
    cols = []
    for head, items in LINKS:
        lis = []
        for name, url, note in items:
            a = f'<a href="{url}" target="_blank" rel="noopener">{name} ↗</a>' if url else f"<span>{name}</span>"
            lis.append(f"<li>{a}{f'<span class=n>{note}</span>' if note else ''}</li>")
        cols.append(f"<div><h5>{head}</h5><ul>{''.join(lis)}</ul></div>")
    return "".join(cols)


MACRO_HTML = r"""
<div id="tab-macro" hidden>
<!-- 매크로 안 하위 탭: 금리 발언 tracker(기본) | 금리·시장. tracker 는 docs/fedspeak.html(scripts/fedspeak/build.py --docs)을 iframe 으로 띄운다(흰 배경 단독 페이지, Jae 11/23) -->
<div class="mx-subnav" role="tablist" aria-label="매크로 보기"><button class="nav-link active" type="button" data-mx="fed" role="tab">금리 발언 tracker</button><button class="nav-link" type="button" data-mx="rates" role="tab">금리·시장</button><a class="nav-link" href="fedspeak.html" target="_blank" rel="noopener">tracker 새 창 ↗</a></div>
<div id="mx-fs"><iframe id="mx-fs-frame" title="금리 발언 tracker" loading="lazy" style="width:100%;height:calc(100vh - 140px);min-height:640px;border:0;border-radius:12px;background:#fff;display:block"></iframe></div>
<div id="mx-main" hidden>
<div class="mx-bar"><span class="lbl">기간</span><div class="seg" id="mx-presets"></div>
  <div class="range-dates"><input id="mx-d0" class="dinp" inputmode="numeric" aria-label="시작일 입력" title="날짜 입력 후 Enter (예: 2026-04-15, 260415, 4/15)"><span>~</span><input id="mx-d1" class="dinp" inputmode="numeric" aria-label="종료일 입력" title="날짜 입력 후 Enter"><span id="mx-rlab"></span></div>
  <span class="asof" id="mx-asof"></span></div>
<div class="mx-note" style="margin:0 0 10px">바 읽는 법: 흰 눈금 = 오늘 값이 최근 1년 범위에서 어디쯤인지, 가운데 %ile = 그 위치(0% = 1년 최저, 100% = 1년 최고). 왼쪽 끝 숫자 = 1년 최저, 오른쪽 끝 = 1년 최고. 카드를 누르면 해당 차트로 이동.</div>
<div class="rng" id="mx-rng" style="margin:-4px 0 14px"><canvas id="mx-ov-c" aria-hidden="true"></canvas><input type="range" id="mx-r0" min="0" step="1" aria-label="시작일"><input type="range" id="mx-r1" min="0" step="1" aria-label="종료일"></div>
<div class="mx-tiles" id="mx-tiles"></div>
<section class="card" id="mx-dec-card"><div class="card-head"><div><div class="card-title">10Y 상승은 무엇이었나 — 텀프리미엄 vs BEI</div>
  <div class="card-sub">위 기간 바 기준(기본 6M) · 왼쪽 = 기간 시작 대비 누적 bp · 오른쪽 = 10Y 금리 수준 %(같은 스케일, 흰 선 기준) · 코스피는 툴팁에 기간 시작 대비 % · ① 재무부: 10Y = 실질 + BEI ② NY Fed ACM: 10Y = 기대 단기금리 경로 + 텀프리미엄</div></div></div>
  <div id="mx-dec-sum"></div><div class="mx-box" style="height:300px"><canvas id="mx-dec"></canvas></div>
  <div id="mx-dec-exp" style="margin-top:12px"></div>
  <div class="mx-note"><b>관계 — 같은 10Y를 두 방식으로 쪼갠 것</b><br>① 재무부 기준: <b>10Y = 실질 + BEI</b> (시장 가격으로 바로 계산)<br>② NY Fed ACM 기준: <b>10Y = 기대경로 + 텀프리미엄</b> (모형 추정, 1영업일 늦음)<br>두 분해는 서로 다른 축이라 섞어 더하면 안 됨. ①은 '인플레이션이냐 아니냐', ②는 '연준 때문이냐 장기 보유 프리미엄 때문이냐'를 본다.</div>
  <div class="mx-note">체크포인트(Jae 프레임): 종전 등으로 유가·지정학 프리미엄이 빠지면 BEI·기대경로는 내려갈 수 있다. 그래도 10Y가 안 떨어지려면 <b>텀프리미엄이 유지</b>돼야 한다 → TP 선이 꺾이는지 본다.</div></section>
<section class="card"><div class="card-head"><div><div class="card-title">금리 판정 — 10Y는 왜 움직였나</div>
  <div class="card-sub">사실: Δ10Y = Δ실질 + ΔBEI · 기여: 120일 회귀(브렌트·SMH−RSP) + 발표일 배정 · 인과 아님 · <a href="rates.html" style="color:var(--hl-teal)">금리분해 상세 ↗</a></div></div></div>
  <div id="mx-verdict"></div></section>
<section class="card"><div class="card-head"><div><div class="card-title">연준 확률 — CME FedWatch 방식</div>
  <div class="card-sub" id="mx-fw-sub"></div></div></div><div class="mx-fed" id="mx-fw"></div>
  <details class="claim-sub"><summary>보조: Kalshi 예측시장</summary><div class="card-sub" id="mx-fed-sub" style="margin:4px 0 8px"></div><div class="mx-fed" id="mx-fed"></div></details></section>
<div class="mx-grid" id="mx-grid"></div>
<details class="card mx-links"><summary>링크 서랍 — 바이백·이격도·국채·정치 아티팩트 (매일 보는 것 아님)</summary>
  <div class="body">__LINKS__</div></details>
</div><!-- /mx-main -->
</div>
<div id="tab-econ" hidden>
<script>window.__CONS__ = __CONSDATA__;</script>
<section class="card ec-rbar" id="ec-range-card"><div class="ec-rrow"><b>기간</b><div class="seg" id="ec-rng"></div>
  <input type="month" id="ec-r0" min="2020-01" class="ec-ym" aria-label="시작 월"> ~ <input type="month" id="ec-r1" min="2020-01" class="ec-ym" aria-label="끝 월">
  <span class="card-sub">아래 PPI·소매판매·고용·청구·PCE 차트에 같이 적용 · 데이터 2020-01부터 · CPI 세부는 자체 기간 바</span></div></section>
<section class="card"><div class="card-head"><div><div class="card-title">발표 일정 — 발표 전후에만 본다</div>
  <div class="card-sub">미국 날짜 · 출처: BLS·BEA·연준 공식 일정(rates/config.py) · 매일 1장에는 넣지 않음</div></div></div><div id="ec-cal"></div></section>
<section class="card"><div class="card-head"><div><div class="card-title">CPI 세부 (근원 30항목 기여도 · 3/6개월 연율)</div>
  <div class="card-sub">BLS 원자료 · 월 1회 갱신 · <a href="cpi.html" target="_blank" rel="noopener" style="color:var(--hl-teal)">새 창 ↗</a></div></div></div>
  <iframe id="ec-cpi" title="CPI 세부" style="width:100%;height:1400px;border:0;border-radius:12px;background:#061E20"></iframe></section>
<section class="card" id="ec-ppi-card"><div class="card-head"><div><div class="card-title">PPI 세부 — 최종수요 · 원자재→중간재→최종재→CPI · 유통마진</div>
  <div class="card-sub" id="ec-ppi-sub">BLS 원자료 · 월 1회 갱신</div></div><div class="card-tools"><div class="seg" id="ec-ppi-v"></div></div></div>
  <div id="ec-ppi-tbl"></div><div class="mx-box" style="height:320px;margin-top:10px"><canvas id="ec-ppi-c"></canvas></div>
  <div class="mx-note" id="ec-ppi-note"></div>
  <details class="ec-learn"><summary>PPI가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb"><h4>한 줄 요약</h4><p>생산자물가지수(Producer Price Index). <b>기업이 물건·서비스를 팔 때 받는 가격</b>의 변화다. CPI가 「소비자가 낸 값」이라면 PPI는 「판매자가 받은 값」이다.</p><h4>누가 · 언제</h4><ul><li>미국 노동부 통계국(BLS)이 매월 발표하고, 대개 CPI와 같은 주에 나온다. 발표 시각은 미 동부 08:30 = 한국 21:30 (미국 서머타임이 끝나는 11월 첫 일요일~3월 둘째 일요일 전에는 22:30).</li><li>발표 4개월 뒤 한 번 수정된다. 그래서 1년 전 숫자도 처음 발표치와 다를 수 있다.</li></ul><h4>구조 — 최종수요(Final Demand)</h4><ul><li>2014년부터 헤드라인은 「최종수요 PPI」다. 최종수요는 소비자·기업 설비투자·정부·수출로 최종 소비되는 것을 뜻하고, 상품과 서비스를 함께 담는다.</li><li>서비스가 최종수요의 약 3분의 2를 차지한다. 그중 <b>무역서비스</b>는 도·소매업체의 마진(판매가 − 매입가)을 재는 항목이라 매달 크게 출렁인다.</li><li>그래서 시장은 근원(식품·에너지 제외)과 함께 <b>「식품·에너지·무역서비스 제외」</b>를 같이 본다. 표 셋째 줄이 그 값이고, 변동이 가장 작은 기조 물가다.</li></ul><h4>시장이 PPI를 보는 진짜 이유</h4><ul><li>연준이 목표로 삼는 물가는 CPI가 아니라 <b>PCE</b>다. PCE의 일부 항목(의료 서비스, 항공료, 포트폴리오 관리 수수료 등)은 CPI가 아니라 PPI 숫자를 그대로 가져다 쓴다.</li><li>그래서 PPI가 나오면 이코노미스트들이 근원 PCE 예상치를 고친다. CPI가 예상과 같았어도, PPI의 이 항목들이 튀면 금리가 움직일 수 있다(아래 PCE 카드가 이 연결을 직접 계산한다).</li><li>포트폴리오 관리 수수료는 주가를 따라간다. 주가가 많이 오른 달 다음에는 이 항목이 PCE를 밀어 올리는 경향이 있다.</li></ul><h4>이 카드 읽는 법</h4><ul><li><b>표</b>: MoM은 계절조정 전월 대비, YoY는 원계열 전년 대비, 3개월 연율은 최근 3개월 추세를 1년으로 늘린 값이다.</li><li><b>MoM·YoY 추이</b>: 막대(MoM)가 한 달 반짝인지, 선(YoY)이 방향을 틀었는지 구분해서 본다.</li><li><b>파이프라인 YoY</b>: 원자재 → 중간재 → 최종재 → CPI 순서로 가격 압력이 내려오는지 본다. 위 단계만 오르고 CPI가 조용하면 「아직 전이 안 됐다」는 뜻이다. 이때 기업이 비용을 떠안고 있으면 마진이 줄고, 시차를 두고 소비자가격이 오를 수 있다.</li><li><b>유통마진 MoM</b>: 무역서비스 PPI다. 오르면 유통업체가 마진을 넓혀 가격을 올린 것, 내리면 비용을 떠안은 것이다.</li></ul><h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>근원 PPI가 예상보다 높고 의료·항공·수수료 항목도 높으면, 근원 PCE 예상치가 오르고 금리가 오른다. 이때 성장주·장기채에 부담이 된다.</li><li>원자재·중간재 PPI는 오르는데 최종재와 CPI가 조용하면, 비용을 전가하지 못한 업종(제조·소재 다운스트림)의 마진이 압박받는다. 실적 시즌에 마진 코멘트를 확인한다.</li><li>유통마진이 크게 줄면 소매업체 이익률이 떨어지는 신호다. 반대로 소비자 입장에서는 물가가 진정되는 쪽이다.</li></ul><h4>흔한 함정</h4><ul><li>헤드라인 MoM은 무역서비스 하나로 ±0.3%p씩 움직이기도 한다. 그것만 보고 「인플레 재가속」이라 판단하지 않는다.</li><li>PPI는 수입품 가격을 포함하지 않는다. 관세 효과는 수입물가지수와 CPI 상품에서 먼저 보인다.</li></ul></div></details>
</section>
<script>window.__PPI__ = __PPIDATA__;</script>
<section class="card" id="ec-rt-card"><div class="card-head"><div><div class="card-title">소매판매 세부 — 헤드라인·컨트롤그룹 · 업종 기여 · 주유소 가격 vs 물량</div>
  <div class="card-sub" id="ec-rt-sub">Census MARTS · 월 1회 갱신</div></div><div class="card-tools"><div class="seg" id="ec-rt-v"></div></div></div>
  <div id="ec-rt-tbl"></div><div class="mx-box" style="height:320px;margin-top:10px"><canvas id="ec-rt-c"></canvas></div>
  <div class="mx-note" id="ec-rt-note"></div>
  <details class="ec-learn"><summary>소매판매가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb"><h4>한 줄 요약</h4><p>미국 소매업체와 음식점의 <b>한 달 매출 합계</b>다. 미국 경제의 약 70%가 소비라서, 소비가 버티는지 가장 빨리 보여주는 월간 지표다.</p><h4>누가 · 언제</h4><ul><li>미국 인구조사국(Census)의 「Advance Monthly Retail Trade(MARTS)」다. 대개 매월 중순에 전월분이 나오고, 발표 시각은 미 동부 08:30 = 한국 21:30 (미국 서머타임이 끝나는 11월 첫 일요일~3월 둘째 일요일 전에는 22:30).</li><li>「Advance」는 표본 일부로 먼저 낸 속보치라는 뜻이다. 다음 달 발표 때 직전 두 달이 수정되고, 수정 폭이 헤드라인만큼 클 때도 있다. 표 아래 「수정」 줄이 그 기록이다.</li></ul><h4>꼭 알아야 할 성질</h4><ul><li><b>명목 금액</b>이다. 물가가 1% 오르고 물량이 그대로면 판매액도 +1%로 찍힌다. 그래서 같은 달 CPI 상품 물가와 같이 봐야 실제 물량을 알 수 있다.</li><li><b>상품 중심</b>이다. 서비스는 음식점·주점 말고는 거의 안 들어간다. 의료·주거·여행 같은 서비스 소비는 PCE(아래 카드) 보고서의 개인소비지출에서 본다.</li><li>자동차는 판매 대수가 먼저 나와서 어느 정도 예측된다. 주유소 매출은 기름값을 그대로 따라간다. 그래서 둘을 뺀 숫자가 따로 있다.</li></ul><h4>컨트롤그룹(Control group)</h4><ul><li>전체에서 자동차·부품, 건축자재, 주유소, 음식점을 뺀 묶음이다.</li><li>GDP의 개인소비(상품) 추정에 들어가는 숫자라서, 시장은 헤드라인보다 이것에 더 크게 반응한다.</li><li>헤드라인은 약한데 컨트롤그룹이 강하면, 기름값·자동차 같은 변동 항목 탓이고 기초 소비는 괜찮다는 뜻이다.</li></ul><h4>이 카드 읽는 법</h4><ul><li><b>MoM 추이</b>: 헤드라인(주황)과 컨트롤그룹(파랑)이 같이 움직이는지 본다.</li><li><b>업종 기여(최근월)</b>: 이번 달 증감이 어느 업종에서 왔는지 보여준다. 13개 업종 기여를 더하면 헤드라인 MoM이 된다. 괄호 안은 전체 매출에서 차지하는 비중이다.</li><li><b>주유소 가격 vs 물량</b>: 주유소 매출 변화를 CPI 휘발유 가격 변화로 나눠 물량을 거꾸로 계산한다. 매출이 늘어도 물량이 줄면 기름값이 매출을 끌어올린 것이다.</li></ul><h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>컨트롤그룹이 예상보다 강하면, 소비 견조 → 경기 침체 우려가 줄어드는 대신 금리가 오른다. 경기소비재에는 좋지만 금리에 민감한 성장주에는 부담이 될 수 있다.</li><li>컨트롤그룹이 2~3개월 연속 마이너스이고 직전 달도 하향 수정되면, 소비 둔화가 시작된 신호다. 금리가 내리고 방어주가 상대적으로 강해지는 쪽이다.</li><li>무점포(온라인) 비중이 계속 오르는 것은 구조적 추세다. 한 달 숫자보다 3개월 연율로 본다.</li></ul><h4>흔한 함정</h4><ul><li>명절·날씨·허리케인과 기름값 급변 같은 일회성 요인에 한 달 숫자가 크게 흔들린다.</li><li>명목 지표라서 물가가 높은 시기에는 「판매 증가」가 실제 물량 증가가 아닐 수 있다.</li></ul></div></details>
</section>
<script>window.__RETAIL__ = __RETAILDATA__;</script>
<section class="card" id="ec-em-card"><div class="card-head"><div><div class="card-title">고용 세부 — 비농업 고용 · 실업률 · 임금 · 업종</div>
  <div class="card-sub" id="ec-em-sub">BLS · 월 1회 갱신</div></div><div class="card-tools"><div class="seg" id="ec-em-v"></div></div></div>
  <div id="ec-em-tbl"></div><div class="mx-box" style="height:320px;margin-top:10px"><canvas id="ec-em-c"></canvas></div>
  <div class="mx-note" id="ec-em-note"></div>
  <details class="ec-learn"><summary>고용 보고서가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb"><h4>한 줄 요약</h4><p>미국 노동부(BLS)의 「Employment Situation」이다. 지난달 일자리가 몇 개 늘었는지, 실업률과 임금이 어떤지를 한 번에 보여준다. 연준의 두 목표(물가 안정·최대 고용) 가운데 고용을 판단하는 핵심 자료라서 시장 반응이 가장 큰 지표 중 하나다.</p><h4>누가 · 언제</h4><ul><li>대개 매월 첫째 금요일에 전월분이 나온다. 발표 시각은 미 동부 08:30 = 한국 21:30 (미국 서머타임이 끝나는 11월 첫 일요일~3월 둘째 일요일 전에는 22:30).</li><li><b>서로 다른 두 조사</b>가 한 보고서에 담긴다.</li><li>사업체조사(CES): 기업 약 12만 곳의 급여 명부를 본다. 비농업 고용(NFP)·업종·시간당 임금·근로시간이 여기서 나온다.</li><li>가계조사(CPS): 약 6만 가구에 묻는다. 실업률·경제활동참가율이 여기서 나온다.</li><li>두 조사가 반대로 움직이는 달도 있다. 그래서 한 숫자만 보지 않는다.</li></ul><h4>수정이 크다</h4><ul><li>NFP는 다음 두 번의 발표에서 직전 두 달이 수정된다. 표의 「직전 2개월 수정」이 그 합이다.</li><li>매년 2월에는 실제 실업보험 세금 기록과 맞추는 연례 수정(benchmark)이 있다. 이때 지난 1년치가 크게 바뀔 수 있다.</li><li>그래서 「이번 달 숫자 + 수정치」를 같이 봐야 한다. 헤드라인이 좋아도 이전 달이 크게 하향 수정되면 실제로는 약한 보고서다.</li></ul><h4>숫자 감 잡기</h4><ul><li><b>손익분기 고용</b>: 인구가 늘어나는 만큼 일자리가 늘어야 실업률이 그대로 유지되는 수준이다. 이민이 줄면 이 기준이 낮아져서, 예전보다 작은 고용 증가로도 실업률이 안 오를 수 있다(추정치마다 폭이 넓다).</li><li><b>Sahm 룰</b>: 실업률 3개월 평균이 지난 12개월 최저치보다 0.5%p 이상 오르면 경기 침체가 시작됐을 가능성이 높다는 경험칙이다.</li><li><b>임금</b>: 시간당 임금 MoM 0.3%는 연율 약 3.6%다. 생산성 증가(약 1.5%)와 물가 목표(2%)를 더한 3~3.5%가 「인플레를 자극하지 않는 임금」이라는 통념이 있다.</li><li><b>U-6</b>: 시간제로 일하지만 전일제를 원하는 사람과 구직 단념자까지 넣은 넓은 실업률이다. 공식 실업률보다 먼저 오르기도 한다.</li></ul><h4>이 카드 읽는 법</h4><ul><li><b>고용 증감</b>: 막대는 매달 증감이고, 흰 선(3개월 평균)이 추세다. 민간(파랑)은 정부 고용을 뺀 값이다.</li><li><b>실업률·U-6</b>: 실업률의 방향과, 둘 사이 간격이 벌어지는지 본다.</li><li><b>임금 YoY</b>: 명목 임금과 물가를 뺀 실질 임금이다. 실질 임금이 0 아래로 내려가면 구매력이 줄어 소비가 둔화하는 경로다.</li><li><b>업종별</b>: 이번 달 증가가 의료·정부처럼 경기와 덜 관련된 업종에 몰렸는지 본다. 임시직(temp help)은 기업이 정규직보다 먼저 줄이는 경기 선행 성격이 있다.</li></ul><h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>물가가 문제인 국면에서는 고용이 강할 때 금리 인하 기대가 줄고 금리가 올라 주가에 부담이 된다(「good news is bad news」).</li><li>침체가 걱정인 국면에서는 고용이 약할 때 「침체 확인」으로 읽혀서 주가와 금리가 같이 내릴 수 있다. 어느 국면인지가 반응 방향을 정한다.</li><li>실업률이 Sahm 룰 기준에 가까워지면 경기민감주보다 방어주, 장기채가 상대적으로 강해지는 쪽이다.</li></ul><h4>흔한 함정</h4><ul><li>파업·허리케인·정부 셧다운이 한 달 숫자를 크게 왜곡할 수 있다.</li><li>근로시간이 줄면 같은 고용 숫자라도 실제 노동 투입은 줄어든 것이다. 주당 근로시간도 같이 본다.</li></ul></div></details>
</section>
<script>window.__EMP__ = __EMPDATA__;</script>
<section class="card" id="ec-cl-card"><div class="card-head"><div><div class="card-title">실업수당 청구 · JOLTS — 해고는 늘었나, 채용은 줄었나</div>
  <div class="card-sub" id="ec-cl-sub">DOL 주간 청구 · BLS JOLTS</div></div><div class="card-tools"><div class="seg" id="ec-cl-v"></div></div></div>
  <div id="ec-cl-tbl"></div><div class="mx-box" style="height:320px;margin-top:10px"><canvas id="ec-cl-c"></canvas></div>
  <div class="mx-note" id="ec-cl-note"></div>
  <details class="ec-learn"><summary>실업수당 청구·JOLTS가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb"><h4>한 줄 요약</h4><p><b>신규 청구</b>는 막 일자리를 잃고 실업급여를 처음 신청한 사람 수(주간), <b>연속 청구</b>는 실업급여를 계속 받고 있는 사람 수다. <b>JOLTS</b>는 기업 쪽에서 본 구인·채용·자발적 이직·해고의 흐름(월간)이다. 고용 보고서(NFP)가 「순증」만 보여준다면, 이 둘은 그 안의 들어오고 나가는 흐름을 보여준다.</p><h4>누가 · 언제</h4><ul><li>청구: 미국 노동부(DOL)가 매주 목요일 미 동부 08:30(한국 22:30, 서머타임 땐 21:30)에 발표한다. 신규 청구는 직전 토요일로 끝난 주, 연속 청구는 그보다 1주 앞선 주의 숫자다.</li><li>JOLTS: BLS가 기준월 약 5주 뒤(다음다음 달 초)에 발표한다. 그래서 같은 시점의 고용 보고서보다 한 달 늦은 그림이다.</li></ul><h4>숫자 감 잡기</h4><ul><li>신규 청구는 해고의 가장 빠른 신호다. 주마다 출렁이므로 4주 평균으로 방향을 본다.</li><li>연속 청구가 오르는데 신규 청구가 조용하면 「해고는 적지만 다시 일자리를 찾기가 어려워진」 것이다(채용 둔화).</li><li>채용률·이직률이 낮고 해고율도 낮으면 「안 뽑고 안 자르는(low hire, low fire)」 시장이다. 실업률은 낮게 유지돼도 일자리를 잃은 사람에게는 힘든 시장이다.</li><li>자발적 이직률(quits)은 근로자가 다른 일자리를 쉽게 구할 수 있다고 느끼는 정도다. 임금 상승 압력의 선행 지표로 쓰인다.</li></ul><h4>이 카드 읽는 법</h4><ul><li><b>표</b>: 최근 주·달 값, 시장 예상치, 예상 대비(첫 발표치 − 예상). 청구는 +면 예상보다 해고가 많았던 것(노동시장에 나쁜 쪽)이다.</li><li><b>청구(주간)</b>: 신규(왼쪽 축)와 4주 평균, 연속(오른쪽 축). 주황 점 = 그 주 예상치.</li><li><b>JOLTS 비율</b>: 채용률·해고율·이직률(취업자 대비 %).</li><li><b>예상 대비(신규 청구)</b>: 주마다 첫 발표치 − 예상. 빨강이 몰리면 시장이 해고 증가를 과소평가하고 있는 것이다.</li></ul><h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>신규 청구 4주 평균이 꾸준히 오르면 노동시장 둔화가 「채용 감소」에서 「해고」 단계로 넘어간 것이다. 금리 인하(또는 인상 중단) 기대가 커지고 경기민감주에는 부담이다.</li><li>채용률이 내려가고 연속 청구가 오르면 실업 기간이 길어지는 것이다. 몇 달 뒤 소비 둔화로 이어지는 경로다.</li><li>이직률이 내려가면 임금 상승세가 꺾이는 쪽이다. 서비스 물가에는 우호적이다.</li></ul><h4>흔한 함정</h4><ul><li>명절이 낀 주(추수감사절·연말)나 7월 자동차 공장 정비 기간은 계절조정이 어려워 크게 튄다.</li><li>일부 주(state)의 제도 변경이나 부정 청구가 숫자를 흔들기도 한다.</li><li>2020년 봄은 신규 청구가 주당 수백만 건이라, 기간을 「전체」로 두면 축이 커져 최근 변화가 안 보인다. 기간 바를 줄여서 본다.</li></ul></div></details>
</section>
<script>window.__CLAIMS__ = __CLAIMSDATA__;</script>
<section class="card" id="ec-pc-card"><div class="card-head"><div><div class="card-title">PCE — CPI·PPI로 근원 PCE 추정 · 실제값 대조</div>
  <div class="card-sub" id="ec-pc-sub">BEA · 월 1회</div></div><div class="card-tools"><div class="seg" id="ec-pc-v"></div></div></div>
  <div id="ec-pc-tbl"></div><div class="mx-box" style="height:320px;margin-top:10px"><canvas id="ec-pc-c"></canvas></div>
  <div class="mx-note" id="ec-pc-note"></div>
  <details class="ec-learn"><summary>PCE가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb"><h4>한 줄 요약</h4><p>개인소비지출(Personal Consumption Expenditures) 물가지수다. <b>연준이 공식 목표(연 2%)로 삼는 물가</b>다. 연준은 2012년부터 이 지수를 기준으로 목표를 명시했다.</p><h4>누가 · 언제</h4><ul><li>미국 상무부 경제분석국(BEA)의 「개인소득·지출」 보고서에 담긴다. 대개 월말 무렵 전월분이 나오고, 발표 시각은 미 동부 08:30 = 한국 21:30 (미국 서머타임이 끝나는 11월 첫 일요일~3월 둘째 일요일 전에는 22:30).</li><li>CPI·PPI보다 늦게 나온다. 그래서 발표 전에 이미 시장 예상치가 꽤 정확하게 맞춰져 있고, 예상을 벗어나는 폭(서프라이즈)은 보통 작다.</li></ul><h4>CPI와 무엇이 다른가</h4><ul><li><b>범위</b>: CPI는 가계가 직접 낸 돈만 본다. PCE는 고용주·정부가 대신 낸 의료비까지 포함한다.</li><li><b>비중</b>: 주거비 비중이 CPI는 약 3분의 1인데 PCE는 약 15%다. 대신 의료 비중이 크다. 그래서 집세가 오르는 시기에는 CPI가 PCE보다 높게 나온다.</li><li><b>계산 방식</b>: PCE는 사람들이 비싸진 물건 대신 싼 물건으로 옮겨 가는 것(대체효과)을 매달 반영한다. 그래서 장기적으로 CPI보다 조금 낮게 나오는 경향이 있다.</li><li><b>재료</b>: 일부 항목은 CPI가 아니라 PPI 숫자를 쓴다. 의료 서비스, 항공료, 금융 서비스 수수료 등이다.</li></ul><h4>숫자 감 잡기</h4><ul><li>근원 PCE MoM 0.17%가 연율 약 2%다. 0.3%가 몇 달 이어지면 연 3.5% 페이스라 연준이 불편해한다.</li><li>같은 보고서에 개인소득·소비지출·저축률도 나온다. 물가뿐 아니라 「소비할 체력이 남아 있나」도 같이 본다.</li></ul><h4>이 카드 읽는 법</h4><ul><li><b>표</b>: 최근 실제값(BEA)과, CPI·PPI는 나왔지만 PCE는 아직 안 나온 달의 <b>추정치</b>를 나란히 놓았다. 「1개월 앞 오차」는 지난 12개월 동안 이 방식이 실제와 평균 몇 %p 틀렸는지다.</li><li><b>추정 방법</b>: 과거 데이터로 「근원 PCE MoM ≈ 상수 + 계수 × (CPI 근원상품·주거비·슈퍼코어, PPI 의료·금융 등 소비자 서비스·항공료)」 회귀식을 맞춘다. 계수는 대략 각 항목이 PCE 안에서 차지하는 무게다.</li><li>이 추정은 월가가 CPI·PPI 직후에 하는 근원 PCE 계산과 같은 아이디어를 단순하게 만든 것이다. 오차가 크면 월가 컨센서스를 우선한다.</li></ul><h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>CPI는 높았는데 PPI 의료·수수료 항목이 낮아서 근원 PCE 추정이 낮게 나오면, 시장은 「연준이 보는 물가는 덜 나쁘다」로 읽는다. 이때 금리 상승 폭이 줄어든다.</li><li>근원 PCE 3개월 연율이 2%대 후반을 넘어 오르는 추세면 금리 인하 기대가 줄어든다. 장기채·성장주에 부담이 되고 달러는 강해지는 쪽이다.</li><li>소비지출은 강한데 저축률이 계속 떨어지면, 지금 소비가 저축을 깎아서 버티는 것이다. 몇 달 뒤 소비 둔화 위험이 커진다.</li></ul><h4>흔한 함정</h4><ul><li>추정치는 CPI·PPI가 다시 계산되는 계절조정 수정(매년 2월)이나 BEA 연례 수정에 흔들린다.</li><li>헤드라인 PCE는 에너지 가격에 크게 움직인다. 연준이 보는 추세는 근원 PCE다.</li></ul></div></details>
</section>
<script>window.__PCE__ = __PCEDATA__;</script>
<section class="card" id="ec-pb-card"><div class="card-head"><div><div class="card-title">잭슨홀 프레임워크 (워시) — PCE 세부 항목 중 3% 넘게 오른 비중 · 기준금리</div>
  <div class="card-sub" id="ec-pb-sub">BEA PCE 세부 항목 · 뉴욕 연은 기준금리</div></div><div class="card-tools"><div class="seg" id="ec-pb-v"></div></div></div>
  <div id="ec-pb-sum" class="card-sub" style="font-size:13px;line-height:1.6"></div>
  <div class="mx-box" style="height:300px;margin-top:8px"><canvas id="ec-pb-c"></canvas></div>
  <div class="mx-box" style="height:150px;margin-top:4px"><canvas id="ec-pb-r"></canvas></div>
  <div class="mx-note" id="ec-pb-note"></div>
  <details class="ec-learn"><summary>워시의 잭슨홀 프레임워크가 뭐고 이 카드는 어떻게 읽나 <span>눌러서 펼치기</span></summary><div class="ec-lb" id="ec-pb-learn"></div></details>
</section>
<script>window.__PB__ = __PBDATA__;</script>
</div>
<div id="tab-risk" hidden>
<div class="mx-bar"><span class="lbl">기간</span><div class="seg" id="rk-presets"></div>
  <div class="range-dates"><input id="rk-d0" class="dinp" inputmode="numeric" aria-label="시작일 입력" title="날짜 입력 후 Enter (예: 2025-06-01, 250601, 6/1)"><span>~</span><input id="rk-d1" class="dinp" inputmode="numeric" aria-label="종료일 입력" title="날짜 입력 후 Enter"><span id="rk-rlab"></span></div>
  <span class="asof" id="rk-asof"></span></div>
<div class="rng" style="margin:-4px 0 14px"><div style="position:absolute;left:0;right:0;top:12px;height:6px;border-radius:3px;background:rgba(151,252,228,.12)"></div><input type="range" id="rk-r0" min="0" step="1" aria-label="시작일"><input type="range" id="rk-r1" min="0" step="1" aria-label="종료일"></div>
<div class="mx-tiles" id="rk-sum"></div>
<div class="rk-grp">① AI 인프라 발행사 — CDS·채권</div>
<section class="card" id="rk-fund-card"><div class="card-head"><div><div class="card-title">빅테크 자금 조달 → 분기별 공모 발행액 vs Capex</div>
  <div class="card-sub" id="rk-fund-sub"></div></div><div class="card-tools"><div class="seg" id="rk-fund-v"></div></div></div>
  <div class="mx-box" style="height:240px"><canvas id="rk-fund-c"></canvas></div>
  <div style="overflow-x:auto"><table class="mx-tbl fund-cal" id="rk-fund-cal"></table></div>
  <div class="fund-det" id="rk-fund-det" hidden></div>
  <div class="rk-sub" style="margin:12px 2px 4px;font-weight:700;color:var(--text)">최근 30일 → 확정 · 가격 확정 · 예정</div>
  <div style="overflow-x:auto"><table class="mx-tbl" id="rk-fund-rec"></table></div>
  <div class="mx-note">채권 = SEC 최종 설명서(424B) 트랜치 합계(외화는 발행일 환율). 사모·대출은 안 들어감(칸을 누르면 현금흐름표 장기 차입 수령액으로 확인). 칸 아래 FCF = 영업활동 현금흐름 − Capex(음수 빨강 = 번 돈보다 많이 씀). 증자 = 현금흐름표 보통주·전환우선주·IPO 수령액(ATM 포함, 분기 $2B 미만은 직원 주식으로 보고 제외), 10-Q 전 분기는 설명서 기준. Capex = 현금흐름표 유형자산 취득. 분기 = 회계분기가 끝나는 달(ORCL은 2·5·8·11월 끝). 칸을 누르면 그 분기 공모 목록. 예정 = SEC 예비 설명서만 있음, 추진·가격 확정 = 뉴스(노션 텔레그램 클리핑, data/manual/funding_news.json).</div></section>
<script>window.__FUND__ = __FUNDDATA__;</script>
<section class="card" id="rk-cds-card"><div class="card-head"><div><div class="card-title">CDS 5Y 추이</div>
  <div class="card-sub" id="rk-cds-sub2">DTCC 공개 체결(on-the-run 5Y, 3·9월 롤) · '비교' = 체결일 값을 앞으로 채운 뒤 5거래일 중앙값·로그축(SoftBank·SpaceX는 범례 클릭으로 켬) · 그룹 보기 점 = 체결 있던 날. 호가 없는 날은 upfront 역산(R=40%) — 수준보다 방향을 볼 것. NBIS·HUT는 체결 없음</div></div><div class="card-tools"><div class="seg" id="rk-cg"></div></div></div>
  <div class="mx-box" style="height:300px"><canvas id="rk-cds"></canvas></div>
  <div class="mx-note" id="rk-cds-pend" hidden></div>
  <div class="mx-note">실선 = 연속 체결 · 점선 = 체결이 없거나 오류로 뺀 날을 건너뛰어 연결(값은 만들지 않음) · ◯ = 직전 수준에서 35% 넘게 급변, 다음 체결로 확인 중. 값 = 그날 신규 5Y 체결의 중앙값, 호가가 없으면 upfront 역산. 출처: <a class="rk-src" href="https://pddata.dtcc.com/ppd/secdashboard" target="_blank" rel="noopener">DTCC SEC 공개 체결↗</a></div></section>
<section class="card"><div class="card-head"><div><div class="card-title">발행사 크레딧 한 장 — 최고 YTM 채권 · CDS</div>
  <div class="card-sub">▼ = 액면가(100) 아래 · 1M Δ = 21거래일 가격 변화 · G-spread = YTM − 같은 만기 국채(근사) · CDS = DTCC 공개 체결(5Y, 2031-12 만기) · 등급에 마우스를 올리면 원문</div></div></div>
  <div id="rk-tbl"></div>
  <div class="mx-note">가격 하락 상당 부분은 금리(10Y 5.09%, 30Y 5.43%) 몫이다. MSFT·GOOGL·AMZN의 '최고 YTM'은 초장기·저쿠폰 듀레이션 효과라 크레딧 신호가 아니다 → 크레딧만 보려면 G-spread·CDS 열을 본다. NBIS는 전환사채라 YTM이 전환옵션을 무시한 값.</div></section>
<section class="card" id="rk-iss-card"><div class="card-head"><div><div class="card-title">발행사별 최고 YTM 채권 가격</div>
  <div class="card-sub">FINRA TRACE 일별 종가(T-1) · 위 기간 바</div></div><div class="card-tools"><div class="seg" id="rk-grp"></div><div class="seg" id="rk-ism"></div></div></div>
  <div class="mx-box" style="height:300px"><canvas id="rk-iss"></canvas></div></section>
<section class="card" id="rk-vol-card"><div class="card-head"><div><div class="card-title">하이퍼스케일러 · AI 반도체 CDS 주간 거래 (DTCC 공개 체결)</div>
  <div class="card-sub" id="rk-vol-sub">신규 체결(NEWT) · 모든 만기 · 주간 합계 · 위 기간 바</div></div><div class="card-tools"><div class="seg" id="rk-vv"></div></div></div>
  <div class="mx-box" style="height:280px"><canvas id="rk-vol"></canvas></div>
  <div class="mx-note">공개 체결은 큰 거래를 '5,000,000+'처럼 상한으로 가려서 내보낸다 → 명목 합계는 <b>최소</b>(하한)이고, 추이는 <b>건수</b>가 더 깨끗하다. Morgan Stanley 집계(주간 수십억 달러)와 절대 수준은 다르다. 출처: DTCC SEC 단일종목 CDS 공개 체결.</div></section>
<div class="rk-grp">② 크레딧 시장 전체 — 스프레드가 올해 고점을 넘는가</div>
<section class="card" id="rk-hy0-card"><div class="card-head"><div><div class="card-title">하이일드 등급별 스프레드 — ICE BofA OAS · 로그축 · 점선 = 올해 고점</div>
  <div class="card-sub" id="rk-hy0-sub"></div></div></div>
  <div class="mx-box" style="height:300px"><canvas id="rk-hyc0"></canvas></div>
  <div class="mx-note">CCC만 혼자 벌어지면 '약한 고리'부터 깨지는 국면, BB·BBB까지 같이 오르면 시장 전체 위험회피. 범례로 켜기: CCC − BBB(양극화 폭)·하이일드 전체·투자등급. 출처 FRED(ICE BofA, 최근 3년만 공개).</div></section>
<section class="card" id="rk-hy1-card"><div class="card-head"><div><div class="card-title">하이일드 − 투자등급 — 위험 프리미엄 폭</div>
  <div class="card-sub" id="rk-hy1-sub"></div></div></div>
  <div class="mx-box" style="height:220px"><canvas id="rk-hyc1"></canvas></div></section>
<section class="card" id="rk-hy-card"><div class="card-head"><div><div class="card-title">하이일드 안의 AI vs 비AI — iShares HYG 보유채권 직접 계산</div>
  <div class="card-sub" id="rk-hy-sub"></div></div></div>
  <div class="mx-box" style="height:300px"><canvas id="rk-hyc"></canvas></div>
  <div class="mx-note" id="rk-hy-contrib"></div>
  <details class="claim-sub" id="rk-hy-ai"></details>
  <div class="mx-note"><b>등급 경계</b>: 투자등급(IG) = S&amp;P·Fitch AAA~<b>BBB-</b> / Moody's Aaa~<b>Baa3</b>. 하이일드(HY) = <b>BB+</b>~D / <b>Ba1</b>~C. BB+는 하이일드 맨 위 — 예: SoftBank BB+(HY 맨 위), Hut 8 River Bend BBB-(IG 맨 아래), CoreWeave B+(HY), Oracle BBB-(IG 경계). BBB-→BB+로 떨어지면(fallen angel) IG만 살 수 있는 기관의 강제 매도로 스프레드가 튄다.<br>
  <b>용어</b>: 스프레드 = 회사채가 같은 만기 미국 국채보다 더 주는 금리(가산금리, bp=0.01%p). 높을수록 시장이 부도 위험을 크게 본다는 뜻. 공식 지수 = ICE BofA 회사채 지수의 가산금리(조기상환 같은 옵션 효과를 뺀 값, FRED에서 받음).<br><b>HY 중 AI − 같은 만기 국채 (FINRA 복원)</b>: iShares 하이일드 ETF(HYG)가 들고 있는 AI 관련 채권 20개를 골라, 채권마다 FINRA에 찍힌 일별 수익률에서 같은 만기 국채 금리를 뺀 뒤 HYG 안 비중(오늘 기준 고정)으로 가중평균. 과거엔 이 채권들이 대부분 미발행이라, 그날 값이 있는 채권이 AI 묶음 비중의 40% 이상인 날만 그림.<br><b>맨 위 최신값(AI·비AI·투자등급)</b>: iShares HYG·LQD가 매일 공개하는 보유채권 파일에서 채권별 수익률 − 같은 만기 국채로 직접 계산. 비AI 선 = (하이일드 전체 − AI 비중×AI) ÷ (1 − AI 비중)으로 추정한 근사치.</div></section>
<div class="rk-grp">③ 시장 체력 · 참고</div>
<section class="card" id="rk-breadth-card"><div class="card-head"><div><div class="card-title">회사채 시장 등락 (FINRA 공식 API)</div>
  <div class="card-sub">TRACE Market Breadth · 5거래일 평균 · 공모 vs 144A · 하이일드 하락 비율이 오르거나 52주 신저가가 신고가보다 많아지면 크레딧 스트레스</div></div><div class="card-tools"><div class="seg" id="rk-bv"></div></div></div>
  <div class="mx-box" style="height:280px"><canvas id="rk-br"></canvas></div></section>
<details class="card mx-links" id="rk-dc-det"><summary>데이터센터 프로젝트 채권 · 백커 익스포저 — SPV 채권 가격과 임차·보증 주체 대비 규모 (눌러서 펼치기)</summary>
<div style="padding:0 4px 10px"><section class="card"><div class="card-head"><div><div class="card-title">데이터센터 프로젝트 채권</div>
  <div class="card-sub">FINRA TRACE 일별 종가(T-1) · 위 기간 바 · 144A 라인 · 백커 대비 = 채권 규모 ÷ 임차·보증 주체 전체 회사채·장기차입</div></div><div class="card-tools"><div class="seg" id="rk-dcg"></div><div class="seg" id="rk-dcm"></div></div></div>
  <div class="mx-box" style="height:320px"><canvas id="rk-dc"></canvas></div><div id="rk-dc-tbl" style="margin-top:10px"></div></section>
<section class="card"><div class="card-head"><div><div class="card-title">백커 익스포저 — 데이터센터 SPV 채권 ÷ 백커 회사채·장기차입</div>
  <div class="card-sub">최신 10-Q·10-K(XBRL) 기준 · SPV 채권은 대부분 백커 장부 밖(공시로 확인된 것만 Fact) · 스폰서 비율이 100% 넘는 건 SPV 발행이 기준일 이후라서</div></div></div><div id="rk-exp"></div></section></div></details>
<details class="card mx-links"><summary>부채 구조 (참고) — CRWV·NBIS·HUT 발행 이력, GPU 담보 여부 · SEC 공시 원문</summary>
  <div style="padding:0 16px 14px" id="rk-debt"></div></details>
</div>
"""

MACRO_JS = r"""
(function(){
'use strict';
var M=window.__MACRO__;
var root=document.getElementById('tab-macro');
if(!M){document.getElementById('mx-main').innerHTML='<section class="card mx-empty">매크로 데이터가 없습니다 — <code>python scripts/macro_data.py</code> 를 먼저 실행하세요.</section>';window.MACRO={show:function(){}};return;}
var D=M.dates,S=M.series,N=D.length;
var css=getComputedStyle(document.documentElement);function cv(n){return css.getPropertyValue(n).trim();}
var COL={text:cv('--text'),dim:cv('--text-dim'),muted:cv('--text-muted'),teal:cv('--hl-teal'),grid:'rgba(151,252,228,.13)',ov:'rgba(200,215,212,.75)'};
var P=['#3987e5','#d95926','#199e70','#c98500','#d55181','#9085e9'];
var WD=['일','월','화','수','목','금','토'];
function dl(s){var d=new Date(s+'T00:00:00');return (+s.slice(5,7))+'/'+(+s.slice(8,10))+'('+WD[d.getDay()]+')';}
function nf(v,d){return Number(v).toLocaleString('ko-KR',{minimumFractionDigits:d,maximumFractionDigits:d});}
function sgn(v,d,u){if(v==null||isNaN(v)) return '–';var s=(v>0?'+':v<0?'−':'±')+nf(Math.abs(v),d)+(u||'');return '<b class="'+(v>0?'mx-up':v<0?'mx-dn':'')+'">'+s+'</b>';}
function ls(k,v){try{if(v===undefined) return localStorage.getItem('krflow.mx.'+k);localStorage.setItem('krflow.mx.'+k,v);}catch(e){return null;}}
function lastI(a){for(var i=a.length-1;i>=0;i--) if(a[i]!=null) return i;return -1;}
function back(a,i,n){var j=i,c=0;while(j>0&&c<n){j--;if(a[j]!=null) c++;}return a[j];}

// ---- 타일: 값 · 1D · 20D · 1년 백분위 (색 없음 — 기준은 Jae가 정하면 켠다) ----
var TILES=[
  {k:'y2',n:'미 2Y',u:'%',dd:'bp',live:'y2',ch:'curve'},
  {k:'y10',n:'미 10Y',u:'%',dd:'bp',live:'y10',ch:'curve'},
  {k:'y30',n:'미 30Y',u:'%',dd:'bp',live:'y30',ch:'curve'},
  {k:'bei10',n:'10Y 명목−TIPS = 인플레이션(BEI)',u:'%',dd:'bp',live:'bei10',ch:'real'},
  {k:'tp10',n:'10Y 텀프리미엄 — 미국 재정우려 등 국채 장기 보유에 대한 프리미엄(ACM)',u:'%',dd:'bp',ch:'tp'},
  {k:'usdkrw',n:'원/달러',u:'원',dd:'pct',dec:1,live:'usdkrw',ch:'krw'},
  {k:'brent',n:'Brent($)',u:'',dd:'pct',dec:2,live:'brent',ch:'brent'}
];
// 실시간 BEI = CNBC 10Y − 10Y TIPS
if(M.live&&M.live.y10&&M.live.real10) M.live.bei10={last:M.live.y10.last-M.live.real10.last,time:M.live.y10.time};
function pctile(a,i,n){var v=a[i],xs=[];for(var j=Math.max(0,i-n+1);j<=i;j++) if(a[j]!=null) xs.push(a[j]);
  var lo=Math.min.apply(null,xs),hi=Math.max.apply(null,xs),below=xs.filter(function(x){return x<v;}).length;
  return {p:Math.round(below/Math.max(1,xs.length-1)*100),lo:lo,hi:hi};}
function delta(t,a,b){if(a==null||b==null) return null;if(t.dd==='bp') return (a-b)*100;if(t.dd==='bpl') return a-b;return (a/b-1)*100;}
function renderTiles(){
  var h=TILES.map(function(t){var a=S[t.k];if(!a) return '';var i=lastI(a);if(i<0) return '';
    var v=a[i],dec=t.dec!=null?t.dec:2,q=pctile(a,i,252),u=t.dd==='pct'?'%':'bp',ud=t.dd==='pct'?2:0;
    var d1=delta(t,v,back(a,i,1)),d20=delta(t,v,back(a,i,20));
    var lv='';if(t.live&&M.live[t.live]&&M.live[t.live].last!=null){var L=M.live[t.live];
      var tm=(L.time||'').slice(5,16).replace('T',' ');lv='실시간 '+nf(L.last,t.u==='%'?3:dec)+(t.u==='%'?'%':'')+' · '+tm+' 현지';}
    var vv=t.u==='bp'?nf(v,0)+'bp':nf(v,dec)+(t.u==='%'?'%':(t.u==='원'?'':''));
    return '<div class="mx-t" data-ch="'+(t.ch||'')+'" title="기준일 '+D[i]+' · 누르면 차트로 이동"><div class="k">'+t.n+' · '+dl(D[i])+'</div><div class="v">'+vv+'</div>'+
      '<div class="d">1D '+sgn(d1,ud,u)+' · 20D '+sgn(d20,ud,u)+'</div>'+
      '<div class="pb"><i style="left:calc('+q.p+'% - 1px)"></i></div>'+
      '<div class="pl"><span>'+nf(q.lo,t.u==='bp'?0:dec)+'</span><span>1년 '+q.p+'%ile</span><span>'+nf(q.hi,t.u==='bp'?0:dec)+'</span></div>'+
      (lv?'<div class="lv">'+lv+'</div>':'')+'</div>';});
  document.getElementById('mx-tiles').innerHTML=h.join('');
  Array.prototype.forEach.call(document.querySelectorAll('#mx-tiles .mx-t[data-ch]'),function(e){e.onclick=function(){var c=document.getElementById('mxc-'+e.dataset.ch);if(c){if(c.classList.contains('cl')) c.querySelector('.cl-btn').click();window.scrollTo(0,c.getBoundingClientRect().top+window.pageYOffset-12);c.classList.add('mx-flash');setTimeout(function(){c.classList.remove('mx-flash');},1200);}};});
}

// ---- 금리 판정 ------------------------------------------------------------
var BK=[['inflation','물가'],['oil','유가·지정학'],['ai','AI주가'],['ai_fund','AI조달'],['fed','연준·고용'],['other','기타(TP·수급)']];
function renderVerdict(){
  var el=document.getElementById('mx-verdict'),dec=M.decomp;
  if(!dec||!dec.rows||!dec.rows.length){el.innerHTML='<div class="card-sub">금리분해 결과 없음</div>';return;}
  var r=dec.rows[dec.rows.length-1];
  var h='<div class="mx-verdict"><span class="tag">'+r.tag+'</span>'+(r.subtag?'<span style="color:var(--text-dim)">'+r.subtag+'</span> · ':'')+
    '미국 '+dl(r.date)+' · 10Y '+sgn(r.d_y10,0,'bp')+' = 실질 '+sgn(r.d_real10,0)+' / BEI '+sgn(r.d_bei10,0)+
    ' · 2Y '+sgn(r.d_y2,0)+' · 30Y '+sgn(r.d_y30,0)+' · Brent '+sgn(r.r_brent,1,'%')+' · SMH−RSP '+sgn(r.r_ai_rel,1,'%p')+'</div>';
  h+='<div class="mx-contrib">'+BK.map(function(b){return '<span>'+b[1]+' '+(r.c[b[0]]==null?'–':(r.c[b[0]]>0?'+':'')+nf(r.c[b[0]],1))+'</span>';}).join('')+'</div>';
  var rows=dec.rows.slice(-10).reverse();
  h+='<div style="overflow-x:auto"><table class="mx-tbl"><thead><tr><th>미국 날짜</th><th class="l">판정</th><th>Δ10Y</th><th>실질</th><th>BEI</th><th>Δ2Y</th><th>Δ30Y</th><th>Brent</th><th>SMH−RSP</th></tr></thead><tbody>'+
    rows.map(function(x){return '<tr><td>'+dl(x.date)+'</td><td class="l">'+x.tag+(x.subtag?' <span style="color:var(--text-muted)">'+x.subtag+'</span>':'')+'</td><td>'+sgn(x.d_y10,0)+'</td><td>'+sgn(x.d_real10,0)+'</td><td>'+sgn(x.d_bei10,0)+'</td><td>'+sgn(x.d_y2,0)+'</td><td>'+sgn(x.d_y30,0)+'</td><td>'+sgn(x.r_brent,1,'%')+'</td><td>'+sgn(x.r_ai_rel,1)+'</td></tr>';}).join('')+'</tbody></table></div>';
  el.innerHTML=h;
}

// ---- 연준 확률 ------------------------------------------------------------
function renderFW(){
  var F=M.fedwatch,box=document.getElementById('mx-fw');
  if(!F||!F.meetings||!F.meetings.length){box.innerHTML='<div class="card-sub">FedWatch 계산 데이터 없음</div>';return;}
  var lo=F.target[0]*100,hi=F.target[1]*100;
  function rng(bp){return nf((lo+(+bp))/100,2)+'~'+nf((hi+(+bp))/100,2)+'%';}
  function lab(bp){bp=+bp;return bp===0?'동결':(bp>0?'인상 +'+bp+'bp':'인하 '+bp+'bp');}
  document.getElementById('mx-fw-sub').innerHTML='CME 사이트는 자동 조회가 막혀(403) 같은 방법론으로 직접 계산 — 연방기금 선물(ZQ, Yahoo 지연시세) + NY Fed EFFR '+nf(F.effr,2)+'%('+F.effr_date.slice(5)+') · 현재 목표 '+nf(F.target[0],2)+'~'+nf(F.target[1],2)+'% · 누적 기준(오늘 대비) · 선물 '+String(F.asof||'').slice(5)+' 종가 · <a href="https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html" target="_blank" rel="noopener" style="color:var(--hl-teal)">CME FedWatch ↗</a>';
  box.innerHTML=F.meetings.map(function(m){var ks=Object.keys(m.dist).sort(function(a,b){return a-b;}),mx=Math.max.apply(null,ks.map(function(k){return m.dist[k];}));
    return '<div><h4>'+dl(m.date)+' FOMC <span style="color:var(--text-muted);font-weight:400">예상 '+nf(m.post,2)+'% (누적 '+(m.chg_bp>0?'+':'')+nf(m.chg_bp,0)+'bp)</span></h4>'+ks.map(function(k){var p=m.dist[k];
      return '<div class="row'+(p===mx?' top':'')+'"><span>'+lab(k)+'</span><div class="bar"><i style="width:'+p+'%"></i></div><span class="n">'+nf(p,0)+'% <span style="color:var(--text-muted)">'+rng(k)+'</span></span></div>';}).join('')+'</div>';}).join('');
}
function renderFed(){
  var box=document.getElementById('mx-fed');
  if(!M.fed||!M.fed.length){box.innerHTML='<div class="card-sub">Kalshi 데이터 없음</div>';return;}
  document.getElementById('mx-fed-sub').innerHTML='KXFEDDECISION · 호가 중간값 · 괄호 = 전일 대비 %p · 조회 '+String(M.asof.fed.date||'').replace('T',' ').slice(0,16)+' KST · <a href="https://kalshi.com/markets/kxfeddecision" target="_blank" rel="noopener" style="color:var(--hl-teal)">Kalshi ↗</a>';
  box.innerHTML=M.fed.map(function(m){var mx=Math.max.apply(null,m.outcomes.map(function(o){return o.p;}));
    return '<div><h4>'+dl(m.date)+' FOMC</h4>'+m.outcomes.map(function(o){var ch=o.prev?o.p-o.prev:null;
      return '<div class="row'+(o.p===mx?' top':'')+'"><span>'+o.label+'</span><div class="bar"><i style="width:'+o.p+'%"></i></div><span class="n">'+nf(o.p,0)+'%'+(ch!=null&&Math.abs(ch)>=1?' ('+(ch>0?'+':'−')+nf(Math.abs(ch),0)+')':'')+'</span></div>';}).join('')+'</div>';}).join('');
}

// ---- 차트 -----------------------------------------------------------------
var W={i0:0,i1:N-1},CH=[];
// 기본으로 켜 둘 회의 = 기준일 이후 가장 가까운 2개. 이미 지난 회의(·그 뒤 회의)는 범례에서 꺼 둔다(클릭하면 켬)
var FW_ASOF=(M.fedwatch&&M.fedwatch.asof)||D[N-1],FW_ON=((M.fedwatch&&M.fedwatch.ledger_meetings)||[]).filter(function(m){return m>=FW_ASOF;}).slice(0,2);
var Y2S=['y2','미 2Y 금리(오른쪽)',true,'y3'],NQS=['nasdaq','나스닥 종합(오른쪽)',true,'y4'];  // 이 카드 한정 보조축 — 기본 꺼짐
var fwViews=(M.fedwatch&&(M.fedwatch.ledger_meetings||[]).length)?[{label:'FedWatch 누적 bp',u:'bp',zero:true,series:M.fedwatch.ledger_meetings.map(function(m){return ['fw_'+m.replace(/-/g,''),dl(m)+' 회의 후',FW_ON.indexOf(m)<0];}).filter(function(x){return S[x[0]];}).concat([Y2S]).concat(S.nasdaq?[NQS]:[])}]:[];
var fedViews=(M.fed||[]).map(function(m,i){return {label:dl(m.date),u:'pp',series:[['fed'+i+'_H0','동결'],['fed'+i+'_H25','인상 25bp'],['fed'+i+'_H26','인상 >25bp'],['fed'+i+'_C25','인하 25bp'],Y2S].concat(S.nasdaq?[NQS]:[])};});
var CHARTS=[
  {id:'fed',ovOff:true,t:'연준 기대 추이 — FedWatch 방식(앞) · Kalshi(뒤)',sub:'FedWatch: 회의 후 예상 금리 − 그날 EFFR(누적 bp), 실행할 때마다 원장(data/fedwatch_ledger.json)에 쌓음 · Kalshi: 회의별 결과 확률(%)',views:fwViews.concat(fedViews)},
  {id:'curve',ovOff:true,t:'미 국채 금리',sub:'재무부 고시(종가) · %',views:[
    {label:'2·5·10·30Y',u:'%',series:[['y2','2Y'],['y5','5Y'],['y10','10Y'],['y30','30Y']]},
    {label:'커브(bp)',u:'bp',series:[['s2s10','2s10s'],['s10s30','10s30s']],zero:true}]},
  {id:'real',ovOff:true,t:'실질금리 vs BEI',sub:'재무부 명목 − 실질(TIPS) 커브 · %',views:[
    {label:'10Y',u:'%',series:[['real10','10Y 실질'],['bei10','10Y BEI']]},
    {label:'5Y',u:'%',series:[['real5','5Y 실질'],['bei5','5Y BEI']]},
    {label:'10Y 명목',u:'%',series:[['y10','10Y 명목'],['real10','10Y 실질']]}]},
  {id:'tp',ovOff:true,t:'텀프리미엄 (NY Fed ACM)',sub:'1영업일 지연 · MacroMicro 차트와 같은 원천 · %',views:[
    {label:'10Y TP',u:'%',series:[['tp10','10Y TP']]},
    {label:'2·5·10Y TP',u:'%',series:[['tp2','2Y TP'],['tp5','5Y TP'],['tp10','10Y TP']]},
    {label:'10Y = 기대경로 + TP',u:'%',series:[['rny10','기대 단기금리 경로'],['tp10','TP']]}]},
  {id:'krw',t:'원/달러',sub:'Yahoo KRW=X 일봉(뉴욕 마감 기준) · 원',views:[{label:'원/달러',u:'원',series:[['usdkrw','원/달러']]}]},
  {id:'brent',t:'Brent 선물',sub:'Yahoo BZ=F 일봉 · $',views:[{label:'Brent',u:'$',series:[['brent','Brent']]}]}
];
function el(t,c,h){var e=document.createElement(t);if(c) e.className=c;if(h!=null) e.innerHTML=h;return e;}
function fmtU(u,v){if(v==null) return '–';if(u==='%') return nf(v,2)+'%';if(u==='bp') return nf(v,0)+'bp';if(u==='pp') return nf(v,0)+'%';if(u==='원') return nf(v,1);if(u==='$') return '$'+nf(v,2);return nf(v,2);}
function cfg(c){var v=c.p.views[c.v],L=D.slice(W.i0,W.i1+1);
  var ds=v.series.map(function(s,j){var ax=s[3]||'y',cl=ax==='y3'?'#c9d1d9':ax==='y4'?'#7C3AED':P[j];return {label:s[1],data:(S[s[0]]||[]).slice(W.i0,W.i1+1),borderColor:cl,backgroundColor:cl,borderWidth:ax==='y3'||ax==='y4'?1.4:2,borderDash:ax==='y3'?[4,3]:ax==='y4'?[1,2]:undefined,pointRadius:0,pointHoverRadius:3,tension:0,spanGaps:true,hidden:!!s[2],yAxisID:ax};});
  if(c.ov&&S.kospi) ds.push({label:'코스피',data:S.kospi.slice(W.i0,W.i1+1),borderColor:COL.ov,backgroundColor:COL.ov,borderWidth:1.2,pointRadius:0,tension:0,spanGaps:true,yAxisID:'y1',order:9});
  return {type:'line',data:{labels:L,datasets:ds},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{display:true,labels:{color:COL.dim,boxWidth:12,boxHeight:3,font:{size:12.5}}},
      tooltip:{backgroundColor:'rgba(6,30,32,.95)',borderColor:'rgba(151,252,228,.25)',borderWidth:1,titleColor:COL.text,bodyColor:COL.text,
        callbacks:{title:function(it){return it.length?'미국 '+it[0].label:'';},label:function(it){return ' '+it.dataset.label+'  '+(it.dataset.yAxisID==='y1'?nf(it.raw,2)+' (같은 날짜 이전 마지막 국내 종가)':it.dataset.yAxisID==='y3'?nf(it.raw,2)+'%':it.dataset.yAxisID==='y4'?nf(it.raw,0):fmtU(v.u,it.raw));}}}},
    scales:{x:{grid:{display:false},ticks:{color:COL.muted,maxRotation:0,autoSkip:true,maxTicksLimit:7,font:{size:12},callback:function(x){var s=this.getLabelForValue(x);return s.slice(2,7).replace('-','.')+(W.i1-W.i0<70?'.'+s.slice(8):'');}}},
      y:{grid:{color:function(g){return v.zero&&g.tick&&g.tick.value===0?'rgba(151,252,228,.3)':COL.grid;}},border:{display:false},ticks:{color:COL.muted,font:{size:12},maxTicksLimit:6,callback:function(x){return fmtU(v.u,x);}}},
      y3:{display:'auto',position:'right',grid:{display:false},border:{display:false},title:{display:true,text:'2Y %',color:COL.muted,font:{size:11}},ticks:{color:'#c9d1d9',font:{size:11},maxTicksLimit:5,callback:function(x){return nf(x,2)+'%';}}},
      y4:{display:'auto',position:'right',grid:{display:false},border:{display:false},title:{display:true,text:'나스닥',color:'#7C3AED',font:{size:11}},ticks:{color:'#7C3AED',font:{size:11},maxTicksLimit:5,callback:function(x){return nf(x,0);}}},
      y1:{display:c.ov&&!!S.kospi,position:'right',grid:{display:false},border:{display:false},ticks:{color:'#B4D6D1',font:{size:11},maxTicksLimit:5,callback:function(x){return nf(x,0);}}}}}};}
function draw(c){if(c.ch) c.ch.destroy();c.ch=new Chart(c.cv,cfg(c));
  if(c.seg) Array.prototype.forEach.call(c.seg.children,function(b,i){b.classList.toggle('on',i===c.v);});}
function build(){var g=document.getElementById('mx-grid');
  CHARTS.forEach(function(p){if(!p.views.length) return;var ok=(p.ovOff?'ovf.':'ov.')+p.id,c={p:p,v:0,ov:p.ovOff?ls(ok)==='1':ls(ok)!=='0'};  // ovOff 카드는 저장 키를 새로 써서 기존 '켬' 기억도 초기화var sv=parseInt(ls('v.'+p.id),10);if(sv>=0&&sv<p.views.length) c.v=sv;
    var r=el('section','card'),hd=el('div','card-head'),tt=el('div');r.id='mxc-'+p.id;tt.appendChild(el('div','card-title',p.t));tt.appendChild(el('div','card-sub',p.sub));hd.appendChild(tt);
    var tl=el('div','card-tools');hd.appendChild(tl);
    if(p.views.length>1){var sg=el('div','seg');p.views.forEach(function(v,i){var b=el('button',null,v.label);b.type='button';b.onclick=function(){c.v=i;ls('v.'+p.id,i);draw(c);};sg.appendChild(b);});
      tl.appendChild(sg);c.seg=sg;}
    var ob=el('button','ov-btn'+(c.ov?' on':''),'코스피');ob.type='button';ob.title='코스피를 회색 선(오른쪽 축)으로 겹치기';
    ob.onclick=function(){c.ov=!c.ov;ls(ok,c.ov?'1':'0');ob.classList.toggle('on',c.ov);draw(c);};tl.appendChild(ob);
    r.appendChild(hd);var bx=el('div','mx-box');c.cv=document.createElement('canvas');bx.appendChild(c.cv);r.appendChild(bx);g.appendChild(r);CH.push(c);});}
var PR=[['1M',1],['3M',3],['6M',6],['1Y',12],['전체',0]];
function setP(m,lab){var i0=0;if(m){var t=new Date(D[N-1]+'T00:00:00');t.setMonth(t.getMonth()-m);var s=t.toISOString().slice(0,10);for(var i=0;i<N;i++) if(D[i]>=s){i0=i;break;}}
  setW(i0,N-1,lab);}
// 기간: 프리셋 · 슬라이더 · 날짜 입력이 모두 이 함수로 모인다
var R0=document.getElementById('mx-r0'),R1=document.getElementById('mx-r1'),MINW=5,RAFW=0;R0.max=R1.max=N-1;
function setW(a,b,lab){W.i0=a;W.i1=b;R0.value=a;R1.value=b;ls('preset',lab||'');
  Array.prototype.forEach.call(document.getElementById('mx-presets').children,function(x){x.classList.toggle('on',x.textContent===lab);});
  document.getElementById('mx-d0').value=D[a].replace(/-/g,'.');document.getElementById('mx-d1').value=D[b].replace(/-/g,'.');
  document.getElementById('mx-rlab').textContent=(b-a+1)+'영업일';drawOv();
  if(SHOWN&&!RAFW){RAFW=1;setTimeout(function(){RAFW=0;CH.forEach(draw);drawDec();},60);}}
function onR(e){var a=+R0.value,b=+R1.value;if(b-a<MINW){if(e.target===R0) a=Math.max(0,b-MINW);else b=Math.min(N-1,a+MINW);}setW(a,b,null);}
R0.addEventListener('input',onR);R1.addEventListener('input',onR);
function pd(t){t=(t||'').trim().replace(/\s/g,'');var m,y,mo,d;
  if((m=t.match(/^(\d{2})(\d{2})(\d{2})$/))){y=2000+ +m[1];mo=+m[2];d=+m[3];}
  else if((m=t.match(/^(\d{4})[-./]?(\d{1,2})[-./]?(\d{1,2})$/))){y=+m[1];mo=+m[2];d=+m[3];}
  else if((m=t.match(/^(\d{2})[-./](\d{1,2})[-./](\d{1,2})$/))){y=2000+ +m[1];mo=+m[2];d=+m[3];}
  else if((m=t.match(/^(\d{1,2})[-./](\d{1,2})$/))){y=+D[N-1].slice(0,4);mo=+m[1];d=+m[2];var c=y+'-'+('0'+mo).slice(-2)+'-'+('0'+d).slice(-2);if(c>D[N-1]) y-=1;}
  else return null;
  if(mo<1||mo>12||d<1||d>31) return null;return y+'-'+('0'+mo).slice(-2)+'-'+('0'+d).slice(-2);}
['mx-d0','mx-d1'].forEach(function(id,k){var inp=document.getElementById(id);
  inp.addEventListener('keydown',function(e){if(e.key!=='Enter') return;var s=pd(inp.value);if(!s){inp.classList.add('bad');return;}inp.classList.remove('bad');
    var a=W.i0,b=W.i1,i;if(k===0){for(i=0;i<N;i++) if(D[i]>=s){a=i;break;}if(b-a<MINW) b=Math.min(N-1,a+MINW);}
    else{for(i=N-1;i>=0;i--) if(D[i]<=s){b=i;break;}if(b-a<MINW) a=Math.max(0,b-MINW);}
    setW(a,b,null);inp.blur();});
  inp.addEventListener('focus',function(){inp.select();});});
function drawOv(){var cv=document.getElementById('mx-ov-c'),w=cv.clientWidth,h=30,dpr=window.devicePixelRatio||1;if(!w) return;
  cv.width=w*dpr;cv.height=h*dpr;var c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,w,h);
  var a=S.y10,mn=Infinity,mx=-Infinity,i;for(i=0;i<N;i++) if(a[i]!=null){mn=Math.min(mn,a[i]);mx=Math.max(mx,a[i]);}
  var xs=function(i){return 6+(w-12)*i/(N-1);},ys=function(v){return h-3-(h-8)*(v-mn)/((mx-mn)||1);};
  c.fillStyle='rgba(151,252,228,.05)';c.fillRect(0,0,w,h);c.fillStyle='rgba(151,252,228,.15)';c.fillRect(xs(W.i0),0,Math.max(2,xs(W.i1)-xs(W.i0)),h);
  c.strokeStyle='rgba(151,252,228,.6)';c.lineWidth=1.2;c.beginPath();var st=false;for(i=0;i<N;i++){if(a[i]==null) continue;if(!st){c.moveTo(xs(i),ys(a[i]));st=true;}else c.lineTo(xs(i),ys(a[i]));}c.stroke();}
window.addEventListener('resize',drawOv);
var SHOWN=false;
var pb=document.getElementById('mx-presets');PR.forEach(function(p){var b=el('button',null,p[0]);b.type='button';b.onclick=function(){setP(p[1],p[0]);};pb.appendChild(b);});
var A=M.asof;function ad(x){return x&&x.date?String(x.date).slice(5,10).replace('-','/')+(x.via==='cache'?'(캐시)':''):'–';}
document.getElementById('mx-asof').textContent='기준 · 재무부 '+ad(A.treasury)+' · ACM '+ad(A.acm)+' · Brent '+ad(A.brent)+' · 원/달러 '+ad(A.usdkrw)+' · 생성 '+M.generated_at.slice(5,16).replace('T',' ');
// ---- 기간 분해: 10Y = 실질+BEI (재무부) / 기대경로+TP (ACM) ----
var DEC=null,DECOV=ls('ovf.dec')==='1',DECM='cum';  // 코스피 겹치기 기본 꺼짐(11/23)
function fNN(a,i,j){for(var k=i;k<=j;k++) if(a[k]!=null) return k;return -1;}
function lNN(a,i,j){for(var k=j;k>=i;k--) if(a[k]!=null) return k;return -1;}
function rel(k){var a=S[k]||[],b=fNN(a,W.i0,W.i1);return a.slice(W.i0,W.i1+1).map(function(v){return (v==null||b<0)?null:Math.round((v-a[b])*1000)/10;});}
function chg(k){var a=S[k]||[],b=fNN(a,W.i0,W.i1),e=lNN(a,W.i0,W.i1);return (b<0||e<0)?null:{v:(a[e]-a[b])*100,d0:D[b],d1:D[e]};}
function drawDec(){
  var y=chg('y10'),r=chg('real10'),be=chg('bei10'),tp=chg('tp10'),rn=chg('rny10'),ay=chg('acmy10');
  function sp(n,x){return '<span>'+n+' '+(x?sgn(x.v,0,'bp'):'–')+'</span>';}
  document.getElementById('mx-dec-sum').innerHTML=
    '<div class="mx-sum"><span style="background:rgba(151,252,228,.12)"><b>재무부 '+(y?dl(y.d0)+'→'+dl(y.d1):'')+'</b></span>'+sp('10Y',y)+sp('= 실질',r)+sp('+ BEI',be)+'</div>'+
    '<div class="mx-sum"><span style="background:rgba(151,252,228,.12)"><b>ACM '+(ay?dl(ay.d0)+'→'+dl(ay.d1):'')+'</b></span>'+sp('10Y(모형)',ay)+sp('= 기대경로',rn)+sp('+ 텀프리미엄',tp)+'</div>';
  var EX=[['10Y 명목','시장에서 보는 10년 국채금리',y],['실질 (TIPS)','인플레이션을 뺀 금리. 돈을 빌리는 진짜 비용',r],['BEI','명목 − 실질. 시장이 예상하는 향후 10년 평균 인플레이션',be],
    ['기대경로 (ACM)','앞으로 10년간 연준 정책금리가 평균 어디쯤일지에 대한 예상',rn],['텀프리미엄 (ACM)','장기채를 들고 있는 대가로 더 받는 몫(재정적자·국채 공급·불확실성)',tp]];
  document.getElementById('mx-dec-exp').innerHTML='<div style="overflow-x:auto"><table class="mx-tbl"><thead><tr><th class="l">지표</th><th class="l">뜻</th><th>기간 변화'+(y?' ('+dl(y.d0)+'→'+dl(y.d1)+')':'')+'</th><th>최신 수준</th></tr></thead><tbody>'+
    EX.map(function(e,j){var k=['y10','real10','bei10','rny10','tp10'][j],a=S[k]||[],li=lNN(a,W.i0,W.i1);return '<tr><td class="l"><b>'+e[0]+'</b></td><td class="l rk-wrap" style="max-width:none">'+e[1]+'</td><td>'+(e[2]?sgn(e[2].v,0,'bp'):'–')+'</td><td>'+(li>=0?nf(a[li],2)+'%':'–')+'</td></tr>';}).join('')+'</tbody></table></div>';
  var L=D.slice(W.i0,W.i1+1);
  var SR=[['y10','10Y 명목',COL.text,2,null],['real10','실질',P[0],1.8,null],['bei10','BEI',P[1],1.8,null],['tp10','텀프리미엄(ACM)',P[2],2.8,null],['rny10','기대경로(ACM)',P[3],1.8,[5,4]]];
  var LV=DECM==='lvl';
  var ds=SR.map(function(x){var o={label:x[1],data:LV?(S[x[0]]||[]).slice(W.i0,W.i1+1):rel(x[0]),borderColor:x[2],backgroundColor:x[2],borderWidth:x[3],pointRadius:0,pointHoverRadius:3,tension:0,spanGaps:true,yAxisID:'y'};if(x[4]) o.borderDash=x[4];return o;});
  var kb=S.kospi?S.kospi[fNN(S.kospi,W.i0,W.i1)]:null;
  if(DECOV&&S.kospi) ds.push({label:'코스피(기간 시작 대비 %)',data:S.kospi.slice(W.i0,W.i1+1).map(function(v){return (v==null||!kb)?null:Math.round((v/kb-1)*1000)/10;}),borderColor:COL.ov,backgroundColor:COL.ov,borderWidth:1.2,pointRadius:0,tension:0,spanGaps:true,yAxisID:'y1',order:9});
  // 오른쪽 축 = 10Y 금리 수준(%). 왼쪽 누적 bp와 같은 스케일(100bp = 1%p)이 되도록 범위를 맞춘다 → 흰 10Y 선은 양쪽 축 모두로 읽힘
  var lo=0,hi=0;ds.forEach(function(d){if(d.yAxisID!=='y') return;d.data.forEach(function(v){if(v!=null){lo=Math.min(lo,v);hi=Math.max(hi,v);}});});
  lo=Math.floor((lo-5)/25)*25;hi=Math.ceil((hi+5)/25)*25;
  var a10=S.y10||[],b10=fNN(a10,W.i0,W.i1),s10=b10>=0?a10[b10]:null;
  ds.forEach(function(d){if(d.yAxisID==='y1') d.yAxisID='y2';});
  if(DEC) DEC.destroy();
  DEC=new Chart(document.getElementById('mx-dec'),{type:'line',data:{labels:L,datasets:ds},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:COL.dim,boxWidth:12,boxHeight:3,font:{size:12.5}}},tooltip:{backgroundColor:'rgba(6,30,32,.95)',borderColor:'rgba(151,252,228,.25)',borderWidth:1,titleColor:COL.text,bodyColor:COL.text,
      callbacks:{title:function(it){return it.length?'미국 '+it[0].label:'';},label:function(it){return ' '+it.dataset.label+'  '+(it.dataset.yAxisID==='y2'?(it.raw>0?'+':'')+nf(it.raw,1)+'%':(LV?nf(it.raw,2)+'%':(it.raw>0?'+':'')+nf(it.raw,0)+'bp'));}}}},
    scales:{x:{grid:{display:false},ticks:{color:COL.muted,maxRotation:0,autoSkip:true,maxTicksLimit:7,font:{size:12},callback:function(x){var s=this.getLabelForValue(x);return s.slice(2,7).replace('-','.')+(W.i1-W.i0<70?'.'+s.slice(8):'');}}},
      y:{min:lo,max:hi,grid:{color:function(g){return g.tick&&g.tick.value===0?'rgba(151,252,228,.3)':COL.grid;}},border:{display:false},title:{display:true,text:LV?'금리 %':'기간 시작 대비 bp',color:COL.muted,font:{size:11}},ticks:{color:COL.muted,font:{size:12},maxTicksLimit:7,callback:function(x){return LV?nf(x,1)+'%':(x>0?'+':'')+nf(x,0)+'bp';}}},
      y1:{display:s10!=null,position:'right',min:s10!=null?s10+lo/100:0,max:s10!=null?s10+hi/100:1,grid:{display:false},border:{display:false},title:{display:true,text:'10Y 금리 %'+(b10>=0?' ('+dl(D[b10])+' '+nf(s10,2)+'% = 0bp)':''),color:'#F2FFFC',font:{size:11}},ticks:{color:'#F2FFFC',font:{size:12},maxTicksLimit:7,callback:function(x){return nf(x,2)+'%';}}},
      y2:{display:false}}}});
}
(function(){var hd=document.querySelector('#mx-dec-card .card-head'),tl=el('div','card-tools');var ob=el('button','ov-btn'+(DECOV?' on':''),'코스피');ob.type='button';ob.title='코스피를 회색 선(오른쪽 축)으로 겹치기';
  ob.onclick=function(){DECOV=!DECOV;ls('ovf.dec',DECOV?'1':'0');ob.classList.toggle('on',DECOV);drawDec();};tl.appendChild(ob);hd.appendChild(tl);})();

renderTiles();renderVerdict();renderFW();renderFed();build();
var pre=ls('preset');var pp=PR.filter(function(p){return p[0]===pre;})[0]||PR[2];setP(pp[1],pp[0]);
window.MACRO={show:function(){drawOv();if(!SHOWN){SHOWN=true;CH.forEach(draw);drawDec();}else CH.forEach(function(c){c.ch&&c.ch.resize();});}};
if(!root.hidden) window.MACRO.show();  // 앱 스크립트가 먼저 매크로 탭을 열었을 때
})();
// ---- 매크로 하위 탭: 금리 발언 tracker | 금리·시장 ----
(function(){
var root=document.getElementById('tab-macro'),fed=document.getElementById('mx-fs'),main=document.getElementById('mx-main'),fr=document.getElementById('mx-fs-frame');
var base=window.MACRO&&window.MACRO.show?window.MACRO.show:function(){};
function ls(k,v){try{if(v===undefined) return localStorage.getItem('krflow.'+k);localStorage.setItem('krflow.'+k,v);}catch(e){return null;}}
var SUB=ls('mxsub')||'fed';
function apply(){fed.hidden=SUB!=='fed';main.hidden=SUB!=='rates';
  Array.prototype.forEach.call(document.querySelectorAll('.mx-subnav [data-mx]'),function(b){var on=b.getAttribute('data-mx')===SUB;b.classList.toggle('active',on);b.setAttribute('aria-selected',on);});
  if(root.hidden) return;
  if(SUB==='fed'){if(!fr.getAttribute('src')) fr.setAttribute('src','fedspeak.html');}else base();}
Array.prototype.forEach.call(document.querySelectorAll('.mx-subnav [data-mx]'),function(b){b.onclick=function(){SUB=b.getAttribute('data-mx');ls('mxsub',SUB);apply();};});
window.MACRO={show:apply};
apply();
})();
"""


FS_JS = r"""
(function(){
'use strict';
// 차트가 있는 모든 카드에 ⛶ 버튼. 섹터 탭처럼 나중에 그려지는 카드도 잡으려고 MutationObserver 로 다시 훑는다.
var SEL='.chart-box,.mx-box,.rank-box,.heat-box';
function close(c){c.classList.remove('fs');document.body.classList.remove('fs-lock');var b=c.querySelector('.fs-btn:not(.cl-btn)');if(b){b.textContent='⛶';b.title='전체화면';}
  setTimeout(function(){window.dispatchEvent(new Event('resize'));},30);}
function open(c){var o=document.querySelector('.card.fs');if(o) close(o);c.classList.add('fs');document.body.classList.add('fs-lock');
  var b=c.querySelector('.fs-btn:not(.cl-btn)');if(b){b.textContent='✕';b.title='닫기 (Esc)';}c.scrollTop=0;
  setTimeout(function(){window.dispatchEvent(new Event('resize'));},30);}
function scan(){Array.prototype.forEach.call(document.querySelectorAll('section.card'),function(c){
  if(c.dataset.fs||!c.querySelector(SEL)) return;var hd=c.querySelector('.card-head');if(!hd) return;c.dataset.fs='1';
  var tl=hd.querySelector(':scope > .card-tools');if(!tl){tl=document.createElement('div');tl.className='card-tools';hd.appendChild(tl);}
  var b=document.createElement('button');b.type='button';b.className='fs-btn';b.textContent='⛶';b.title='전체화면';b.setAttribute('aria-label','차트 전체화면');
  b.onclick=function(){c.classList.contains('fs')?close(c):open(c);};tl.appendChild(b);});}
// 카드 접기: 머리글 오른쪽 ▾ 버튼. 상태는 카드 제목별로 기억
var DEFCL=['rk-breadth-card','card-samsung','card-hynix','card-shhold','card-share','card-futures','card-kospi','card-kosdaq','card-inst','card-index'];  // 기본 접힘(Jae 10/18)
function ckey(c){var t=c.querySelector('.card-title');return 'krflow.cl.'+(c.id||(t?t.textContent.slice(0,40):''));}
function cl(c,on){c.classList.toggle('cl',on);var b=c.querySelector('.cl-btn');if(b){b.textContent=on?'▸':'▾';b.title=on?'펼치기':'접기';}try{localStorage.setItem(ckey(c),on?'1':'0');}catch(e){}
  if(!on) setTimeout(function(){window.dispatchEvent(new Event('resize'));},30);}
function scanCl(){Array.prototype.forEach.call(document.querySelectorAll('section.card'),function(c){
  if(c.dataset.cl) return;var hd=c.querySelector(':scope > .card-head');if(!hd) return;c.dataset.cl='1';
  var tl=hd.querySelector(':scope > .card-tools');if(!tl){tl=document.createElement('div');tl.className='card-tools';hd.appendChild(tl);}
  var b=document.createElement('button');b.type='button';b.className='fs-btn cl-btn';b.textContent='▾';b.title='접기';b.onclick=function(){if(c.classList.contains('fs')){close(c);return;}cl(c,!c.classList.contains('cl'));};tl.appendChild(b);
  var on=null;try{on=localStorage.getItem(ckey(c));}catch(e){}if(on===null) on=DEFCL.indexOf(c.id)>=0?'1':'0';if(on==='1') cl(c,true);});}
scanCl();new MutationObserver(function(){setTimeout(scanCl,120);}).observe(document.body,{childList:true,subtree:true});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){var o=document.querySelector('.card.fs');if(o) close(o);}});
scan();
var t=0;new MutationObserver(function(){if(t) return;t=setTimeout(function(){t=0;scan();},100);}).observe(document.body,{childList:true,subtree:true});
})();
"""

ECON_JS = r"""
(function(){
'use strict';
var M=window.__MACRO__||{},R=M.releases||[];
var WD=['일','월','화','수','목','금','토'];
function dl(s){var d=new Date(s+'T00:00:00');return s.slice(2).replace(/-/g,'.')+'('+WD[d.getDay()]+')';}
var today=new Date(Date.now()+9*3600e3-14*3600e3).toISOString().slice(0,10); // KST 기준 미국 날짜(대략)
var by={};R.forEach(function(x){(by[x.type]=by[x.type]||[]).push(x.date);});
var ORDER=[['CPI','CPI'],['PPI','PPI'],['PCE','PCE(개인소비지출)'],['NFP','고용(NFP)'],['FOMC','FOMC 결정'],['RETAIL','소매판매']];
var h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">지표</th><th>직전 발표</th><th>다음 발표</th><th>그다음</th></tr></thead><tbody>';
ORDER.forEach(function(o){var ds=(by[o[0]]||[]).slice().sort(),prev=null,nx=[];
  ds.forEach(function(d){if(d<today) prev=d;else nx.push(d);});
  h+='<tr><td class="l">'+o[1]+'</td><td>'+(prev?dl(prev):'–')+'</td><td class="next">'+(nx[0]?dl(nx[0]):(ds.length?'–':'일정 미입력'))+'</td><td>'+(nx[1]?dl(nx[1]):'–')+'</td></tr>';});
h+='</tbody></table></div>';
document.getElementById('ec-cal').innerHTML=h;
var fr=document.getElementById('ec-cpi'),loaded=false;
fr.addEventListener('load',function(){try{var b=fr.contentDocument.documentElement;fr.style.height=Math.max(600,b.scrollHeight+20)+'px';}catch(e){}});
// ---- PPI 세부 (scripts/ppi_data.py → data/ppi.json) ----
var P=window.__PPI__,PV=0,PCH=null;try{PV=+(localStorage.getItem('krflow.ec.ppiv')||0);}catch(e){}
function pf(v,d){if(v==null) return '–';var t=Number(v).toFixed(d==null?2:d);if(/^-0\.0+$/.test(t)) t=t.slice(1);return (+t>0?'+':'')+t+'%';}
// ---- 공통: 기간 바(2020-01~) · 시장 예상치(scripts/consensus_data.py → window.__CONS__) ----
var CN=(window.__CONS__||{}).cons||{},ECR={p:'2Y',a:'',b:''};try{var _r=JSON.parse(localStorage.getItem('krflow.ec.range')||'null');if(_r&&_r.p) ECR=_r;}catch(e){}
var ECP=[['6M',6],['1Y',12],['2Y',24],['3Y',36],['5Y',60],['전체',0]];
// 기간 바 → 차트 구간. months = 'YYYY-MM' 또는 주간 'YYYY-MM-DD'(앞 7자리로 비교)
function ecWin(months){var n=months.length,last=months[n-1].slice(0,7),lo,hi;
  if(ECR.p==='custom'&&ECR.a){lo=ECR.a;hi=ECR.b||last;}
  else{var k=0;ECP.forEach(function(x){if(x[0]===ECR.p) k=x[1];});hi=last;
    if(!k) lo='2020-01';else{var y=+last.slice(0,4),mo=+last.slice(5,7)-k+1;while(mo<1){mo+=12;y--;}lo=y+'-'+('0'+mo).slice(-2);}}
  var s=0,e=n-1;while(s<n&&months[s].slice(0,7)<lo) s++;while(e>s&&months[e].slice(0,7)>hi) e--;
  if(s>=n){s=Math.max(0,n-24);e=n-1;}
  return {L:months.slice(s,e+1),cut:function(a){return (a||[]).slice(s,e+1);}};}
function ecO(k,ref){return (CN[k]||{})[ref]||null;}
// 예상치 칸 [예상, 예상 대비]. 실제 = 첫 발표치(a1) 우선, 없으면 own(이 카드 값). u='k' 천 → 만(명·건), 'p' %
function ecC(k,ref,own,u,unit,sign){var o=ecO(k,ref);if(!o||o.f==null) return ['–',''];var a=o.a1!=null?o.a1:own,d=a==null?null:a-o.f;
  if(u==='k'){var mf=function(v,sg){return (v<0?'−':sg&&v>0?'+':'')+(Math.abs(v)/10).toFixed(1)+'만'+(unit||'');};return [mf(o.f,sign),d==null?'–':mf(Math.round(d*10)/10,true)];}
  var t=Math.abs(d==null?0:d).toFixed(o.a1!=null?1:2);
  return [Number(o.f).toFixed(1)+'%',d==null?'–':(+t===0?'0.0':(d>0?'+':'−')+t)+'%p'];}
function ecFoot(ref,keys){var o=null,src={};keys.forEach(function(k){var x=ecO(k,ref);if(x&&x.f!=null){o=o||x;if(x.src) src[x.src]=1;}});
  return '<div class="card-sub" style="margin-top:6px">'+(o?'예상치 = 발표 직전 시장 컨센서스('+Object.keys(src).join(' · ')+(o.rel?' · '+o.rel.slice(5).replace('-','/')+' 발표':'')+') · 예상 대비 = 첫 발표치 − 예상(첫 발표치가 없으면 이 카드 값으로 계산)':'예상치: 이 기준월('+ref+')은 아직 없음')+'</div>';}
function ecPts(k,L,label,color,style){return {type:'line',label:label,data:L.map(function(m){var o=ecO(k,m);return o&&o.f!=null?o.f:null;}),borderColor:color,backgroundColor:color,showLine:false,pointStyle:style||'line',pointRadius:style?5:9,pointBorderWidth:style?1:3,order:0};}
function ecRangeUI(){var sb=document.getElementById('ec-rng');if(!sb) return;sb.innerHTML='';
  ECP.forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(ECR.p===x[0]) b.className='on';b.onclick=function(){ECR={p:x[0],a:'',b:''};ecSave();};sb.appendChild(b);});
  var a=document.getElementById('ec-r0'),b=document.getElementById('ec-r1');a.value=ECR.p==='custom'?ECR.a:'';b.value=ECR.p==='custom'?(ECR.b||''):'';
  a.onchange=b.onchange=function(){if(!a.value) return;ECR={p:'custom',a:a.value,b:b.value||''};ecSave();};}
function ecSave(){try{localStorage.setItem('krflow.ec.range',JSON.stringify(ECR));}catch(e){}ecRangeUI();if(P) ppiDraw();if(RT) rtDraw();if(EM) emDraw();if(CL) clDraw();if(PC) pcDraw();}
var PK=[['ppi_mom','ppi_yoy'],['ppi_core_mom','ppi_core_yoy'],['ppi_xfet_mom','ppi_xfet_yoy']];
function ppiTable(){var i=P.months.length-1,ref=P.latest,h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">'+P.latest+' (계절조정 MoM · 원계열 YoY)</th><th>MoM</th><th>예상</th><th>예상 대비</th><th>직전 MoM</th><th>YoY</th><th>예상 YoY · 대비</th><th>3개월 연율</th></tr></thead><tbody>';
  P.head.forEach(function(r,j){var sub=/^ /.test(r.ko),k=PK[j],c1=k?ecC(k[0],ref,r.mom[i],'p'):['',''],c2=k?ecC(k[1],ref,r.yoy[i],'p'):['',''];
    h+='<tr><td class="l" style="'+(sub?'padding-left:22px;color:var(--text-dim)':'font-weight:700')+'">'+r.ko.trim()+'</td><td><b>'+pf(r.mom[i])+'</b></td><td>'+c1[0]+'</td><td><b>'+c1[1]+'</b></td><td>'+pf(r.mom[i-1])+'</td><td>'+pf(r.yoy[i],1)+'</td><td>'+(c2[0]===''||c2[0]==='–'?c2[0]:c2[0]+' · <b>'+c2[1]+'</b>')+'</td><td>'+pf(r.ann3[i],1)+'</td></tr>';});
  document.getElementById('ec-ppi-tbl').innerHTML=h+'</tbody></table></div>'+ecFoot(ref,['ppi_mom','ppi_core_mom','ppi_yoy']);}
function ppiDraw(){if(!P) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'},W=ecWin(P.months),L=W.L,cut=W.cut;
  var sb=document.getElementById('ec-ppi-v');sb.innerHTML='';[['MoM·YoY 추이',0],['파이프라인 YoY',1],['유통마진 MoM',2]].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(x[1]===PV) b.className='on';b.onclick=function(){PV=x[1];try{localStorage.setItem('krflow.ec.ppiv',PV);}catch(e){}ppiDraw();};sb.appendChild(b);});
  var ds,y2=false,note;
  if(PV===0){var H=P.head[0],K=P.head[1];y2=true;
    ds=[{type:'bar',label:'헤드라인 MoM',data:cut(H.mom),backgroundColor:'rgba(232,130,58,.7)',yAxisID:'y'},{type:'bar',label:'근원(식품·에너지 제외) MoM',data:cut(K.mom),backgroundColor:'rgba(57,135,229,.7)',yAxisID:'y'},
        {type:'line',label:'헤드라인 YoY',data:cut(H.yoy),borderColor:'#e8823a',pointRadius:0,borderWidth:2,yAxisID:'y2'},{type:'line',label:'근원 YoY',data:cut(K.yoy),borderColor:'#3987e5',pointRadius:0,borderWidth:2,yAxisID:'y2'},ecPts('ppi_mom',L,'예상 MoM(헤드라인)','#F2FFFC')];
    note='막대 = 전월 대비(계절조정, 왼쪽 축) · 선 = 전년 대비(원계열, 오른쪽 축). 근원 = 최종수요에서 식품·에너지 제외(WPSFD49104).';}
  else if(PV===1){var col=['#d55181','#e8823a','#d4a72c','#2aa58a','#F2FFFC'];
    ds=P.pipe.map(function(r,j){return {type:'line',label:r.ko,data:cut(r.yoy),borderColor:col[j%col.length],backgroundColor:col[j%col.length],pointRadius:0,borderWidth:j===P.pipe.length-1?2.6:1.8};});
    note='원자재 → 중간재 → 최종재 → 소비자물가 순서로 YoY. 위 단계가 오르고 아래 단계가 따라오지 않으면 「아직 전이 안 됨」(기업이 떠안거나 시차). 마지막 선 = CPI 근원상품(SACL1E).';}
  else{ds=P.margin.map(function(r,j){return {type:'bar',label:r.ko,data:cut(r.mom),backgroundColor:j?'rgba(42,165,138,.7)':'rgba(212,167,44,.75)'};});
    note='무역서비스 PPI = 도·소매 유통마진(판매가 − 매입가). 오르면 유통업체가 마진을 넓힌 것(물가 전가), 내리면 떠안은 것.';}
  document.getElementById('ec-ppi-sub').textContent='BLS wp.data.22.FD-ID · 기준월 '+P.latest+' · 원자료 갱신 '+(P.bls_last_modified||'').replace(' GMT','').slice(5,16);
  document.getElementById('ec-ppi-note').textContent=note;
  if(PCH) PCH.destroy();
  PCH=new Chart(document.getElementById('ec-ppi-c'),{type:'bar',data:{labels:L.map(function(m){return m.slice(2).replace('-','.');}),datasets:ds},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:function(it){return ' '+it.dataset.label+'  '+pf(it.raw);}}}},
    scales:{x:{grid:{display:false},ticks:{color:C.muted,maxRotation:0,autoSkip:true,maxTicksLimit:12}},y:{grid:{color:C.grid},ticks:{color:C.muted,callback:function(v){return v+'%';}}},
      y2:{display:y2,position:'right',grid:{display:false},ticks:{color:C.muted,callback:function(v){return v+'%';}}}}}});}
if(P){ppiTable();}else{document.getElementById('ec-ppi-tbl').innerHTML='<div class="card-sub">PPI 데이터 없음 — scripts/ppi_data.py 실행 필요</div>';}
// ---- 소매판매 세부 (scripts/retail_data.py → data/retail.json) ----
var RT=window.__RETAIL__,RV=0,RCH=null;try{RV=+(localStorage.getItem('krflow.ec.rtv')||0);}catch(e){}
var RK=['rs_mom','rs_xauto',null,'rs_xautogas','rs_ctrl'];
function rtTable(){var i=RT.months.length-1,ref=RT.latest,h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">'+RT.latest+' (계절조정 판매액 기준)</th><th>MoM</th><th>예상</th><th>예상 대비</th><th>직전 MoM</th><th>YoY</th><th>3개월 연율</th></tr></thead><tbody>';
  RT.head.forEach(function(r,j){var c1=RK[j]?ecC(RK[j],ref,r.mom[i],'p'):['–',''];h+='<tr><td class="l" style="'+(j===0||j===4?'font-weight:700':'padding-left:22px;color:var(--text-dim)')+'">'+r.ko+(j===4?' <span class="rk-sub">(전체 − 자동차·건축자재·주유소·음식점)</span>':'')+'</td><td><b>'+pf(r.mom[i])+'</b></td><td>'+c1[0]+'</td><td><b>'+c1[1]+'</b></td><td>'+pf(r.mom[i-1])+'</td><td>'+pf(r.yoy[i],1)+'</td><td>'+pf(r.ann3[i],1)+'</td></tr>';});
  var rv=RT.revision&&RT.revision.rows&&RT.revision.rows.length?'수정: '+RT.revision.rows.map(function(x){return x.month.slice(2).replace('-','.')+' '+pf(x.prev)+' → '+pf(x.now);}).join(', '):'';
  document.getElementById('ec-rt-tbl').innerHTML=h+'</tbody></table></div>'+(rv?'<div class="card-sub" style="margin-top:4px">'+rv+'</div>':'')+ecFoot(ref,['rs_mom','rs_ctrl']);}
function rtDraw(){if(!RT) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'},W=ecWin(RT.months),L=W.L,cut=W.cut,i=RT.months.length-1;
  var sb=document.getElementById('ec-rt-v');sb.innerHTML='';[['MoM 추이',0],['업종 기여(최근월)',1],['주유소 가격 vs 물량',2]].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(x[1]===RV) b.className='on';b.onclick=function(){RV=x[1];try{localStorage.setItem('krflow.ec.rtv',RV);}catch(e){}rtDraw();};sb.appendChild(b);});
  var type='bar',labels=L.map(function(m){return m.slice(2).replace('-','.');}),ds,idx='x',note;
  if(RV===0){ds=[{label:'헤드라인',data:cut(RT.head[0].mom),backgroundColor:'rgba(232,130,58,.7)'},{label:'컨트롤그룹',data:cut(RT.head[4].mom),backgroundColor:'rgba(57,135,229,.75)'},{type:'line',label:'주유소 제외',data:cut(RT.head[2].mom),borderColor:'#2aa58a',pointRadius:2,borderWidth:1.6},ecPts('rs_mom',L,'예상(헤드라인)','#F2FFFC'),ecPts('rs_ctrl',L,'예상(컨트롤그룹)','#9db3b0','rectRot')];
    note='헤드라인과 컨트롤그룹(GDP 소비 계산에 들어가는 묶음)이 갈리면 자동차·주유소·음식점 같은 변동 큰 항목이 헤드라인을 끌고 간 것.';}
  else if(RV===1){var cs=RT.cats.slice().sort(function(a,b){return (b.contrib[i]||0)-(a.contrib[i]||0);});idx='y';labels=cs.map(function(c){return c.ko+' ('+c.share+'%)';});
    ds=[{label:RT.latest+' 전체 MoM 기여(%p)',data:cs.map(function(c){return c.contrib[i];}),backgroundColor:cs.map(function(c){return (c.contrib[i]||0)>=0?'rgba(240,117,106,.75)':'rgba(120,170,255,.75)';})}];
    note='막대 = 업종 증가액 ÷ 전월 전체 판매액(%p). 13개 업종 합 = 헤드라인 MoM '+pf(RT.head[0].mom[i])+'. 괄호 = 전체에서 차지하는 비중.';}
  else{var G=RT.gas||{};type='line';ds=[{type:'bar',label:'주유소 판매액 MoM',data:cut(G.sales_mom||[]),backgroundColor:'rgba(212,167,44,.7)'},{label:'CPI 자동차 연료 MoM(가격)',data:cut(G.cpi_mom||[]),borderColor:'#d55181',pointRadius:2,borderWidth:1.8},{label:'물량 역산 MoM',data:cut(G.vol_mom||[]),borderColor:'#F2FFFC',pointRadius:2,borderWidth:2.2}];
    note='물량 역산 = 판매액 ÷ 기름값. 판매액이 늘어도 물량이 줄면 「기름값이 끌어올린 매출」. 주유소 매출엔 편의점 상품이 섞여 있어 근사(EIA 휘발유 공급량과 교차 확인 필요).';}
  document.getElementById('ec-rt-sub').textContent='Census MARTS 계절조정 · 기준월 '+RT.latest+' · 받은 날 '+RT.fetched;
  document.getElementById('ec-rt-note').textContent=note;
  if(RCH) RCH.destroy();
  RCH=new Chart(document.getElementById('ec-rt-c'),{type:type,data:{labels:labels,datasets:ds},options:{indexAxis:idx,responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:function(it){return ' '+it.dataset.label+'  '+(RV===1?(it.raw>0?'+':'')+Number(it.raw).toFixed(2)+'%p':pf(it.raw));}}}},
    scales:{x:{grid:{display:idx==='y',color:C.grid},ticks:{color:C.muted,maxRotation:0,autoSkip:idx==='x',maxTicksLimit:12}},y:{grid:{color:C.grid,display:idx==='x'},ticks:{color:C.muted,autoSkip:false}}}}});}
if(RT){rtTable();}else{document.getElementById('ec-rt-tbl').innerHTML='<div class="card-sub">소매판매 데이터 없음 — scripts/retail_data.py 실행 필요(.env CENSUS_KEY)</div>';}
// ---- 고용 세부 (scripts/emp_data.py → data/emp.json) ----
var EM=window.__EMP__,EV=0,ECH=null;try{EV=+(localStorage.getItem('krflow.ec.emv')||0);}catch(e){}
function man(v){return v==null?'–':(v>0?'+':v<0?'−':'')+(Math.abs(v)/10).toFixed(1)+'만';}
function emTable(){var i=EM.months.length-1,c=EM.cps,pr=EM.prelim.indexOf(EM.latest)>=0?' <span class="prov-tag">잠정</span>':'';
  var ref=EM.latest,ce=function(k,own,u){return ecC(k,ref,own,u,u==='k'?' 명':'',true);};
  var row=function(k,a,b,cc,dd,bold,cs){cs=cs||['',''];return '<tr><td class="l" style="'+(bold?'font-weight:700':'padding-left:22px;color:var(--text-dim)')+'">'+k+'</td><td><b>'+a+'</b></td><td>'+cs[0]+'</td><td><b>'+cs[1]+'</b></td><td>'+b+'</td><td>'+cc+'</td><td>'+dd+'</td></tr>';};
  var lv=function(a,d){return a[i]==null?'–':Number(a[i]).toFixed(d==null?1:d)+'%';},lp=function(a,d){return a[i-1]==null?'–':Number(a[i-1]).toFixed(d==null?1:d)+'%';},dl=function(a){return a[i]==null||a[i-1]==null?'–':((a[i]-a[i-1])>0?'+':'')+(a[i]-a[i-1]).toFixed(1)+'%p';};
  var h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">'+EM.latest+pr+'</th><th>이번 달</th><th>예상치</th><th>예상 대비</th><th>직전 달</th><th>3개월 평균 / 변화</th><th>비고</th></tr></thead><tbody>';
  var rv=EM.revision&&EM.revision.rows&&EM.revision.rows.length?'직전 2개월 수정 '+man(EM.revision.sum)+' 명':'수정치: 다음 발표부터 기록';
  h+=row('비농업 고용 증감',man(EM.nfp[i])+' 명',man(EM.nfp[i-1])+' 명',man(EM.nfp_avg3[i])+' 명',rv,true,ce('nfp',EM.nfp[i],'k'));
  h+=row('민간 고용 증감',man(EM.private[i])+' 명',man(EM.private[i-1])+' 명','','',false,ce('private',EM.private[i],'k'));
  h+=row('실업률',lv(c.ur),lp(c.ur),dl(c.ur),'U-6(광의) '+lv(c.u6)+' ('+dl(c.u6)+')',true,ce('ur',c.ur[i],'p'));
  h+=row('경제활동참가율',lv(c.lfpr),lp(c.lfpr),dl(c.lfpr),'',false);
  h+=row('핵심연령(25~54) 고용률',lv(c.epop),lp(c.epop),dl(c.epop),'실업률보다 노동시장 체력을 덜 왜곡',false);
  h+=row('시간당 임금 MoM',pf(EM.ahe_mom[i]),pf(EM.ahe_mom[i-1]),'','',true,ce('ahe_mom',EM.ahe_mom[i],'p'));
  h+=row('시간당 임금 YoY',pf(EM.ahe_yoy[i],1),pf(EM.ahe_yoy[i-1],1),'','',false,ce('ahe_yoy',EM.ahe_yoy[i],'p'));
  h+=row('실질 시간당 임금 YoY',pf(EM.real_yoy[i],1),pf(EM.real_yoy[i-1],1),'','명목 임금 − 물가(1982-84 달러)',false);
  h+=row('주당 근로시간',EM.hours[i]==null?'–':EM.hours[i].toFixed(1)+'시간',EM.hours[i-1]==null?'–':EM.hours[i-1].toFixed(1)+'시간','','',false);
  h+='</tbody></table></div>'+ecFoot(ref,['nfp','private','ur','ahe_mom','ahe_yoy']);
  document.getElementById('ec-em-tbl').innerHTML=h;}
function emDraw(){if(!EM) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'},W=ecWin(EM.months),L=W.L,cut=W.cut,i=EM.months.length-1;
  var sb=document.getElementById('ec-em-v');sb.innerHTML='';[['고용 증감',0],['예상 대비',4],['실업률·U-6',1],['임금 YoY',2],['업종별(최근월)',3]].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(x[1]===EV) b.className='on';b.onclick=function(){EV=x[1];try{localStorage.setItem('krflow.ec.emv',EV);}catch(e){}emDraw();};sb.appendChild(b);});
  var type='bar',labels=L.map(function(m){return m.slice(2).replace('-','.');}),ds,idx='x',note,fmt=function(v){return man(v)+' 명';},y2=false;
  if(EV===0){ds=[{label:'비농업 고용 증감',data:cut(EM.nfp),backgroundColor:cut(EM.nfp).map(function(v){return (v||0)>=0?'rgba(42,165,138,.75)':'rgba(240,117,106,.75)';})},{type:'line',label:'3개월 평균',data:cut(EM.nfp_avg3),borderColor:'#F2FFFC',pointRadius:0,borderWidth:2},{type:'line',label:'민간',data:cut(EM.private),borderColor:'#3987e5',pointRadius:2,borderWidth:1.4},ecPts('nfp',L,'예상치(NFP)','#e8823a')];
    note='막대 = 전월 대비 고용 증감(천 명 → 만 명 표시). 최근 두 달은 잠정이라 다음 두 번의 발표에서 수정된다.';}
  else if(EV===4){var sp=function(k){return L.map(function(m){var o=ecO(k,m);return o&&o.f!=null&&o.a1!=null?Math.round((o.a1-o.f)*10)/10:null;});},sn=sp('nfp');
    ds=[{label:'NFP 첫 발표 − 예상',data:sn,backgroundColor:sn.map(function(v){return (v||0)>=0?'rgba(42,165,138,.75)':'rgba(240,117,106,.75)';})},{type:'line',label:'민간 첫 발표 − 예상',data:sp('private'),borderColor:'#3987e5',backgroundColor:'#3987e5',pointRadius:2,borderWidth:1.4}];
    var se=sn.filter(function(v){return v!=null;}),up=se.filter(function(v){return v>0;}).length;
    note='막대 = 그달 첫 발표치 − 발표 직전 시장 예상(Investing). 초록 = 예상보다 좋았음. 표시 구간 '+se.length+'번 중 '+up+'번 상회'+(se.length?', 평균 '+man(Math.round(se.reduce(function(s,v){return s+v;},0)/se.length*10)/10)+' 명':'')+'. 첫 발표치 기준이라 나중 수정은 반영 안 됨(수정은 표의 「직전 2개월 수정」).';}
  else if(EV===1){type='line';fmt=function(v){return v==null?'–':v.toFixed(1)+'%';};y2=true;
    ds=[{label:'실업률',data:cut(EM.cps.ur),borderColor:'#e8823a',pointRadius:2,borderWidth:2.2,yAxisID:'y'},{label:'U-6(광의 실업률)',data:cut(EM.cps.u6),borderColor:'#d55181',pointRadius:0,borderWidth:1.6,yAxisID:'y2'},{label:'핵심연령 고용률',data:cut(EM.cps.epop),borderColor:'#2aa58a',pointRadius:0,borderWidth:1.6,yAxisID:'y2',hidden:true}];
    note='왼쪽 축 = 실업률, 오른쪽 축 = U-6(시간제 원하는 사람·구직 단념자 포함)·핵심연령 고용률(범례로 켬). 출처 FRED(BLS 가계조사).';}
  else if(EV===2){type='line';fmt=function(v){return pf(v,2);};
    ds=[{label:'시간당 임금 YoY(명목)',data:cut(EM.ahe_yoy),borderColor:'#e8823a',pointRadius:0,borderWidth:2},{label:'실질 시간당 임금 YoY',data:cut(EM.real_yoy),borderColor:'#F2FFFC',pointRadius:0,borderWidth:2},{type:'bar',label:'시간당 임금 MoM',data:cut(EM.ahe_mom),backgroundColor:'rgba(57,135,229,.5)'}];
    note='실질 임금 YoY가 0 아래로 내려가면 물가가 임금보다 빨리 올라 실질 구매력이 줄어드는 것 → 소비 둔화 경로.';}
  else{var is=EM.ind.filter(function(r){return r.code!=='CES0500000001';});idx='y';labels=is.map(function(r){return r.ko.trim();});
    ds=[{label:EM.latest+' 증감',data:is.map(function(r){return r.chg[i];}),backgroundColor:is.map(function(r){return (r.chg[i]||0)>=0?'rgba(42,165,138,.75)':'rgba(240,117,106,.75)';})},{label:'3개월 평균',data:is.map(function(r){var a=r.chg.slice(-3);return a.indexOf(null)>=0?null:Math.round((a[0]+a[1]+a[2])/3*10)/10;}),backgroundColor:'rgba(157,179,176,.45)'}];
    note='업종별 고용 증감(계절조정). 임시직(temp help)은 경기 선행 성격 — 줄면 기업이 먼저 사람을 덜 쓰기 시작한 것.';}
  document.getElementById('ec-em-sub').textContent='BLS 사업체조사(CES) + FRED 가계조사 · 기준월 '+EM.latest+(EM.prelim.length?' (잠정 '+EM.prelim.map(function(m){return m.slice(5);}).join('·')+'월)':'')+' · 받은 날 '+EM.fetched;
  document.getElementById('ec-em-note').textContent=note;
  if(ECH) ECH.destroy();
  ECH=new Chart(document.getElementById('ec-em-c'),{type:type,data:{labels:labels,datasets:ds},options:{indexAxis:idx,responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:function(it){return ' '+it.dataset.label+'  '+fmt(it.raw);}}}},
    scales:{x:{grid:{display:idx==='y',color:C.grid},ticks:{color:C.muted,maxRotation:0,autoSkip:idx==='x',maxTicksLimit:12}},y:{grid:{color:C.grid,display:idx==='x'},ticks:{color:C.muted,autoSkip:false}},
      y2:{display:y2,position:'right',grid:{display:false},ticks:{color:C.muted}}}}});}
if(EM){emTable();}else{document.getElementById('ec-em-tbl').innerHTML='<div class="card-sub">고용 데이터 없음 — scripts/emp_data.py 실행 필요</div>';}
// ---- 실업수당 청구 · JOLTS (scripts/claims_data.py → data/claims.json) ----
var CL=window.__CLAIMS__,CLV=0,CLCH=null;try{CLV=+(localStorage.getItem('krflow.ec.clv')||0);}catch(e){}
function lastIx(a){for(var j=a.length-1;j>=0;j--) if(a[j]!=null) return j;return -1;}
function m10(v,u){return v==null?'–':(v/10).toFixed(1)+'만'+(u||'');}
function avgN(a,j,n){var s=0;for(var t=j-n+1;t<=j;t++){if(t<0||a[t]==null) return null;s+=a[t];}return s/n;}
function clTable(){var W=CL.weeks,iw=lastIx(CL.icsa),ic=lastIx(CL.ccsa),M=CL.months,jm=lastIx(CL.hires),wl=function(d){return d.slice(2).replace(/-/g,'.');};
  var row=function(k,a,c,b,d,e,bold){return '<tr><td class="l" style="'+(bold?'font-weight:700':'padding-left:22px;color:var(--text-dim)')+'">'+k+'</td><td><b>'+a+'</b></td><td>'+c[0]+'</td><td><b>'+c[1]+'</b></td><td>'+b+'</td><td>'+d+'</td><td>'+e+'</td></tr>';};
  var rt=function(v){return v==null?'–':v.toFixed(1)+'%';},none=['',''];
  var h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">지표</th><th>최근</th><th>예상치</th><th>예상 대비</th><th>직전</th><th>평균</th><th>1년 전</th></tr></thead><tbody>';
  h+=row('신규 청구 <span class="rk-sub">주 '+wl(W[iw])+' 마감</span>',m10(CL.icsa[iw],' 건'),ecC('icsa',W[iw],CL.icsa[iw],'k',' 건'),m10(CL.icsa[iw-1],' 건'),m10(CL.ic4w[iw],' 건')+' (4주)',m10(CL.icsa[iw-52],' 건'),true);
  h+=row('연속 청구 <span class="rk-sub">주 '+wl(W[ic])+' 마감</span>',m10(CL.ccsa[ic],' 건'),ecC('ccsa',W[ic],CL.ccsa[ic],'k',' 건'),m10(CL.ccsa[ic-1],' 건'),m10(avgN(CL.ccsa,ic,4),' 건')+' (4주)',m10(CL.ccsa[ic-52],' 건'),true);
  h+=row('JOLTS 구인 건수 <span class="rk-sub">'+M[jm]+'</span>',m10(CL.openings[jm],' 건'),ecC('jolts_open',M[jm],CL.openings[jm],'k',' 건'),m10(CL.openings[jm-1],' 건'),m10(avgN(CL.openings,jm,3),' 건')+' (3개월)',m10(CL.openings[jm-12],' 건'),false);
  [['채용률','hires','신규 채용 ÷ 취업자'],['해고율','layoffs','해고(layoffs & discharges) ÷ 취업자'],['자발적 이직률','quits','스스로 그만둔 사람 ÷ 취업자 — 임금 압력 선행'],['구인율','open_rate','구인 ÷ (취업자 + 구인)']].forEach(function(r,j){var a=CL[r[1]];
    h+=row(r[0]+' <span class="rk-sub">'+r[2]+'</span>',rt(a[jm]),none,rt(a[jm-1]),rt(avgN(a,jm,3))+' (3개월)',rt(a[jm-12]),j<2);});
  var nx=Object.keys(CN.icsa||{}).filter(function(d){return d>W[iw]&&CN.icsa[d].f!=null;}).sort()[0],nc=Object.keys(CN.ccsa||{}).filter(function(d){return d>W[ic]&&CN.ccsa[d].f!=null;}).sort()[0];
  var nt=nx?'다음 발표 예상('+CN.icsa[nx].rel.slice(5).replace('-','/')+'): 신규 '+m10(CN.icsa[nx].f,' 건')+' (주 '+wl(nx)+')'+(nc?' · 연속 '+m10(CN.ccsa[nc].f,' 건')+' (주 '+wl(nc)+')':''):'';
  document.getElementById('ec-cl-tbl').innerHTML=h+'</tbody></table></div>'+ecFoot(W[iw],['icsa'])+(nt?'<div class="card-sub">'+nt+'</div>':'');}
function clDraw(){if(!CL) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'};
  var sb=document.getElementById('ec-cl-v');sb.innerHTML='';[['청구(주간)',0],['JOLTS 비율',1],['예상 대비(신규 청구)',2]].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(x[1]===CLV) b.className='on';b.onclick=function(){CLV=x[1];try{localStorage.setItem('krflow.ec.clv',CLV);}catch(e){}clDraw();};sb.appendChild(b);});
  var W,L,ds,type='line',note,fmt=function(v){return m10(v,' 건');},y2=false,yt=function(v){return (v/10)+'만';};
  if(CLV===1){W=ecWin(CL.months);L=W.L;fmt=function(v){return v==null?'–':v.toFixed(1)+'%';};yt=function(v){return v+'%';};
    ds=[{label:'채용률',data:W.cut(CL.hires),borderColor:'#2aa58a',pointRadius:0,borderWidth:2.2},{label:'해고율',data:W.cut(CL.layoffs),borderColor:'#f0756a',pointRadius:0,borderWidth:2.2},
        {label:'자발적 이직률',data:W.cut(CL.quits),borderColor:'#3987e5',pointRadius:0,borderWidth:1.8},{label:'구인율',data:W.cut(CL.open_rate),borderColor:'#d4a72c',pointRadius:0,borderWidth:1.6,hidden:true}];
    note='JOLTS(월간, 계절조정, 취업자 대비 %). 채용률이 내려가는데 해고율이 그대로면 「안 뽑고 안 자르는」 시장 → 실업률은 버텨도 일자리를 잃은 사람은 재취업이 어려움. 구인율은 범례로 켬. 최신 '+CL.months[lastIx(CL.hires)]+'(기준월 약 5주 뒤 발표).';}
  else if(CLV===2){W=ecWin(CL.weeks);L=W.L;type='bar';
    var sv=L.map(function(d){var o=ecO('icsa',d);return o&&o.f!=null&&o.a1!=null?Math.round((o.a1-o.f)*10)/10:null;});
    ds=[{label:'신규 청구 첫 발표 − 예상',data:sv,backgroundColor:sv.map(function(v){return (v||0)>0?'rgba(240,117,106,.75)':'rgba(42,165,138,.75)';})}];
    fmt=function(v){return v==null?'–':(v>0?'+':v<0?'−':'')+(Math.abs(v)/10).toFixed(1)+'만 건';};yt=function(v){return (v/10)+'만';};
    var se=sv.filter(function(v){return v!=null;}),up=se.filter(function(v){return v>0;}).length;
    note='막대 = 그 주 신규 청구 첫 발표치 − 발표 직전 시장 예상(Investing). 빨강 = 예상보다 청구가 많았음(노동시장에 나쁜 쪽). 표시 구간 '+se.length+'주 중 '+up+'주 예상 상회.';}
  else{W=ecWin(CL.weeks);L=W.L;y2=true;
    ds=[{label:'신규 청구',data:W.cut(CL.icsa),borderColor:'#f0756a',pointRadius:0,borderWidth:2,yAxisID:'y'},{label:'신규 4주 평균',data:W.cut(CL.ic4w),borderColor:'#F2FFFC',borderDash:[5,4],pointRadius:0,borderWidth:1.6,yAxisID:'y'},
        {label:'연속 청구(오른쪽 축)',data:W.cut(CL.ccsa),borderColor:'#3987e5',pointRadius:0,borderWidth:2,yAxisID:'y2'},Object.assign(ecPts('icsa',L,'예상(신규)','#e8823a','circle'),{pointRadius:2.5,yAxisID:'y'})];
    note='주간(계절조정, 주 마지막 토요일). 신규 청구 = 해고의 가장 빠른 신호 → 4주 평균(점선)으로 방향을 본다. 연속 청구(오른쪽 축)가 오르는데 신규가 조용하면 재취업이 어려워진 것. 주황 점 = 그 주 시장 예상. 2020년 봄은 축이 커지니 기간을 줄여서 본다.';}
  var labels=L.map(function(m){return m.length>7?m.slice(2).replace(/-/g,'.'):m.slice(2).replace('-','.');});
  document.getElementById('ec-cl-sub').textContent='FRED(DOL 청구·BLS JOLTS) · 청구 '+CL.weeks[lastIx(CL.icsa)]+' 주까지 · JOLTS '+CL.months[lastIx(CL.hires)]+'까지 · 받은 날 '+CL.fetched;
  document.getElementById('ec-cl-note').textContent=note;
  if(CLCH) CLCH.destroy();
  CLCH=new Chart(document.getElementById('ec-cl-c'),{type:type,data:{labels:labels,datasets:ds},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:function(it){return ' '+it.dataset.label+'  '+fmt(it.raw);}}}},
    scales:{x:{grid:{display:false},ticks:{color:C.muted,maxRotation:0,autoSkip:true,maxTicksLimit:12}},y:{grid:{color:C.grid},ticks:{color:C.muted,callback:yt}},
      y2:{display:y2,position:'right',grid:{display:false},ticks:{color:'#3987e5',callback:function(v){return (v/10)+'만';}}}}}});}
if(CL){clTable();}else{document.getElementById('ec-cl-tbl').innerHTML='<div class="card-sub">청구·JOLTS 데이터 없음 — scripts/claims_data.py 실행 필요</div>';}
// ---- PCE 추정·대조 (scripts/pce_data.py → data/pce.json) ----
var PC=window.__PCE__,PCV=0,PCH2=null;try{PCV=+(localStorage.getItem('krflow.ec.pcv')||0);}catch(e){}
function pcTable(){var M=PC.months,la=M.indexOf(PC.last_actual),nm=null;for(var j=M.length-1;j>=0;j--) if(PC.core.now_mom[j]!=null){nm=j;break;}
  var lm=PC.last_actual,lab=function(m){return m.slice(2).replace('-','.');};
  var h='<div style="overflow-x:auto"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">PCE 물가</th><th>최근 실제 '+lab(lm)+' MoM</th><th>'+lab(lm)+' 우리 추정 → 오차</th><th>YoY</th><th>'+(nm!=null?'추정 '+lab(M[nm])+' MoM':'추정')+'</th><th>추정 YoY</th><th>1개월 앞 오차(최근 12개월)</th></tr></thead><tbody>';
  [['core','근원 PCE (식품·에너지 제외)'],['head','헤드라인 PCE']].forEach(function(k){var x=PC[k[0]],e=((PC.log||{})[lm]||{})[k[0]],est=e?e.first:x.bt_mom[la],er=est!=null&&x.act_mom[la]!=null?est-x.act_mom[la]:null;
    var ec=er==null?'':(Math.abs(er)<=0.05?'color:var(--hl-teal)':'color:'+(er>0?'#DC2626':'#2563EB'));
    h+='<tr><td class="l" style="font-weight:700">'+k[1]+'</td><td><b>'+pf(x.act_mom[la])+'</b></td><td>'+(est!=null?pf(est)+' → <span style="font-weight:700;'+ec+'">'+(er>0?'+':'')+er.toFixed(2)+'%p</span>'+(e?'':' <span style="color:var(--text-muted)">(백테스트)</span>'):'–')+'</td><td>'+pf(x.act_yoy[la],2)+'</td><td><b>'+(nm!=null?pf(x.now_mom[nm]):'–')+'</b></td><td><b>'+(nm!=null?pf(x.now_yoy[nm],2):'–')+'</b></td><td>평균 ±'+x.bt_mae.toFixed(2)+'%p · R² '+x.r2+'</td></tr>';});
  var lg=Object.keys(PC.log||{}).sort().map(function(m){var c=(PC.log[m]||{}).core;if(!c) return null;return lab(m)+' 첫 추정 '+pf(c.first)+(c.actual!=null?' → 실제 '+pf(c.actual)+' (오차 '+(c.err_first>0?'+':'')+c.err_first.toFixed(2)+'%p)':' (실제 발표 전)');}).filter(Boolean);
  var pk=[['pce_core_mom','pce_core_yoy','core','근원'],['pce_mom','pce_yoy','head','헤드라인']];
  var ch='<div style="overflow-x:auto;margin-top:8px"><table class="mx-tbl ec-tbl"><thead><tr><th class="l">시장 예상(컨센서스)</th><th>MoM 예상</th><th>MoM 실제 · 예상 대비</th><th>YoY 예상</th><th>YoY 실제 · 예상 대비</th></tr></thead><tbody>';
  pk.forEach(function(q){var x=PC[q[2]],a=ecO(q[0],lm),b=ecO(q[1],lm),cm=ecC(q[0],lm,x.act_mom[la],'p'),cy=ecC(q[1],lm,x.act_yoy[la],'p');
    ch+='<tr><td class="l" style="font-weight:700">'+lab(lm)+' '+q[3]+'</td><td>'+cm[0]+'</td><td>'+(a&&a.a1!=null?a.a1.toFixed(1)+'%':pf(x.act_mom[la]))+(cm[1]?' · <b>'+cm[1]+'</b>':'')+'</td><td>'+cy[0]+'</td><td>'+(b&&b.a1!=null?b.a1.toFixed(1)+'%':pf(x.act_yoy[la],2))+(cy[1]?' · <b>'+cy[1]+'</b>':'')+'</td></tr>';});
  if(nm!=null&&M[nm]>lm) pk.forEach(function(q){var x=PC[q[2]],a=ecO(q[0],M[nm]),b=ecO(q[1],M[nm]);
    ch+='<tr><td class="l">'+lab(M[nm])+' '+q[3]+' <span class="rk-sub">발표 전</span></td><td>'+(a&&a.f!=null?a.f.toFixed(1)+'%':'아직 없음')+'</td><td>우리 추정 '+pf(x.now_mom[nm])+(a&&a.f!=null?' · 차이 <b>'+((x.now_mom[nm]-a.f)>0?'+':'')+(x.now_mom[nm]-a.f).toFixed(2)+'%p</b>':'')+'</td><td>'+(b&&b.f!=null?b.f.toFixed(1)+'%':'–')+'</td><td>우리 추정 '+pf(x.now_yoy[nm],2)+'</td></tr>';});
  ch+='</tbody></table></div>'+ecFoot(lm,['pce_core_mom','pce_mom'])+'<div class="card-sub">발표 전 달의 시장 예상은 발표 2~3주 전부터 들어온다.</div>';
  document.getElementById('ec-pc-tbl').innerHTML=h+'</tbody></table></div>'+ch+'<div class="card-sub" style="margin-top:4px">추정 기록(근원): '+(lg.length?lg.join(' · '):'–')+' · 오차 = 추정 − 실제(+ 면 추정이 높았음)</div>';}
var PCK='core',PCM=null;try{PCK=localStorage.getItem('krflow.ec.pck')||'core';}catch(e){}
// 그달 추정값(쪼개기·오차 막대 공통): 처음 낸 추정(기록) > 1개월 앞 백테스트 > 발표 전 추정
function pcEst(k,m){var x=PC[k],i=PC.months.indexOf(m),e=((PC.log||{})[m]||{})[k];
  if(e&&e.first!=null) return {v:e.first,src:'처음 낸 추정('+e.made+')'};
  if(x.bt_mom[i]!=null) return {v:x.bt_mom[i],src:'1개월 앞 예측(그달 직전까지로만 맞춤)'};
  if(x.now_mom[i]!=null) return {v:x.now_mom[i],src:'발표 전 추정'};return null;}
function pcGo(code){var st=PC.ko[code]||'';
  if(/^CPI/.test(st)){var w=fr.contentWindow;if(!loaded){loaded=true;fr.src='cpi.html';}
    var go=function(){var y=fr.getBoundingClientRect().top+window.scrollY;try{fr.contentWindow.goItem(code);var dc=fr.contentDocument.getElementById('detailCard');y+=dc.getBoundingClientRect().top+fr.contentWindow.scrollY;}catch(e){}window.scrollTo({top:y-10,behavior:'smooth'});};
    if(w&&w.goItem) go(); else fr.addEventListener('load',function(){setTimeout(go,300);},{once:true});}
  else if(/^PPI/.test(st)) document.getElementById('ec-ppi-card').scrollIntoView({behavior:'smooth'});}
function pcDraw(){if(!PC) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'},W=ecWin(PC.months),L=W.L,cut=W.cut;
  var sb=document.getElementById('ec-pc-v');sb.innerHTML='';[['근원: 실제 vs 예측',0],['헤드라인: 실제 vs 예측',1],['추정치 쪼개기',2]].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[0];if(x[1]===PCV) b.className='on';b.onclick=function(){PCV=x[1];if(PCV<2){PCK=PCV?'head':'core';try{localStorage.setItem('krflow.ec.pck',PCK);}catch(e){}}try{localStorage.setItem('krflow.ec.pcv',PCV);}catch(e){}pcDraw();};sb.appendChild(b);});
  var type='bar',labels=L.map(function(m){return m.slice(2).replace('-','.');}),ds,idx='x',note,onClick=null,codes=null;
  if(PCV<2){var k=PCV?'head':'core',x=PC[k];
    var err=L.map(function(m,i){var a=cut(x.act_mom)[i],e=pcEst(k,m);return a!=null&&e?Math.round((e.v-a)*1000)/1000:null;});
    ds=[{label:'실제 MoM',data:cut(x.act_mom),backgroundColor:'rgba(42,165,138,.7)',order:3},
        {type:'line',label:'1개월 앞 예측(그달 직전까지로만 맞춤)',data:cut(x.bt_mom),borderColor:'#C2410C',backgroundColor:'#F97316',pointBorderColor:'#fff',pointBorderWidth:1.5,pointRadius:6,pointHoverRadius:8,showLine:false,order:0},
        {type:'line',label:'회귀 적합값',data:cut(x.fit_mom),borderColor:C.muted,borderDash:[4,3],pointRadius:0,borderWidth:1.2,order:1},
        {type:'bar',label:'추정(실제 발표 전)',data:cut(x.now_mom),backgroundColor:'rgba(232,130,58,.45)',borderColor:'#e8823a',borderWidth:1.5,order:3},
        {type:'line',label:'실제 YoY(오른쪽 축)',data:cut(x.act_yoy),yAxisID:'y2',borderColor:'#7C3AED',backgroundColor:'#7C3AED',borderWidth:2,pointRadius:0,pointHitRadius:6,order:0},
        {type:'line',label:'추정 YoY(오른쪽 축)',data:cut(x.now_yoy).map(function(v,i,a){if(v!=null) return v;return a[i+1]!=null?cut(x.act_yoy)[i]:null;}),yAxisID:'y2',borderColor:'#7C3AED',backgroundColor:'#fff',borderDash:[5,4],borderWidth:2,pointRadius:function(c){return cut(x.now_yoy)[c.dataIndex]!=null?4:0;},order:0},
        ecPts(k==='core'?'pce_core_mom':'pce_mom',L,'시장 예상 MoM','#94a3b8','rectRot'),
        {type:'bar',label:'오차 = 추정 − 실제(%p)',data:err,backgroundColor:err.map(function(v){return v>0?'rgba(220,38,38,.55)':'rgba(37,99,235,.55)';}),order:2}];
    var me=err.filter(function(v){return v!=null;});
    note='막대(초록) = 실제 PCE MoM(BEA) · 주황 점 = 그달 직전까지의 데이터로만 맞춘 1개월 앞 예측 · 점선 = 전체 표본 적합값 · 주황 테두리 = 아직 발표 전인 달의 추정 · 보라 실선 = 실제 YoY, 보라 점선 = 추정 YoY(오른쪽 축) · 빨강/파랑 막대 = 오차(추정 − 실제, 빨강=추정이 높았음; 처음 낸 추정 기록이 있으면 그것, 없으면 1개월 앞 예측)'+(me.length?' · 표시 구간 평균 |오차| '+(me.reduce(function(s,v){return s+Math.abs(v);},0)/me.length).toFixed(3)+'%p':'')+'. 막대를 누르면 그 달 추정치 쪼개기. 회귀 표본 '+PC.start+'~'+PC.last_actual+'('+x.n+'개월).';
    onClick=function(ev,el){if(!el.length) return;var m=L[el[0].index];if(!(PC[k].xm||{})[m]) return;PCM=m;PCK=k;PCV=2;try{localStorage.setItem('krflow.ec.pcv',2);}catch(e){}setTimeout(pcDraw,0);};}
  else{var k=PCK,x=PC[k],months=Object.keys(x.xm||{}).sort(),m=(PCM&&x.xm[PCM])?PCM:months[months.length-1];idx='y';PCM=m;
    if(!m){labels=['추정할 달 없음'];ds=[{label:'',data:[0]}];note='CPI·PPI 입력이 있는 달이 없음.';}
    else{var sel=document.createElement('select');sel.style.cssText='margin-left:6px;font:inherit;padding:2px 4px;border-radius:6px;background:var(--surface-2);color:var(--text);border:1px solid var(--border)';
      months.slice().reverse().forEach(function(t){sel.add(new Option(t.slice(2).replace('-','.'),t));});sel.value=m;sel.onchange=function(){PCM=sel.value;pcDraw();};
      var kb=document.createElement('button');kb.type='button';kb.textContent=k==='core'?'근원':'헤드라인';kb.title='근원/헤드라인 전환';kb.onclick=function(){PCK=PCK==='core'?'head':'core';pcDraw();};
      sb.appendChild(kb);sb.appendChild(sel);
      var i=PC.months.indexOf(m),b=x.bcoef[m],useBt=!!b&&x.now_mom[i]==null,cf=useBt?b:[x.coef.const].concat(x.xs.map(function(c){return x.coef[c];}));
      var parts=[['상수(평균적인 차이)',cf[0],null]];x.xs.forEach(function(c,j){parts.push([PC.ko[c]+' '+pf(x.xm[m][j]),cf[j+1]*x.xm[m][j],c]);});
      var tot=parts.reduce(function(s,p){return s+p[1];},0),act=x.act_mom[i];codes=parts.map(function(p){return p[2];});
      labels=parts.map(function(p){return p[0];});
      ds=[{label:m+' '+(k==='core'?'근원':'헤드라인')+' PCE '+(x.now_mom[i]!=null?'추정':useBt?'1개월 앞 예측':'적합값')+' '+pf(tot)+(act!=null?' · 실제 '+pf(act)+' · 오차 '+((tot-act)>0?'+':'')+(tot-act).toFixed(2)+'%p':' · 실제 발표 전')+' — 구성(%p)',
        data:parts.map(function(p){return Math.round(p[1]*1000)/1000;}),backgroundColor:parts.map(function(p){return p[1]>=0?'rgba(240,117,106,.75)':'rgba(120,170,255,.75)';})}];
      note='추정 = 상수 + Σ(계수 × 그달 CPI·PPI MoM)'+(useBt?' — 이 달 계수는 그달 직전까지의 데이터로만 맞춘 것(1개월 앞 예측과 같은 값)':' — 전체 표본 계수')+'. CPI 항목 막대를 누르면 위 「CPI 세부」에서 그 항목 상세로, PPI 항목은 PPI 카드로 이동. 주거비 계수가 CPI보다 작고 의료·금융은 PPI로 들어가는 것이 CPI와 PCE의 차이.';
      onClick=function(ev,el){if(!el.length) return;var c=codes[el[0].index];if(c) setTimeout(function(){pcGo(c);},0);};}}
  document.getElementById('ec-pc-sub').textContent='BEA(FRED PCEPI·PCEPILFE) 실제 '+PC.last_actual+'까지 · CPI·PPI 브릿지 회귀 · 받은 날 '+PC.fetched;
  document.getElementById('ec-pc-note').textContent=note;
  if(PCH2) PCH2.destroy();
  PCH2=new Chart(document.getElementById('ec-pc-c'),{type:type,data:{labels:labels,datasets:ds},options:{indexAxis:idx,responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false,axis:idx},
    onClick:onClick,onHover:function(ev,el){ev.native.target.style.cursor=el.length&&(PCV<2||(codes&&codes[el[0].index]))?'pointer':'default';},
    plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:function(it){return ' '+it.dataset.label+'  '+(PCV===2||/오차/.test(it.dataset.label)?(it.raw>0?'+':'')+Number(it.raw).toFixed(3)+'%p':pf(it.raw));},
      footer:function(){return PCV<2?'눌러서 그 달 쪼개기':(codes?'CPI·PPI 항목은 눌러서 이동':'');}}}},
    scales:{x:{grid:{display:idx==='y',color:C.grid},ticks:{color:C.muted,maxRotation:0,autoSkip:idx==='x',maxTicksLimit:12}},y:{grid:{color:C.grid,display:idx==='x'},ticks:{color:C.muted,autoSkip:false},title:{display:PCV<2,text:'MoM %',color:C.muted}},y2:{display:PCV<2,position:'right',beginAtZero:false,grace:'10%',grid:{display:false},ticks:{color:'#7C3AED',callback:function(v){return v.toFixed(1)+'%';}},title:{display:true,text:'YoY %',color:'#7C3AED'}}}}});}
if(PC){pcTable();}else{document.getElementById('ec-pc-tbl').innerHTML='<div class="card-sub">PCE 데이터 없음 — scripts/pce_data.py 실행 필요</div>';}
// ---- 잭슨홀 프레임워크 (scripts/pce_breadth.py → data/pce_breadth.json, 12/10) : 워시가 정책 기준으로 둔 'PCE 세부 항목 중 3% 넘게 오른 비중' + 기준금리 ----
var PB=window.__PB__,PBF='2019-01',PBH=null,PBH2=null;try{var _pbf=localStorage.getItem('krflow.ec.pbf');if(_pbf!=null) PBF=_pbf;}catch(e){}
function pbDraw(){if(!PB) return;var css=getComputedStyle(document.documentElement),cv=function(n){return css.getPropertyValue(n).trim();};
  var C={dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'},lab=function(m){return m.slice(2).replace('-','.');};
  var sb=document.getElementById('ec-pb-v');sb.innerHTML='';[['2000-01','2000~'],['2019-01','2019~'],['','최근 3년']].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[1];if(x[0]===PBF) b.className='on';b.onclick=function(){PBF=x[0];try{localStorage.setItem('krflow.ec.pbf',PBF);}catch(e){}pbDraw();};sb.appendChild(b);});
  var fk=Object.keys(PB.ffr).sort(),last=fk[fk.length-1]>PB.months[PB.months.length-1]?fk[fk.length-1]:PB.months[PB.months.length-1],all=[],y=2000,m=1;
  while(true){var t=y+'-'+(m<10?'0':'')+m;all.push(t);if(t>=last||all.length>600) break;m++;if(m>12){m=1;y++;}}
  var i0=PBF?Math.max(0,all.indexOf(PBF)):Math.max(0,all.length-36),L=all.slice(i0),ix={};PB.months.forEach(function(t,i){ix[t]=i;});
  var pick=function(a){return L.map(function(t){return ix[t]!=null?a[ix[t]]:null;});},labels=L.map(lab);
  var k=PB.months.length-1,ffNow=PB.ffr[fk[fk.length-1]];
  document.getElementById('ec-pb-sum').innerHTML='<b>'+lab(PB.months[k])+' 기준 '+PB.s12[k].toFixed(0)+'%</b> (6개월 연율 '+PB.s6[k].toFixed(0)+'%) · 팬데믹 전 20년 평균 '+PB.pre12.toFixed(0)+'% · 팬데믹 후 고점 '+PB.peak12.v.toFixed(0)+'% ('+lab(PB.peak12.ym)+') · 기준금리 '+ffNow.toFixed(2)+'% (상단, '+PB.ffr_last.slice(5).replace('-','/')+' 기준)';
  var ttl=function(it){return ' '+it.dataset.label+'  '+(it.raw==null?'–':Number(it.raw).toFixed(/기준금리/.test(it.dataset.label)?2:0)+'%');};
  var xs={grid:{display:false},ticks:{color:C.muted,maxRotation:0,autoSkip:true,maxTicksLimit:12}},fit=function(a){a.width=64;};  // 두 차트 y축 폭을 맞춰 x 위치를 정렬
  if(PBH) PBH.destroy();if(PBH2) PBH2.destroy();
  PBH=new Chart(document.getElementById('ec-pb-c'),{type:'line',data:{labels:labels,datasets:[
      {label:'12개월 상승률 > 3% 비중',data:pick(PB.s12),borderColor:'#2aa58a',backgroundColor:'#2aa58a',borderWidth:2.2,pointRadius:0,pointHitRadius:6},
      {label:'6개월 연율 > 3% 비중',data:pick(PB.s6),borderColor:'#e8823a',backgroundColor:'#e8823a',borderDash:[5,3],borderWidth:1.6,pointRadius:0,pointHitRadius:6},
      {label:'팬데믹 전 20년 평균 '+PB.pre12.toFixed(0)+'%',data:L.map(function(){return PB.pre12;}),borderColor:C.muted,backgroundColor:C.muted,borderDash:[2,3],borderWidth:1,pointRadius:0,pointHitRadius:0}]},
    options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
      plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:ttl}}},
      scales:{x:{grid:{display:false},ticks:{display:false}},y:{min:0,max:100,afterFit:fit,grid:{color:C.grid},ticks:{color:C.muted,callback:function(v){return v+'%';}},title:{display:true,text:'항목 비중 %',color:C.muted}}}}});
  PBH2=new Chart(document.getElementById('ec-pb-r'),{type:'line',data:{labels:labels,datasets:[
      {label:'기준금리 (목표 범위 상단)',data:L.map(function(t){return PB.ffr[t]!=null?PB.ffr[t]:null;}),borderColor:'#7C3AED',backgroundColor:'#7C3AED',stepped:'after',borderWidth:2,pointRadius:0,pointHitRadius:6}]},
    options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
      plugins:{legend:{labels:{color:C.dim,boxWidth:12,boxHeight:6}},tooltip:{callbacks:{label:ttl}}},
      scales:{x:xs,y:{beginAtZero:true,afterFit:fit,grid:{color:C.grid},ticks:{color:C.muted,callback:function(v){return v+'%';}},title:{display:true,text:'기준금리 %',color:C.muted}}}}});
  document.getElementById('ec-pb-sub').textContent='BEA 표 2.4.4U·2.4.5U 맨 아래 항목 '+PB.n_items+'개(항목 수 기준) · '+PB.months[k]+'까지 · 기준금리 = 뉴욕 연은 목표금리 월말('+PB.ffr_last+'까지)';
  document.getElementById('ec-pb-note').textContent='초록 = 지난 12개월 가격이 3% 넘게 오른 항목 비중 · 주황 점선 = 최근 6개월 상승을 연율로 바꿨을 때 3% 넘는 비중(더 빠른 신호) · 회색 점선 = 2000~19 평균. 아래 보라 = 기준금리(2008-12 전은 단일 목표금리, 이후 목표 범위 상단, 2000-07부터). 6개월 선이 12개월 선 아래로 내려가면 물가가 번지는 폭이 줄고 있다는 뜻이다.';
  var w=PB.warsh.map(function(x){return x.date.slice(5).replace('-','/')+' '+x.where+' '+x.s12+'%'+(x.s6!=null?' (6개월 '+x.s6+'%)':'');}).join(' · '),at=function(t,a){var i=PB.months.indexOf(t);return i<0?'–':a[i].toFixed(0)+'%';};
  document.getElementById('ec-pb-learn').innerHTML='<h4>한 줄 요약</h4><p>워시 의장이 8/28 잭슨홀 연설에서 제시하고 12/9 FOMC 회견에서 「내 정책 기준」이라고 다시 말한 지표다. PCE 물가를 개별 항목 199개로 쪼개서, 지난 12개월 가격이 3% 넘게 오른 항목이 몇 %인지 본다. 평균 물가 하나 대신 「물가 상승이 얼마나 넓게 퍼져 있나」를 보는 것이다.</p>'+
    '<h4>워시 원문 숫자</h4><ul><li>'+w+'</li><li>팬데믹 전 20년 평균 32%, 팬데믹 후 고점 약 77%.</li><li>12/9 회견: 정책 기준은 「기저 인플레가 목표로 분명하게, 충분한 속도로 내려간다고 확신할 수 있어야 한다」. 6개월 지표는 조금 개선.</li></ul>'+
    '<h4>이 카드의 재현 방법</h4><ul><li>연준이 쓴 199개 목록은 공개되지 않았다. 그래서 BEA 표 2.4.5U에서 하위 항목이 없는 맨 아래 항목 '+PB.n_items+'개를 골라 같은 행의 2.4.4U 가격지수로 계산했다.</li><li>항목 수로 센 비중이다(가중치 없음). 12개월 = 전년 동월 대비, 6개월 = 6개월 변화를 연율로 환산.</li><li>검증: 2000~19 평균 '+PB.pre12+'%(워시 32%) · 고점 '+PB.peak12.v+'% '+PB.peak12.ym+'(워시 약 77%) · 26년 6월 '+at('2026-06',PB.s12)+'·'+at('2026-06',PB.s6)+'(잭슨홀 54%·49%) · 26년 10월 '+at('2026-10',PB.s12)+'(12/9 회견 52%). 수준은 1~3%p 차이, 방향은 같다.</li><li>2000~19 평균이 28~36%를 벗어나면 빌드를 멈추고 직전 값을 그대로 둔다(BEA 표 구조가 바뀌었을 때 엉뚱한 숫자가 나가지 않게).</li></ul>'+
    '<h4>그래서 주식엔 (만약 X면 Y)</h4><ul><li>6개월 선이 32% 쪽으로 빠르게 내려오면 워시 기준의 「분명하게, 충분한 속도로」에 가까워진다. 추가 인상 기대가 줄어드는 쪽이다.</li><li>헤드라인이 내려와도 이 비중이 50%대에 머물면 연준은 기다린다. 유가 하락만으로는 이 지표가 크게 움직이지 않는다(에너지는 222개 중 몇 개뿐).</li></ul>'+
    '<h4>원문</h4><ul><li><a href="https://www.federalreserve.gov/newsevents/speech/warsh20260828a.htm" target="_blank" rel="noopener">잭슨홀 연설 8/28</a> · <a href="https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20261209.pdf" target="_blank" rel="noopener">12월 FOMC 기자회견 12/9</a></li></ul>';}
if(!PB){document.getElementById('ec-pb-sum').textContent='데이터 없음 — scripts/pce_breadth.py 실행 필요';}
window.ECON={show:function(){if(!loaded){loaded=true;fr.src='cpi.html';}if(P) setTimeout(ppiDraw,30);if(RT) setTimeout(rtDraw,40);if(EM) setTimeout(emDraw,50);if(CL) setTimeout(clDraw,55);if(PC) setTimeout(pcDraw,60);if(PB) setTimeout(pbDraw,65);}};
ecRangeUI();
if(!document.getElementById('tab-econ').hidden) window.ECON.show();
})();

"""

RISK_JS = r"""
(function(){
'use strict';
var R=window.__RISK__,root=document.getElementById('tab-risk');
if(!R){root.innerHTML='<section class="card mx-empty">리스크 데이터가 없습니다 — <code>python scripts/risk_data.py</code></section>';window.RISK={show:function(){}};return;}
var css=getComputedStyle(document.documentElement);function cv(n){return css.getPropertyValue(n).trim();}
var COL={text:cv('--text'),dim:cv('--text-dim'),muted:cv('--text-muted'),grid:'rgba(151,252,228,.13)'};
var SC=['#c8d6d4','#f0c987','#9fd0ff','#e7a3c5','#b8e0a8','#d6b8ff'];
var P=['#3987e5','#d95926','#199e70','#c98500','#d55181','#9085e9','#97FCE4','#9db3b0','#e8a33d','#6cc3c1'];
function nf(v,d){return v==null?'–':Number(v).toLocaleString('ko-KR',{minimumFractionDigits:d,maximumFractionDigits:d});}
function cp(v){return v==null?'':nf(Math.round(v*100)/100,2)+'%';}
function md(s){return s?(+s.slice(5,7))+'/'+(+s.slice(8,10)):'–';}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function short(s){if(!s) return '–';var t=String(s).split(/[ (/]/)[0];return t||'–';}
function chg(ser,n){if(!ser||ser.length<2) return null;var e=ser[ser.length-1][1],b=ser[Math.max(0,ser.length-1-n)][1];return e-b;}
function sg(v,d){if(v==null) return '–';return '<b class="'+(v>0?'mx-up':v<0?'mx-dn':'')+'">'+(v>0?'+':v<0?'−':'±')+nf(Math.abs(v),d)+'</b>';}
function ls(k,v){try{if(v===undefined) return localStorage.getItem('krflow.rk.'+k);localStorage.setItem('krflow.rk.'+k,v);}catch(e){return null;}}

// ---- 하이일드(HYG) AI/비AI · 투자등급(LQD) — 차트 ----
var HL=R.hysplit||{},HK=Object.keys(HL).filter(function(k){return k.charAt(0)!=='_';}).sort(),HX=HK.length?HL[HK[HK.length-1]]:null,HAI=HL._ai_hist||{};
(function(){if(!HX) return;
  var ai=(HX.ai_top||[]).map(function(a){return '<tr><td class="l">'+esc(a.name)+'</td><td>'+nf(a.w,2)+'%</td><td>'+(a.px<100?'<span class="rk-below">▼</span>':'')+nf(a.px,2)+'</td><td>'+nf(a.ytw,2)+'%</td><td class="l">'+esc(a.mat)+'</td></tr>';}).join('');
  document.getElementById('rk-hy-ai').innerHTML='<summary>AI 관련으로 분류한 HYG 보유 채권 '+HX.hy_ai.n+'개 (비중 '+nf(HX.ai_weight_pct,1)+'%) — CoreWeave · AI 데이터센터·컴퓨트 SPV · SoftBank</summary><div style="overflow-x:auto"><table class="mx-tbl rk-fit"><thead><tr><th class="l">채권</th><th>HYG 비중</th><th>가격</th><th>YTW</th><th class="l">만기</th></tr></thead><tbody>'+ai+'</tbody></table></div>';
  document.getElementById('rk-hy-sub').innerHTML='최신 '+md(HX.asof)+': 하이일드 <b>'+nf(HX.hy.g_bp,0)+'</b> (AI <b>'+nf(HX.hy_ai.g_bp,0)+'</b> · 비AI <b>'+nf(HX.hy_nonai.g_bp,0)+'</b>) · 투자등급 <b>'+nf(HX.ig.g_bp,0)+'</b> · 하이일드−투자등급 <b>'+nf(HX.hy.g_bp-HX.ig.g_bp,0)+'</b>bp (모두 국채 대비 가산금리, iShares HYG·LQD 보유채권으로 직접 계산) · 보유종목 원장 '+HK.length+'일째'
    // 11/22: 위 숫자(iShares 보유종목)와 아래 선(FINRA 거래 복원)은 소스가 달라 최신일이 어긋날 수 있다 → 어긋나거나 FINRA 수집이 멈췄으면 표시
    +(function(){var aiL=Object.keys(HAI).filter(function(k){return HAI[k][1]>=40;}).sort().pop();
      if(aiL&&aiL<HX.asof) return ' · <b class="mx-up">⚠ 아래 선은 '+md(aiL)+'까지</b> (FINRA 거래 자료가 덜 들어옴'+(R.finra_blocked?' · 수집 멈춤':'')+')';
      if(R.finra_blocked) return ' · <b class="mx-up">⚠ FINRA 수집 멈춤</b> (아래 선의 최근 값은 앞값 채움일 수 있음)';
      return '';})();
})();
var HV=ls('hv2')==null?2:+ls('hv2'),FR=(R.fred||{}).series||{};
function frs(k){return FR[k]||[];}
function drawHY(){
  var w=HX?HX.ai_weight_pct/100:0.039,aiK=Object.keys(HAI).sort().filter(function(k){return HAI[k][1]>=40;}),aiH=aiK.map(function(k){return [k,HAI[k][0]];}),
      aiY=aiK.filter(function(k){return HAI[k][2]!=null;}).map(function(k){return [k,HAI[k][2]];}),aiU=aiK.filter(function(k){return HAI[k][3]!=null;}).map(function(k){return [k,HAI[k][3]];});
  var hyM={};frs('hy').forEach(function(r){hyM[r[0]]=r[1];});
  // 비AI 추정 = (HY 전체 − AI 비중 × AI) ÷ (1 − AI 비중). HY 전체는 공식 OAS, AI는 FINRA 복원 — 정의가 달라 근사
  var non=aiH.filter(function(r){return hyM[r[0]]!=null;}).map(function(r){return [r[0],Math.round((hyM[r[0]]-w*r[1])/(1-w)*10)/10];});
  var nonM={};non.forEach(function(r){nonM[r[0]]=r[1];});
  [0,1,2].forEach(function(HV){var L;
  if(HV===0){var bbbM={};frs('bbb').forEach(function(r){bbbM[r[0]]=r[1];});
    L=[{n:'CCC등급',s:frs('ccc'),c:'#d55181'},{n:'B등급',s:frs('b'),c:'#d4a72c'},{n:'BB등급',s:frs('bb'),c:'#3987e5'},{n:'BBB등급',s:frs('bbb'),c:'#e8823a'},
       {n:'CCC − BBB (양극화 폭)',s:frs('ccc').filter(function(r){return bbbM[r[0]]!=null;}).map(function(r){return [r[0],Math.round((r[1]-bbbM[r[0]])*10)/10];}),c:'#F2FFFC',hide:true},
       {n:'하이일드 전체',s:frs('hy'),c:'#9db3b0',hide:true},{n:'투자등급',s:frs('ig'),c:'#2aa58a',hide:true}];
    // 올해 고점 점선(Jae 10/25: '올해 고점을 넘으면 문제') — 등급별, 기간 전체에 같은 값
    var Y0=new Date().getFullYear()+'-01-01',YH={};
    [['ccc','CCC','#d55181'],['b','B','#d4a72c'],['bb','BB','#3987e5'],['bbb','BBB','#e8823a'],['hy','하이일드 전체','#9db3b0']].forEach(function(g){var a=frs(g[0]).filter(function(r){return r[0]>=Y0&&r[1]!=null;});if(!a.length) return;
      var mx=a.reduce(function(p,r){return r[1]>p[1]?r:p;});YH[g[0]]=mx;var all=frs(g[0]);
      L.push({n:g[1]+' 올해 고점 '+nf(mx[1],0)+' ('+md(mx[0])+')',s:all.map(function(r){return [r[0],mx[1]];}),c:g[2],dash:[5,4],hide:g[0]==='hy'});});
    var lastOf=function(k){var a=frs(k);return a.length?a[a.length-1]:null;},sm=[];
    [['hy','하이일드 전체'],['ccc','CCC'],['b','B'],['bb','BB'],['bbb','BBB']].forEach(function(g){var l=lastOf(g[0]),h=YH[g[0]];if(!l||!h) return;var d=l[1]-h[1];
      sm.push(g[1]+' <b>'+nf(l[1],0)+'</b>'+(d>=0?(h[0]===l[0]?' <b class="mx-up">올해 최고</b>':' <b class="mx-up">고점 +'+nf(d,0)+'</b>'):' (고점까지 '+nf(-d,0)+')'));});
    document.getElementById('rk-hy0-sub').innerHTML='ICE BofA OAS(bp) '+md((lastOf('hy')||[])[0])+' · '+sm.join(' · ')+' · 점선 = 올해 고점';}
  else if(HV===1) L=[{n:'하이일드 − 투자등급',s:frs('hy').filter(function(r){return true;}).map(function(r){var ig=(frs('ig').filter(function(x){return x[0]===r[0];})[0]||[])[1];return [r[0],ig==null?null:Math.round((r[1]-ig)*10)/10];}).filter(function(r){return r[1]!=null;}),c:'#F2FFFC'}];
  // 10/27 Jae: 두 선만 비교(나머지 4개 선은 뺌 — AI−비AI 폭은 아래 '기여' 문장에)
  else L=[{n:'HY 중 AI − 같은 만기 국채',s:aiH,c:'#e8823a'},{n:'HY 중 비AI − 같은 만기 국채 (추정)',s:non,c:'#3987e5'}];
  var id=['rk-hyc0','rk-hyc1','rk-hyc'][HV],ck=['hy0','hy1','hy'][HV];if(CH[ck]) CH[ck].destroy();
  CH[ck]=lineChart(document.getElementById(id),L,{log:HV===0,fmt:function(v){return nf(v,0)+'bp';},tick:function(v){return nf(v,0);}});
  if(HV===1&&L[0]&&L[0].s.length){var g=L[0].s,lg=g[g.length-1],Y0=new Date().getFullYear()+'-01-01',yy=g.filter(function(r){return r[0]>=Y0;}),mx=yy.reduce(function(p,r){return r[1]>p[1]?r:p;},yy[0]||lg),mn=yy.reduce(function(p,r){return r[1]<p[1]?r:p;},yy[0]||lg);
    document.getElementById('rk-hy1-sub').innerHTML='최신 '+md(lg[0])+' <b>'+nf(lg[1],0)+'bp</b> · 올해 저점 '+nf(mn[1],0)+' ('+md(mn[0])+') · 올해 고점 '+nf(mx[1],0)+' ('+md(mx[0])+') · 폭이 넓어지면 투자자가 위험한 채권에 더 큰 보상을 요구 = 위험회피';}
  });

  // AI 기여도: 기간 중 HY 변화 vs AI 비중 × AI 변화
  var lo=RD[RW.i0],hi=RD[RW.i1],hs=frs('hy').filter(function(r){return r[0]>=lo&&r[0]<=hi;}),as=aiH.filter(function(r){return r[0]>=lo&&r[0]<=hi;});
  var el2=document.getElementById('rk-hy-contrib');
  if(hs.length>1&&as.length>1){var dH=hs[hs.length-1][1]-hs[0][1],dA=as[as.length-1][1]-as[0][1];
    el2.innerHTML='<b>기간 기여 ('+md(hs[0][0])+'→'+md(hs[hs.length-1][0])+')</b>: 하이일드 스프레드 '+sg(dH,0)+'bp 중 AI 기여 ≈ AI 비중 '+nf(w*100,1)+'% × AI 변화 '+sg(dA,0)+'bp = <b>'+sg(w*dA,0)+'bp</b> → 나머지 '+sg(dH-w*dA,0)+'bp는 비AI 몫 (근사)';}
  else el2.textContent='';
}

// ---- 발행사 한 장 ----
var h='<div style="overflow-x:auto"><table class="mx-tbl rk-tbl"><thead><tr><th class="l">발행사</th><th class="l">등급 M / S&amp;P / F</th><th class="l">최고 YTM 채권</th><th>가격</th><th>1M Δ</th><th>YTM</th><th>G-spr</th><th>CDS 5Y</th><th>기준</th></tr></thead><tbody>';
R.issuers.forEach(function(i){var b=i.bond,r=i.rating,c=i.cds;
  var rt='<span title="'+esc('Moody\'s '+(r.m||'–')+' / S&P '+(r.sp||'–')+' / Fitch '+(r.f||'–')+(r.act?' · '+r.act:'')+(r.note?' · '+r.note:''))+'">'+short(r.m)+' / '+short(r.sp)+' / '+short(r.f)+'</span>';
  var bd=cp(b.coupon)+' '+(b.maturity?b.maturity.slice(0,4):'')+(b.conv?' 전환사채':'')+(b.is144a?' <span class="rk-tag">144A</span>':'');
  var sh=i.share;if(sh&&(sh.amt||sh.total)) bd+='<br><span class="rk-sub" title="'+esc((sh.basis||'')+(sh.note?' · '+sh.note:''))+'">'+(sh.pct!=null?'회사 전체 부채의 '+nf(sh.pct,1)+'% · ':'')+'$'+(sh.amt?nf(sh.amt/1e9,2)+'B':'–')+' / $'+(sh.total?nf(sh.total/1e9,1)+'B':'미확인')+'</span>';
  var px=b.price!=null?(b.price<100?'<span class="rk-below" title="액면가(100) 아래">▼</span>':'')+nf(b.price,2):'–';
  if(b.fwb) px+=' <span class="rk-tag" title="'+esc(b.basis||'')+'">FWB</span>';
  h+='<tr><td class="l"><b>'+i.tk+'</b>'+(r.src&&/^http/.test(r.src)?' <a class="rk-src" href="'+esc(String(r.src).split(' ')[0])+'" target="_blank" rel="noopener">등급↗</a>':'')+(c&&c.news&&/http/.test(c.news)?' <a class="rk-src" href="'+esc((String(c.news).match(/https?:\/\/\S+/)||[''])[0])+'" target="_blank" rel="noopener">CDS↗</a>':'')+'</td><td class="l">'+rt+'</td><td class="l" title="'+esc((b.cusip||'')+' · '+(b.basis||''))+'">'+bd+'</td><td>'+px+'</td><td>'+sg(chg(i.series,21),2)+'</td><td>'+nf(b.ytm,2)+'%</td><td>'+(b.g!=null?nf(b.g,0):'–')+'</td>'+
    '<td title="'+esc(c&&c.news?c.news:'')+'">'+(c?esc(c.txt)+(c.ccy?' '+c.ccy:''):'미확인')+'</td><td>'+md(b.asof)+'</td></tr>';});
document.getElementById('rk-tbl').innerHTML=h+'</tbody></table></div>';

// ---- DC 본드 표 ----
function dcName(d){return String(d.issuer||'').replace(/,? ?(Investor )?LLC.*$/,'').replace(/ DC$/,'');}
var GO=R.dc_groups||[];
function dcTable(gr){var g='<div style="overflow-x:auto"><table class="mx-tbl rk-fit"><thead><tr><th class="l">채권</th><th class="l">임차·백업</th><th class="l">등급</th><th>쿠폰·만기</th><th>규모</th><th title="채권 규모 ÷ 백커(임차·보증 주체) 전체 회사채·장기차입 잔액">백커 대비</th><th>가격</th><th>1M Δ</th><th>YTM</th></tr></thead><tbody>';
var DCS=R.dc.filter(function(d){return gr==='전체'||d.group===gr;}).sort(function(a,b){return GO.indexOf(a.group)-GO.indexOf(b.group);});var lastG=null;
DCS.forEach(function(d){
  if(d.group!==lastG){lastG=d.group;g+='<tr class="rk-grow"><td class="l" colspan="9">'+esc(d.group)+'</td></tr>';}
  var bk=d.backer?(d.backer_pct!=null?'<b>'+nf(d.backer_pct,1)+'%</b> <span style="color:var(--text-muted)">of '+d.backer+(d.backer_total?' $'+nf(d.backer_total/1e9,0)+'bn':'')+'</span>':'<span style="color:var(--text-muted)">'+d.backer+' 집계 중</span>'):'–';
  var sl=(d.src||[]).map(function(u,j){return '<a class="rk-src" href="'+esc(u)+'" target="_blank" rel="noopener" title="'+esc(u)+'">출처'+(j+1)+' ↗</a>';}).join(' ');
  g+='<tr><td class="l"><b>'+(d.src&&d.src[0]?'<a class="rk-name" href="'+esc(d.src[0])+'" target="_blank" rel="noopener">'+esc(dcName(d))+'</a>':esc(dcName(d)))+'</b>'+(sl?' '+sl:'')+(d.added?' <span class="rk-tag">추가</span>':'')+'<br><span style="color:var(--text-muted)">'+esc(d.project||'')+'</span></td><td class="l rk-wrap">'+esc(d.tenant||'')+'</td><td class="l">'+esc(d.rating||'')+'</td><td>'+cp(d.coupon)+' '+(d.maturity||'').slice(0,4)+'</td><td>'+(d.amount?'$'+nf(d.amount/1e9,2)+'bn':'–')+'</td><td title="'+esc(d.backer_src||'')+'">'+bk+'</td><td>'+(d.price!=null&&d.price<100?'<span class="rk-below">▼</span>':'')+nf(d.price,2)+'</td><td>'+sg(chg(d.series,21),2)+'</td><td>'+nf(d.ytm,2)+'%</td></tr>';});
document.getElementById('rk-dc-tbl').innerHTML=g+'</tbody></table></div>';}

// ---- 백커 익스포저 ----
(function(){var E=R.exposure||{},K=Object.keys(E);if(!K.length) return;
  var TEN=['META','ORCL','MSFT','GOOGL','AMZN','CRWV','NVDA'];
  function rows(list,t){return list.filter(function(k){return E[k];}).map(function(k){var e=E[k];
    return '<tr><td class="l"><b>'+k+'</b></td><td>'+e.n+'</td><td>$'+nf(e.sum_usd/1e9,1)+'bn</td><td>'+(e.total?'$'+nf(e.total/1e9,1)+'bn':'–')+'</td><td><b>'+nf(e.sum_pct,1)+'%</b></td><td>'+md(e.period)+'</td><td class="l rk-wrap">'+esc(e.off||'')+'</td></tr>';}).join('');}
  var head='<thead><tr><th class="l">백커</th><th>채권 수</th><th>SPV 채권 합계</th><th>백커 회사채·장기차입</th><th>비율</th><th>기준</th><th class="l">장부 밖 여부(공시)</th></tr></thead>';
  document.getElementById('rk-exp').innerHTML='<h5 style="margin:2px 0 6px;color:var(--text-muted);font-size:11.5px">임차·보증 주체</h5><div style="overflow-x:auto"><table class="mx-tbl">'+head+'<tbody>'+rows(TEN)+'</tbody></table></div>'+
    '<h5 style="margin:14px 0 6px;color:var(--text-muted);font-size:11.5px">스폰서(발행 SPV의 모회사 — 대부분 연결)</h5><div style="overflow-x:auto"><table class="mx-tbl">'+head+'<tbody>'+rows(K.filter(function(k){return TEN.indexOf(k)<0;}))+'</tbody></table></div>';})();

// ---- 기간(슬라이더·날짜 입력) — 리스크 탭 차트 공통 ----
var RDm={};R.dc.forEach(function(d){d.series.forEach(function(r){RDm[r[0]]=1;});});R.issuers.forEach(function(i){i.series.forEach(function(r){RDm[r[0]]=1;});(i.cds_series||[]).forEach(function(r){RDm[r[0]]=1;});});
Object.keys(((R.fred||{}).series)||{}).forEach(function(k){R.fred.series[k].forEach(function(r){RDm[r[0]]=1;});});
var RD=Object.keys(RDm).sort(),RN=RD.length,RW={i0:0,i1:RN-1},RMIN=5,RT=0;
var rr0=document.getElementById('rk-r0'),rr1=document.getElementById('rk-r1');rr0.max=rr1.max=RN-1;
function rIdx(m){if(!m) return 0;var t=new Date(RD[RN-1]+'T00:00:00');t.setMonth(t.getMonth()-m);var s=t.toISOString().slice(0,10);for(var i=0;i<RN;i++) if(RD[i]>=s) return i;return 0;}
var RPR=[['3M',3],['6M',6],['1Y',12],['2Y',24],['전체',0]];
function rSet(a,b,lab){RW.i0=a;RW.i1=b;rr0.value=a;rr1.value=b;ls('rp',lab||'');
  Array.prototype.forEach.call(document.getElementById('rk-presets').children,function(x){x.classList.toggle('on',x.textContent===lab);});
  document.getElementById('rk-d0').value=RD[a].replace(/-/g,'.');document.getElementById('rk-d1').value=RD[b].replace(/-/g,'.');
  document.getElementById('rk-rlab').textContent=(b-a+1)+'거래일';
  if(SHOWN&&!RT){RT=1;setTimeout(function(){RT=0;draw();},60);}}
(function(){var pb=document.getElementById('rk-presets');RPR.forEach(function(p){var b=document.createElement('button');b.type='button';b.textContent=p[0];b.onclick=function(){rSet(rIdx(p[1]),RN-1,p[0]);};pb.appendChild(b);});
  function onR(e){var a=+rr0.value,b=+rr1.value;if(b-a<RMIN){if(e.target===rr0) a=Math.max(0,b-RMIN);else b=Math.min(RN-1,a+RMIN);}rSet(a,b,null);}
  rr0.addEventListener('input',onR);rr1.addEventListener('input',onR);
  function pd(t){t=(t||'').trim().replace(/\s/g,'');var m,y,mo,d;
    if((m=t.match(/^(\d{2})(\d{2})(\d{2})$/))){y=2000+ +m[1];mo=+m[2];d=+m[3];}
    else if((m=t.match(/^(\d{4})[-./]?(\d{1,2})[-./]?(\d{1,2})$/))){y=+m[1];mo=+m[2];d=+m[3];}
    else if((m=t.match(/^(\d{2})[-./](\d{1,2})[-./](\d{1,2})$/))){y=2000+ +m[1];mo=+m[2];d=+m[3];}
    else if((m=t.match(/^(\d{1,2})[-./](\d{1,2})$/))){y=+RD[RN-1].slice(0,4);mo=+m[1];d=+m[2];var c=y+'-'+('0'+mo).slice(-2)+'-'+('0'+d).slice(-2);if(c>RD[RN-1]) y-=1;}
    else return null;if(mo<1||mo>12||d<1||d>31) return null;return y+'-'+('0'+mo).slice(-2)+'-'+('0'+d).slice(-2);}
  ['rk-d0','rk-d1'].forEach(function(id,k){var inp=document.getElementById(id);
    inp.addEventListener('keydown',function(e){if(e.key!=='Enter') return;var s=pd(inp.value);if(!s){inp.classList.add('bad');return;}inp.classList.remove('bad');
      var a=RW.i0,b=RW.i1,i;if(k===0){for(i=0;i<RN;i++) if(RD[i]>=s){a=i;break;}if(b-a<RMIN) b=Math.min(RN-1,a+RMIN);}else{for(i=RN-1;i>=0;i--) if(RD[i]<=s){b=i;break;}if(b-a<RMIN) a=Math.max(0,b-RMIN);}
      rSet(a,b,null);inp.blur();});inp.addEventListener('focus',function(){inp.select();});});})();

// ---- 차트 공통: [날짜, 값] 목록을 날짜 합집합 축에 ----
function lineChart(cv,list,o){
  var ds={};list.forEach(function(x){x.s.forEach(function(r){ds[r[0]]=1;});});
  var lo=RD[RW.i0],hi=RD[RW.i1],L=Object.keys(ds).filter(function(d){return d>=lo&&d<=hi;}).sort();
  var sets=list.map(function(x,j){var m={};x.s.forEach(function(r){m[r[0]]=r[1];});
    return {label:x.n,endName:x.e,borderDash:x.dash||[],data:L.map(function(d){return m[d]==null?null:m[d];}),borderColor:x.c||P[j%P.length],backgroundColor:x.c||P[j%P.length],borderWidth:o.bw||1.8,pointRadius:o.pts?1.8:0,pointHoverRadius:3,tension:0,spanGaps:true,hidden:!!x.hide,yAxisID:x.ax||'y',
      // 체결 없는 날을 건너뛴 구간 = 점선(보간한 값은 만들지 않는다) · 확인 중 = 속 빈 점
      segment:o.gap&&!x.pend?{borderDash:function(c){return c.p0.skip||c.p1.skip?[3,4]:undefined;}}:undefined,
      isPend:!!x.pend,tk:x.tk};});
  if(o.gap) sets.forEach(function(d){if(d.isPend){d.showLine=false;d.pointRadius=6;d.pointHoverRadius=7;d.pointBorderWidth=2.5;d.pointBackgroundColor='rgba(0,0,0,0)';d.pointStyle='circle';}});
  (o.stocks||[]).forEach(function(tk,j){var px=((R.stocks||{})[tk])||[];var m={};px.forEach(function(r){m[r[0]]=r[1];});
    var b=null;for(var i=0;i<L.length;i++){if(m[L[i]]!=null){b=m[L[i]];break;}}if(b==null) return;
    var last=null;sets.push({label:tk+' 주가',isStock:true,data:L.map(function(d){if(m[d]!=null) last=m[d];return last==null?null:Math.round(last/b*1000)/10;}),
      borderColor:SC[j%SC.length],backgroundColor:SC[j%SC.length],borderWidth:1.4,borderDash:[2,3],pointRadius:0,tension:0,spanGaps:true,yAxisID:'y2',hidden:true});});
  if(o.par) sets.push({label:'액면가 100',data:L.map(function(){return 100;}),borderColor:'rgba(232,255,250,.35)',borderDash:[4,4],borderWidth:1,pointRadius:0,pointHoverRadius:0,yAxisID:'y'});
  // 끝 라벨(이름 + 마지막 값) — 겹치면 아래로 밀어냄
  var endLab={id:'endLab',afterDatasetsDraw:function(ch){if(!o.end) return;var c=ch.ctx,ca=ch.chartArea,it=[];
    ch.data.datasets.forEach(function(d,i){if(!ch.isDatasetVisible(i)||d.label==='액면가 100') return;var me=ch.getDatasetMeta(i);for(var k=d.data.length-1;k>=0;k--) if(d.data[k]!=null&&me.data[k]){it.push({y:me.data[k].y,t:(d.endName||d.label)+' '+(d.isStock?nf(d.data[k],0):o.fmt(d.data[k])),c:d.borderColor});break;}});
    it.sort(function(a,b){return a.y-b.y;});for(var i=1;i<it.length;i++) if(it[i].y-it[i-1].y<15) it[i].y=it[i-1].y+15;
    c.save();c.font='600 12px -apple-system,"Malgun Gothic",sans-serif';c.textBaseline='middle';it.forEach(function(x){c.fillStyle=x.c;c.fillText(x.t,ca.right+8,x.y);});c.restore();}};
  var NICE=[10,25,50,75,100,150,200,300,500,750,1000,1500,2000];
  return new Chart(cv,{type:'line',plugins:[endLab],data:{labels:L,datasets:sets},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},layout:{padding:{right:o.end?130:4}},
    plugins:{legend:{labels:{filter:function(it,data){return !data.datasets[it.datasetIndex].isPend;},color:COL.dim,boxWidth:12,boxHeight:3,font:{size:12.5}}},tooltip:{backgroundColor:'rgba(6,30,32,.95)',borderColor:'rgba(151,252,228,.25)',borderWidth:1,titleColor:COL.text,bodyColor:COL.text,footerColor:COL.text,
      filter:function(it){return it.raw!=null&&it.dataset.label!=='액면가 100';},callbacks:{label:function(it){return ' '+it.dataset.label+'  '+(it.dataset.isStock?nf(it.raw,1)+' (기간 시작=100)':it.dataset.yAxisID==='y3'?nf(it.raw,2)+'%':o.fmt(it.raw))+(it.dataset.isPend?'  (직전 수준에서 급변 → 다음 체결로 확인)':'');},
        footer:function(its){if(!o.gap||!its.length) return '';var ch=its[0].chart,i=its[0].dataIndex,d=L[i],no=[],er=[];
          ch.data.datasets.forEach(function(s,k){if(!s.tk||s.isPend||!ch.isDatasetVisible(k)||s.data[i]!=null) return;var p=(R.cds_pending||{})[s.tk];if(p&&p.d===d) return;(((R.cds_dropped||{})[s.tk]||[]).indexOf(d)>=0?er:no).push(s.label);});
          return [].concat(no.length?['체결 없음: '+no.join(', ')]:[],er.length?['오류로 제외: '+er.join(', ')]:[]);}}}},
    scales:{x:{grid:{display:false},ticks:{color:COL.muted,maxRotation:0,autoSkip:true,maxTicksLimit:8,font:{size:12},callback:function(v){var s=this.getLabelForValue(v);return s.slice(2,7).replace('-','.');}}},
      y3:{display:'auto',position:'right',grid:{display:false},border:{display:false},title:{display:true,text:'금리 %',color:COL.muted,font:{size:11}},ticks:{color:COL.muted,font:{size:11},maxTicksLimit:6,callback:function(v){return nf(v,1)+'%';}}},
      y2:{display:'auto',position:'right',grid:{display:false},border:{display:false},title:{display:true,text:'주가 (기간 시작=100)',color:COL.muted,font:{size:11}},ticks:{color:COL.muted,font:{size:11},maxTicksLimit:6}},
      y:{type:o.log?'logarithmic':'linear',afterBuildTicks:function(ax){if(o.log) ax.ticks=NICE.filter(function(v){return v>=ax.min&&v<=ax.max;}).map(function(v){return {value:v};});},grid:{color:COL.grid},border:{display:false},title:{display:!!o.ytitle,text:o.ytitle||'',color:COL.muted,font:{size:11}},ticks:{color:COL.muted,font:{size:12},maxTicksLimit:o.log?20:7,callback:function(v){return o.log?(NICE.indexOf(Math.round(v))>=0?o.tick(v):''):o.tick(v);}}}}}});
}
var M={px:{par:true,fmt:function(v){return nf(v,2);},tick:function(v){return nf(v,0);},col:1},
       ytm:{fmt:function(v){return nf(v,2)+'%';},tick:function(v){return nf(v,1)+'%';},col:2}};
function pick(ser,col){return ser.filter(function(r){return r[col]!=null;}).map(function(r){return [r[0],r[col]];});}
var DCN={DC_BEIGNET:'Beignet (Meta Hyperion)',DC_SOPAIPILLA:'Sopaipilla (Meta El Paso)',DC_BEACONPT:'Beacon Point (Hut 8 TX)',HUT:'River Bend (Hut 8 LA)',DC_QTS_FAYETTEVILLE:'QTS Fayetteville (MSFT GA)',DC_RDMICH:'RD Michigan (Oracle MI)'};
var ST={dcg:+(ls('dcg')||0),dcm:ls('dcm')||'px',ism:ls('ism')||'px',gi:+(ls('gi')||0),ci:+(ls('ci')||0)},CH={};
function segs(id,items,cur,on){var b=document.getElementById(id);b.innerHTML='';items.forEach(function(x){var e=document.createElement('button');e.type='button';e.textContent=x[1];if(x[0]===cur) e.className='on';e.onclick=function(){on(x[0]);};b.appendChild(e);});}
function drawDC(){var GA=GO.concat(['전체']);segs('rk-dcg',GA.map(function(x,i){return [i,x];}),ST.dcg,function(i){ST.dcg=i;ls('dcg',i);drawDC();});
  segs('rk-dcm',[['px','가격'],['ytm','YTM']],ST.dcm,function(k){ST.dcm=k;ls('dcm',k);drawDC();});
  if(CH.dc) CH.dc.destroy();var m=M[ST.dcm],gr=GA[ST.dcg]||GA[0];dcTable(gr);
  var GS={'Meta':['META'],'Oracle·MSFT':['ORCL','MSFT'],'Google backstop':['GOOGL','WULF','CIFR'],'Amazon':['AMZN','CIFR'],'CoreWeave 임차':['CRWV','APLD','GLXY','CORZ'],'기타·임차인 미확인':['HUT','NVDA','CLSK'],'전체':['META','ORCL','MSFT','GOOGL','AMZN','CRWV']};
  CH.dc=lineChart(document.getElementById('rk-dc'),R.dc.filter(function(d){return gr==='전체'||d.group===gr;}).map(function(d){return {n:DCN[d.key]||dcName(d),s:pick(d.series,m.col)};}),Object.assign({stocks:GS[gr]||[]},m));}
function drawIss(){segs('rk-grp',R.groups.map(function(g,i){return [i,g[0]];}),ST.gi,function(i){ST.gi=i;ls('gi',i);drawIss();});
  segs('rk-ism',[['px','가격'],['ytm','YTM']],ST.ism,function(k){ST.ism=k;ls('ism',k);drawIss();});
  var grp=R.groups[ST.gi]||R.groups[0],m=M[ST.ism];
  var L=grp[1].map(function(tk){var i=R.issuers.filter(function(x){return x.tk===tk;})[0];
    return i?{n:tk+' '+cp(i.bond.coupon)+' '+(i.bond.maturity||'').slice(0,4),e:tk,s:pick(i.series,m.col)}:null;}).filter(Boolean);
  if(CH.iss) CH.iss.destroy();CH.iss=lineChart(document.getElementById('rk-iss'),L,Object.assign({stocks:grp[1],end:true},m));}  // 선 끝에 티커+마지막 값(11/23)
var CG=[['비교 · 로그 · 5거래일 중앙값',['ORCL','CRWV','META','GOOGL','MSFT','AMZN','SBG','SPCX']],['고위험',['CRWV','SBG','ORCL','SPCX']],['M7 + AI 반도체',['META','AMZN','GOOGL','MSFT','AAPL','TSLA','NVDA','AMD','AVGO']]];
var CNAME={AAPL:'Apple',TSLA:'Tesla',NVDA:'Nvidia',AMD:'AMD',AVGO:'Broadcom',ORCL:'Oracle',CRWV:'CoreWeave',META:'Meta',GOOGL:'Alphabet',MSFT:'Microsoft',AMZN:'Amazon',SBG:'SoftBank',SPCX:'SpaceX'};
var CCOL={AAPL:'#c8d6d4',TSLA:'#f0756a',NVDA:'#7cc44a',AMD:'#e05a9a',AVGO:'#5fb0e8',ORCL:'#3987e5',CRWV:'#e8823a',META:'#2aa58a',GOOGL:'#a463d6',MSFT:'#d4a72c',AMZN:'#d55181',SBG:'#9db3b0',SPCX:'#6cc3c1'};
// 체결 있는 날만 있는 시계열 → 날짜축 전체로 앞값 채우기 → 직전 5개 관측의 중앙값
function med5(ser){var out=[],w=[];RD.forEach(function(d){var m=null;for(var k=0;k<ser.length;k++){if(ser[k][0]<=d) m=ser[k][1];else break;}if(m==null) return;w.push(m);if(w.length>5) w.shift();var s=w.slice().sort(function(a,b){return a-b;});out.push([d,s[Math.floor(s.length/2)]]);});return out;}
function drawCDS(){segs('rk-cg',CG.map(function(g,i){return [i,g[0]];}),ST.ci,function(i){ST.ci=i;ls('ci',i);drawCDS();});
  var cmp=ST.ci===0;
  var CM=R.cds_more||{},miss=[];
  var L=CG[ST.ci][1].map(function(tk){var i=R.issuers.filter(function(x){return x.tk===tk;})[0]||(CM[tk]?{cds_series:CM[tk]}:null);if(!(i&&i.cds_series&&i.cds_series.length)){if(CM[tk]) miss.push(CNAME[tk]||tk);return null;}
    return cmp?{n:CNAME[tk]||tk,s:med5(i.cds_series),c:CCOL[tk],hide:tk==='SBG'||tk==='SPCX'}:{n:tk,tk:tk,s:i.cds_series};}).filter(Boolean);
  var PD=R.cds_pending||{},pn=CG[ST.ci][1].filter(function(tk){return PD[tk];});
  if(!cmp) pn.forEach(function(tk){L.forEach(function(x,j){if(x.tk===tk&&!x.pend) L.push({n:tk+' 확인 중',tk:tk,pend:true,c:P[j%P.length],s:[[PD[tk].d,PD[tk].bp]]});});});
  if((cmp||ST.ci===2)&&CDX.length) L.push({n:'북미 IG CDX',s:cmp?med5(CDX):CDX,c:'#ffffff'});
  if(CH.cds) CH.cds.destroy();
  if(!L.length){document.getElementById('rk-cds-sub2').textContent='CDS 시계열 없음 — scripts/risk_history.py cds 실행 필요';return;}
  document.getElementById('rk-cds-sub2').textContent=miss.length?'공개 체결 없음: '+miss.join(', '):'';
  // 확인 중 알림 + 그 종목·그 날짜(±)로 걸린 뉴스 검색 링크 — 자동 수집은 하지 않는다(뉴스 약관)
  document.getElementById('rk-cds-pend').hidden=!pn.length;document.getElementById('rk-cds-pend').innerHTML=pn.map(function(tk){var p=PD[tk],ch=Math.round((p.bp/p.ref-1)*100),t=new Date(p.d+'T00:00:00Z'),f=function(n){return new Date(t.getTime()+n*864e5).toISOString().slice(0,10);};
    var u='https://news.google.com/search?hl=en-US&gl=US&ceid=US:en&q='+encodeURIComponent('"'+CNAME[tk]+'" credit default swap after:'+f(-2)+' before:'+f(4));
    return '<div>◯ <b>확인 중</b> '+esc(tk)+' '+esc(p.d.slice(5).replace('-','/'))+' '+nf(p.bp,0)+'bp (직전 '+nf(p.ref,0)+'bp 대비 '+(ch>0?'+':'')+ch+'%, 체결 '+p.n+'건) · 다음 체결로 확인 · <a class="rk-src" href="'+esc(u)+'" target="_blank" rel="noopener">뉴스 확인↗</a></div>';}).join('');
  var stk={stocks:CG[ST.ci][1]};  // 회사 주가(기간 시작=100, 오른쪽 축) — 기본 꺼짐, 범례 클릭으로 켬
  CH.cds=lineChart(document.getElementById('rk-cds'),L,Object.assign(stk,cmp?{log:true,end:true,bw:2.2,ytitle:'bp (로그)',fmt:function(v){return nf(v,0);},tick:function(v){return nf(v,0);}}:{pts:true,gap:true,fmt:function(v){return nf(v,0)+'bp';},tick:function(v){return nf(v,0);}}));}
// 북미 IG CDX 5Y(on-the-run) 일별 체결 중앙값 bp — DTCC CFTC 지수 CDS 공개 체결
var CDX=((R.cdsvol||{}).days||[]).filter(function(r){return r[2]!=null;}).map(function(r){return [r[0],r[2]];});
var VV=+(ls('vv')||0);
function wk(d){var t=new Date(d+'T00:00:00Z'),w=(t.getUTCDay()+6)%7;t.setUTCDate(t.getUTCDate()-w);return t.toISOString().slice(0,10);}
function drawVol(){var V=R.cdsvol;if(!V||!V.days) return;
  segs('rk-vv',[[0,'건수'],[1,'최소 거래액 ($M)']],VV,function(i){VV=i;ls('vv',i);drawVol();});
  var lo=RD[RW.i0],hi=RD[RW.i1],W={},ks=[];
  V.days.forEach(function(r){if(r[0]<lo||r[0]>hi) return;var k=wk(r[0]);if(!W[k]){W[k]={};ks.push(k);}
    Object.keys(r[1]).forEach(function(tk){W[k][tk]=(W[k][tk]||0)+r[1][tk][VV];});});
  var sets=V.names.map(function(tk){return {type:'bar',label:CNAME[tk]||tk,data:ks.map(function(k){var v=W[k][tk];return v==null?0:Math.round(v*10)/10;}),backgroundColor:CCOL[tk],stack:'v'};});
  var tot=ks.map(function(k){return Object.keys(W[k]).reduce(function(a,t){return a+W[k][t];},0);});
  var li=ks.length-1;document.getElementById('rk-vol-sub').textContent='신규 체결(NEWT) · 모든 만기 · 주간(월요일 시작) 합계 · 위 기간 바'+(li>=0?' · 최근 주('+ks[li]+') '+(VV?'$'+nf(tot[li],0)+'M 이상':nf(tot[li],0)+'건')+(li>=4?' · 4주 전 '+(VV?'$'+nf(tot[li-4],0)+'M':nf(tot[li-4],0)+'건'):''):'');
  if(CH.vol) CH.vol.destroy();
  CH.vol=new Chart(document.getElementById('rk-vol'),{type:'bar',data:{labels:ks,datasets:sets},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:COL.dim,boxWidth:12,boxHeight:8}},tooltip:{callbacks:{title:function(it){return it[0].label+' 주';},footer:function(it){return '합계 '+(VV?'$'+nf(tot[it[0].dataIndex],0)+'M 이상':nf(tot[it[0].dataIndex],0)+'건');}}}},
    scales:{x:{stacked:true,grid:{display:false},ticks:{color:COL.muted,maxRotation:0,autoSkip:true,maxTicksLimit:8,callback:function(v){var s=this.getLabelForValue(v);return s.slice(2,7).replace('-','.');}}},
      y:{stacked:true,grid:{color:COL.grid},ticks:{color:COL.muted},title:{display:true,text:VV?'$M (하한)':'건',color:COL.muted}}}}});}
var BV=+(ls('bv')||0);
function bser(set,cat,f){var a=((R.breadth||{}).sets||{})[set];a=a&&a[cat];if(!a) return [];var out=[],w=[];a.forEach(function(r){w.push(f(r));if(w.length>5) w.shift();out.push([r[0],Math.round(w.reduce(function(s,v){return s+v;},0)/w.length*10)/10]);});return out;}
// r = [날짜, 상승, 하락, 보합, 52주 신고가, 52주 신저가, 거래]
var BVS=[['하락 비율 %',function(r){return r[2]/Math.max(1,r[1]+r[2])*100;},function(v){return nf(v,1)+'%';}],
         ['52주 신저가 − 신고가 (종목 수)',function(r){return r[5]-r[4];},function(v){return nf(v,0);}]];
function drawBreadth(){if(!R.breadth) return;segs('rk-bv',BVS.map(function(v,i){return [i,v[0]];}),BV,function(i){BV=i;ls('bv',i);drawBreadth();});
  var v=BVS[BV],L=[{n:'하이일드 (144A)',s:bser('a144','high yield',v[1])},{n:'하이일드 (공모)',s:bser('pub','high yield',v[1])},{n:'투자등급 (공모)',s:bser('pub','investment grade',v[1])},{n:'투자등급 (144A)',s:bser('a144','investment grade',v[1]),hide:true}];
  if(CH.br) CH.br.destroy();CH.br=lineChart(document.getElementById('rk-br'),L,{fmt:v[2],tick:v[2]});}

// ---- 맨 위 요약 타일(10/27): 숫자 하나씩 + 상태 ----
function drawSum(){var el=document.getElementById('rk-sum');if(!el) return;var Y0=new Date().getFullYear()+'-01-01',t=[];
  function last(a){return a&&a.length?a[a.length-1]:null;}
  function ytd(a){var y=(a||[]).filter(function(r){return r[0]>=Y0&&r[1]!=null;});return y.length?y.reduce(function(p,r){return r[1]>p[1]?r:p;}):null;}
  function back(a,n){if(!a||a.length<2) return null;return a[Math.max(0,a.length-1-n)][1];}
  function tile(k,v,d,go,cls){return '<div class="mx-t"'+(go?' data-go="'+go+'"':'')+(cls?' style="border-left-color:'+cls+'"':'')+'><div class="k">'+k+'</div><div class="v">'+v+'</div><div class="d">'+d+'</div></div>';}
  [['hy','하이일드 OAS'],['ccc','CCC OAS'],['bbb','BBB OAS']].forEach(function(g){var a=frs(g[0]),l=last(a),h=ytd(a);if(!l) return;var gap=h?l[1]-h[1]:null,hot=gap!=null&&gap>=0;
    t.push(tile(g[1]+' · '+md(l[0]),nf(l[1],0)+'bp',(h?(hot?'<b class="mx-up">올해 고점'+(h[0]===l[0]?' 경신':' +'+nf(gap,0))+'</b>':'올해 고점 '+nf(h[1],0)+'까지 '+nf(-gap,0)):'')+' · 20D '+sg(l[1]-back(a,20),0),'rk-hy0-card',hot?'#f0756a':''));});
  var cv=((R.cdsvol||{}).days||[]).filter(function(r){return r[2]!=null;}).map(function(r){return [r[0],r[2]];}),cl=last(cv);
  if(cl) t.push(tile('북미 IG CDX 5Y · '+md(cl[0]),nf(cl[1],0)+'bp','20일 전 대비 '+sg(cl[1]-back(cv,20),0)+'bp','rk-cds-card'));
  ['META','ORCL','CRWV'].forEach(function(tk){var i=R.issuers.filter(function(x){return x.tk===tk;})[0];if(!i) return;var c=i.cds_series||[],l=last(c);
    if(l) t.push(tile(tk+' CDS 5Y · '+md(l[0]),nf(l[1],0)+'bp',(c.length>20?'20건 전 대비 '+sg(l[1]-back(c,20),0)+'bp · ':'')+'DTCC 체결','rk-cds-card'));});
  var cw=R.issuers.filter(function(x){return x.tk==='CRWV';})[0];
  if(cw&&cw.bond.price!=null) t.push(tile('CRWV 9.75% 2031 · '+md(cw.bond.asof),nf(cw.bond.price,2)+(cw.bond.fwb?' <span class="rk-tag">FWB</span>':''),'YTM '+nf(cw.bond.ytm,2)+'% · 1M '+sg(chg(cw.series,21),2),'rk-iss-card'));
  el.innerHTML=t.join('');}
document.getElementById('rk-sum').addEventListener('click',function(e){var x=e.target.closest('[data-go]');if(!x) return;var c=document.getElementById(x.getAttribute('data-go'));if(c){c.scrollIntoView({behavior:'smooth',block:'start'});c.classList.add('mx-flash');setTimeout(function(){c.classList.remove('mx-flash');},1200);}});
var dcd=document.getElementById('rk-dc-det');if(dcd) dcd.addEventListener('toggle',function(){if(dcd.open) setTimeout(drawDC,40);});

// ---- 빅테크 자금 조달(11/04): 분기 합계 차트 + 회사×분기 달력 + 최근 30일 -------------------------
var FD=window.__FUND__;
function fq(q){return q.slice(2,4)+'.'+q.slice(5)+'Q';}
function fb(v){return v==null?'–':(v===0?'0':'$'+nf(v,1)+'B');}
// 이 카드 전용 회사 색(11/04 Jae: GOOGL·AMZN 잘 안 보임 → 서로 먼 색으로)
var FCOL={META:'#4c8dff',MSFT:'#ffd23f',GOOGL:'#2ee59d',AMZN:'#ff8a1f',ORCL:'#ff4d5e',SPCX:'#c77dff',TSLA:'#3fd5ff'};
var CURN={'$':'달러(미국)','US$':'달러(미국)','€':'유로','£':'파운드(영국)','C$':'캐나다 달러','A$':'호주 달러','CHF':'스위스 프랑','¥':'엔(일본)','JPY':'엔(일본)'};
function fA(c,v){var u=c==='¥'||c==='JPY';return c+nf(v/(u?1e9:1e9),u?0:2)+'B';}
function trHtml(tr){if(!tr||!tr.length) return '';
  var fx=tr.filter(function(x){return /^[\d.]+%$/.test(x.cpn)&&x.usd;}),w=fx.reduce(function(a,x){return a+x.usd;},0),wa=w?fx.reduce(function(a,x){return a+parseFloat(x.cpn)*x.usd;},0)/w:null;
  var dues=tr.map(function(x){return +x.due;}),cur=tr.map(function(x){return x.cur;}).filter(function(v,i,a){return a.indexOf(v)===i;});
  var h=(tr.length>1&&wa!=null?'<div style="margin:2px 0 4px"><b>가중평균 쿠폰 '+nf(wa,2)+'%</b> (고정금리 '+fx.length+'개, 달러 환산 금액 가중) · 만기 '+Math.min.apply(null,dues)+'~'+Math.max.apply(null,dues)+' · '+cur.map(function(c){return CURN[c.trim()]||c;}).join('·')+'</div>':'');
  h+='<table class="mx-tbl" style="margin-top:2px;width:auto"><thead><tr><th class="l">통화(시장)</th><th>금액</th><th>달러 환산</th><th>쿠폰</th><th>만기</th>'+(tr.some(function(x){return x.spread;})?'<th>스프레드</th>':'')+'</tr></thead><tbody>'+
    tr.map(function(x){var c=x.cur.trim();return '<tr><td class="l">'+(CURN[c]||c)+'</td><td>'+fA(c,x.amt)+'</td><td>'+(x.usd!=null?fb(x.usd):'–')+'</td><td>'+(x.cpn==='floatingrate'?'변동금리':x.cpn)+'</td><td>'+x.due+'</td>'+(tr.some(function(y){return y.spread;})?'<td>'+(x.spread?x.spread+'bp':'–')+'</td>':'')+'</tr>';}).join('')+'</tbody></table>';
  return h;}
function lnk(t,u){return u?'<a href="'+u+'" target="_blank" rel="noopener">'+t+'</a>':t;}
function ctxHtml(d,seen){var h='',x=d.ctx||{},key=JSON.stringify(x);if(seen&&x.buyers!=null){if(seen[key]) x={};else seen[key]=1;}
  if(x.buyers) h+='<div><b>매수자·수요</b> '+lnk(x.buyers,(x.buyers_src||[])[0])+'</div>';
  var pur=x.purpose?lnk(x.purpose,(x.purpose_src||[])[0]):(d.use?lnk((d.use.tags||[]).join('·')||'설명서 기재',d.url)+' <span class="x">(설명서 Use of Proceeds: '+d.use.text.slice(0,140)+'…)</span>':'');
  if(pur) h+='<div><b>목적</b> '+pur+'</div>';
  if(x.amount_note) h+='<div class="x">'+x.amount_note+'</div>';
  if(d.note) h+='<div class="x">'+d.note+'</div>';
  (d.news||[]).forEach(function(n){h+='<div class="x">뉴스: '+lnk((n.note||n.src||'기사').slice(0,160),n.url)+(n.notion?' · '+lnk('노션',n.notion):'')+'</div>';});
  return h;}
function eqHtml(e){if(!e) return '';return '<div>'+(e.kind||'증자')+(e.shares?' · '+nf(e.shares/1e6,1)+'백만 주':'')+(e.px?' × 주당 $'+nf(e.px,2):'')+(e.usd!=null?' = <b>'+fb(e.usd)+'</b>':'')+(e.kind==='전환우선주'?' (의무전환 우선주 예탁주)':'')+(/선도/.test(e.kind||'')?' (선도매도: 대금은 정산 때 들어옴)':'')+(e.kind==='ATM 한도'?' (시장가 수시 매각 한도, 실제 판매는 10-Q 현금흐름표)':'')+'</div>';}
var FV=ls('fundv')||'all';
function drawFund(){segs('rk-fund-v',[['all','모두'],['sum','합계'],['b','채권만'],['e','증자만']],FV,function(v){FV=v;ls('fundv',v);drawFund();});
  if(!FD||!FD.cos) {var s0=document.getElementById('rk-fund-sub');if(s0) s0.textContent='데이터 없음 → scripts/funding_data.py 실행 필요';return;}
  var Q=FD.quarters,O=FD.order.filter(function(t){return FD.cos[t];}),C=FD.cos,now=FD.cur||Q[Q.length-1];
  function g(t,q,k){var c=C[t].cells[q];return c&&c[k]?c[k]:0;}
  var FOFF={};try{FOFF=JSON.parse(localStorage.getItem('krflow.rk.fundoff')||'{}');}catch(e){}
  var OV=O.filter(function(t){return !FOFF[t];});
  var tb=Q.map(function(q){return OV.reduce(function(a,t){return a+g(t,q,'bond');},0);}),te=Q.map(function(q){return OV.reduce(function(a,t){return a+g(t,q,'eq');},0);});
  function sumLine(k){return Q.map(function(q){var n=0,v=0;O.forEach(function(t){if(FOFF[t]) return;var c=C[t].cells[q];if(c&&c[k]!=null&&c.span!=='h'){v+=c[k];n++;}});return n?Math.round(v*10)/10:null;});}
  function capexLine(){return sumLine('capex');}
  function hatch(col){var c=document.createElement('canvas');c.width=c.height=7;var x=c.getContext('2d');x.fillStyle=col+'33';x.fillRect(0,0,7,7);x.strokeStyle=col;x.lineWidth=1.6;
    x.beginPath();x.moveTo(0,7);x.lineTo(7,0);x.moveTo(-1,1);x.lineTo(1,-1);x.moveTo(6,8);x.lineTo(8,6);x.stroke();return x.createPattern(c,'repeat');}
  var tc=capexLine(),lt=Q.indexOf(now)-1,ratio=tc[lt]?Math.round((tb[lt]+te[lt])/tc[lt]*100):null;
  document.getElementById('rk-fund-sub').textContent=(OV.length?OV.join('·'):'선택된 회사 없음')+' · '+fq(Q[lt])+' 조달 '+fb(Math.round((tb[lt]+te[lt])*10)/10)+' (채권 '+fb(Math.round(tb[lt]*10)/10)+' · 증자 '+fb(Math.round(te[lt]*10)/10)+') vs Capex '+fb(tc[lt])+(ratio!=null?' → '+ratio+'%':'')+(FV==='all'?' · 분기마다 왼쪽 막대 = 채권(채움), 오른쪽 = 증자(빗금)':FV==='sum'?' · 막대 하나 = 채권(채움) + 증자(빗금) 합계 → Capex 선과 직접 비교':'')+' · 색 채운 점선 = 가격 확정(뉴스), 빈 점선 = 추진, 점 테두리 = 회사가 직접 빌린 사모·대출·리스 · 칸의 「연계 (SPV)」 = 회사가 차주 아닌 데이터센터 SPV·JV 부채(막대 제외) · '+fq(now)+' 진행 중 · 받은 날 '+FD.fetched;
  var ds=[],K=[['bond','채권','b',''],['bond_px','채권 가격 확정','b','px'],['bond_plan','채권 추진','b','plan'],['bond_pvt','채권 사모·리스','b','pvt'],['eq','증자','e',''],['eq_px','증자 가격 확정','e','px'],['eq_plan','증자 추진','e','plan'],['eq_pvt','증자 사모','e','pvt']];
  O.forEach(function(t){var col=FCOL[t]||'#9db3b0';K.forEach(function(k){if(FV!=='all'&&FV!=='sum'&&k[2]!==FV) return;var data=Q.map(function(q){var v=g(t,q,k[0]);return v?Math.round(v*10)/10:null;});if(!data.some(function(v){return v;})) return;
    ds.push({type:'bar',label:t+' '+k[1],tk:t,kk:k[0],dash:k[3],data:data,stack:FV==='all'?k[2]:'f',hidden:!!FOFF[t],borderWidth:0,
      backgroundColor:k[3]==='plan'?'rgba(0,0,0,0)':(k[2]==='e'?hatch(k[3]==='px'?col+'99':k[3]==='pvt'?col+'55':col):(k[3]==='px'?col+'88':k[3]==='pvt'?col+'40':col)),borderColor:col});});});
  ds.push({type:'line',label:'Capex 합계(켜진 회사)',data:tc,borderColor:'#F2FFFC',backgroundColor:'#F2FFFC',pointRadius:3,borderWidth:2,spanGaps:false,isCap:'capex',stack:'L1',order:-1});
  ds.push({type:'line',label:'FCF 합계(켜진 회사)',data:sumLine('fcf'),borderColor:'#f0756a',backgroundColor:'#f0756a',borderDash:[6,4],pointRadius:3,borderWidth:2,spanGaps:false,isCap:'fcf',stack:'L2',order:-1});
  var dashPlug={id:'fdash',afterDatasetsDraw:function(ch){var cx=ch.ctx;ch.data.datasets.forEach(function(d,i){if(!d.dash||!ch.isDatasetVisible(i)) return;
    ch.getDatasetMeta(i).data.forEach(function(el,j){if(d.data[j]==null) return;var p=el.getProps(['x','y','base','width'],true);cx.save();cx.setLineDash(d.dash==='pvt'?[1.5,2.5]:[4,3]);cx.lineWidth=d.dash==='pvt'?2:1.6;cx.strokeStyle=d.borderColor;
      cx.strokeRect(p.x-p.width/2+0.8,Math.min(p.y,p.base)+0.8,p.width-1.6,Math.abs(p.base-p.y)-1.6);cx.restore();});});}};
  if(CH.fund) CH.fund.destroy();
  CH.fund=new Chart(document.getElementById('rk-fund-c'),{data:{labels:Q.map(fq),datasets:ds},plugins:[dashPlug],
    options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
      plugins:{legend:{labels:{color:COL.dim,boxWidth:12,boxHeight:8,
          generateLabels:function(ch){var L=O.map(function(t){return {text:t,fillStyle:FCOL[t],strokeStyle:FCOL[t],lineWidth:0,hidden:!!FOFF[t],tk:t,fontColor:COL.dim};});
            ch.data.datasets.forEach(function(d,i){if(d.isCap) L.push({text:d.isCap==='fcf'?'FCF 합계':'Capex 합계',fillStyle:d.borderColor,strokeStyle:d.borderColor,lineWidth:0,hidden:!ch.isDatasetVisible(i),cap:i,fontColor:COL.dim});});return L;}},
          onClick:function(e,it,lg){var ch=lg.chart;if(it.cap!=null){ch.setDatasetVisibility(it.cap,!ch.isDatasetVisible(it.cap));ch.update();return;}
            FOFF[it.tk]=!FOFF[it.tk];if(!FOFF[it.tk]) delete FOFF[it.tk];try{localStorage.setItem('krflow.rk.fundoff',JSON.stringify(FOFF));}catch(x){}
            drawFund();}},
        tooltip:{filter:function(it){return it.raw!=null&&it.raw!==0;},callbacks:{label:function(it){return ' '+it.dataset.label+'  '+(it.raw<0?'−'+fb(-it.raw):fb(it.raw));}}}},
      scales:{x:{stacked:true,grid:{display:false},ticks:{color:COL.muted}},y:{stacked:true,grid:{color:COL.grid},ticks:{color:COL.muted,callback:function(v){return (v<0?'−$'+(-v):'$'+v)+'B';}}}}}});
  // 달력
  var mx=0;OV.forEach(function(t){Q.forEach(function(q){mx=Math.max(mx,g(t,q,'bond')+g(t,q,'eq'));});});
  var h='<thead><tr><th class="l">회사</th>'+Q.map(function(q){return '<th'+(q===now?' class="now"':'')+'>'+fq(q)+(q===now?' 진행':q>now?' 계획':'')+'</th>';}).join('')+'</tr></thead><tbody>';
  OV.forEach(function(t){h+='<tr><td class="l"><b style="color:'+FCOL[t]+'">● '+t+'</b><br><span class="x">'+C[t].name+(t==='ORCL'?' · 회계분기':'')+'</span></td>';
    Q.forEach(function(q){var c=C[t].cells[q];
      if(!c){h+='<td class="x">'+(t==='SPCX'?'상장 전':'–')+'</td>';return;}
      var f=g(t,q,'bond')+g(t,q,'eq'),pend=g(t,q,'bond_px')+g(t,q,'eq_px')+g(t,q,'bond_pvt')+g(t,q,'eq_pvt')+g(t,q,'bond_plan')+g(t,q,'eq_plan'),a=mx?0.05+0.3*f/mx:0;
      var line=function(k,lab,cls,sfx){var v=g(t,q,k);return v?'<span class="'+cls+'" data-k="'+k+'">'+lab+' '+fb(v)+(sfx||'')+'</span><br>':'';};
      h+='<td data-t="'+t+'" data-q="'+q+'" style="background:rgba(255,255,255,'+(f?a.toFixed(3):0)+')">'+line('bond','채권','b')+line('eq','증자','e')+
        line('bond_px','채권','b px',' 가격 확정')+line('eq_px','증자','e px',' 가격 확정')+line('bond_pvt','채권','b px',' 사모·리스')+line('bond_link','연계','x',' (SPV)')+line('eq_pvt','증자','e px',' 사모')+line('bond_plan','채권','b plan',' 추진')+line('eq_plan','증자','e plan',' 추진')+
        (!f&&!pend?'<span class="x">발행 없음</span><br>':'')+'<span class="c">capex '+(c.capex==null?'–':fb(c.capex))+(c.span==='h'?' (1H)':'')+'</span>'+
        (c.fcf!=null?'<br><span class="x" style="color:'+(c.fcf<0?'#f0756a':'var(--text-muted)')+'">FCF '+(c.fcf<0?'−'+fb(-c.fcf):fb(c.fcf))+'</span>':'')+'</td>';});
    h+='</tr>';});
  var tbl=document.getElementById('rk-fund-cal');tbl.innerHTML=h+'</tbody>';
  tbl.onclick=function(e){var td=e.target.closest('td[data-t]');if(!td) return;var sp=e.target.closest('span[data-k]'),only=sp?(/^bond/.test(sp.dataset.k)?'채권':'증자'):null;
    var det=document.getElementById('rk-fund-det'),c=C[td.dataset.t].cells[td.dataset.q];
    var ls=c.deals.filter(function(d){return !only||d.type===only;});
    det.hidden=false;det.innerHTML='<b style="color:'+FCOL[td.dataset.t]+'">'+td.dataset.t+' '+fq(td.dataset.q)+'</b>'+(only?' · '+only+'만':'')+' · 채권 '+fb(c.bond)+' · 증자 '+fb(c.eq)+' ('+c.eq_src+') · capex '+fb(c.capex)+(c.fcf!=null?' · FCF '+(c.fcf<0?'−'+fb(-c.fcf):fb(c.fcf))+' (영업현금 '+fb(c.ocf)+' − capex)':'')+(c.debt_cf!=null?' · 현금흐름표 장기 차입(사모·대출 포함) '+fb(c.debt_cf):'')+
      (ls.length?(function(){var seen={};return ls.map(function(d){return '<div style="margin-top:8px;padding-top:6px;border-top:1px solid rgba(151,252,228,.1)"><a href="'+d.url+'" target="_blank" rel="noopener" style="color:var(--text);text-decoration:none"><b>'+md(d.date)+' '+d.type+' '+(d.usd!=null?fb(d.usd):'')+'</b> · '+(d.status||'확정')+(d.n?' · '+d.n+'개 트랜치':'')+' · '+(d.src||'원문')+' ↗</a>'+
          ctxHtml(d,seen)+(d.type==='채권'?trHtml(d.tr):eqHtml(d.eq||{kind:d.kind,usd:d.usd}))+'</div>';}).join('');})()
        :'<div style="margin-top:6px">'+(c.eq&&c.eq_src==='현금흐름표'&&(!only||only==='증자')?'증자 '+fb(c.eq)+'는 10-Q 현금흐름표 수령액(ATM 시장가 판매 포함)이라 건별 가격 없음':'SEC 공모 서류 없음')+'</div>');};
  // 최근 30일
  var ST={'확정':'#2aa58a','가격 확정':'#3987e5','예정':'#d4a72c','추진':'#d4a72c','추진(사모)':'#d55181'};
  var r='<thead><tr><th class="l">날짜</th><th class="l">회사</th><th class="l">종류</th><th class="l">상태</th><th>금액</th><th class="l">내용</th><th class="l">출처</th></tr></thead><tbody>';
  var RSEEN={};(FD.recent||[]).filter(function(d){return !FOFF[d.tk];}).forEach(function(d){var info=d.note||'';var cx=d.ctx||{},ck=JSON.stringify(cx);if(RSEEN[ck]) cx={};else RSEEN[ck]=1;
    if(!info&&d.tr&&d.tr.length===1&&/~/.test(d.tr[0].cpn)) info='쿠폰 '+d.tr[0].cpn+' · 만기 '+d.tr[0].due+' (트랜치별 금액은 원문)';
    if(!info&&d.tr&&d.tr.length) info=d.tr.length+'개 트랜치 · 쿠폰 '+d.tr.map(function(x){return x.cpn;}).filter(function(x){return x!=='floatingrate';}).sort()[0]+'~'+d.tr.map(function(x){return x.cpn;}).filter(function(x){return x!=='floatingrate';}).sort().slice(-1)[0]+' · 만기 '+d.tr.map(function(x){return x.due;}).sort()[0]+'~'+d.tr.map(function(x){return x.due;}).sort().slice(-1)[0];
    if(!info&&d.eq) info=d.eq.kind+(d.eq.shares?' '+nf(d.eq.shares/1e6,1)+'백만 주':'')+(d.eq.px?' × $'+nf(d.eq.px,2):'');
    if(!info&&d.status==='예정') info='SEC 예비 설명서(금액·쿠폰 미기재)';
    r+='<tr><td class="l">'+md(d.date)+'</td><td class="l"><b>'+d.tk+'</b></td><td class="l">'+d.type+'</td><td class="l"><span class="rk-st" style="background:'+(ST[d.status]||'#555')+'33;color:'+(ST[d.status]||'#ccc')+'">'+d.status+'</span></td><td>'+(d.usd!=null?fb(d.usd):'–')+'</td><td class="l" style="white-space:normal;min-width:260px">'+info+(cx.buyers?'<div class="x">매수자·수요: '+lnk(cx.buyers,(cx.buyers_src||[])[0])+'</div>':'')+(cx.purpose?'<div class="x">목적: '+lnk(cx.purpose,(cx.purpose_src||[])[0])+'</div>':'')+'</td><td class="l"><a href="'+d.url+'" target="_blank" rel="noopener" style="color:var(--hl-teal)">'+d.src+' ↗</a>'+(d.sec?' · <a href="'+d.sec+'" target="_blank" rel="noopener" style="color:var(--hl-teal)">SEC ↗</a>':'')+(d.notion?' · <a href="'+d.notion+'" target="_blank" rel="noopener" style="color:var(--hl-teal)">노션 ↗</a>':'')+'</td></tr>';});
  document.getElementById('rk-fund-rec').innerHTML=r+'</tbody>';
}
function draw(){drawHY();if(!dcd||dcd.open) drawDC();drawIss();drawCDS();drawVol();drawBreadth();drawSum();drawFund();}

// ---- 부채 구조(참고) ----
var dh='';Object.keys(R.debt).forEach(function(k){var t=R.debt[k];
  dh+='<h5>'+k+'</h5><div style="overflow-x:auto"><table class="mx-tbl"><thead><tr><th class="l">일자</th><th class="l">상품</th><th>규모</th><th class="l">금리</th><th class="l">만기</th><th class="l">GPU 담보</th><th class="l">공시</th></tr></thead><tbody>'+
  t.rows.map(function(r){var o={};t.fields.forEach(function(f,i){o[f]=r[i];});
    return '<tr><td class="l">'+esc(o.date_filed)+'</td><td class="l">'+esc(o.instrument)+'</td><td>'+(o.amount?'$'+nf(o.amount/1e9,2)+'bn':'–')+'</td><td class="l">'+esc(o.rate)+'</td><td class="l">'+esc(o.maturity)+'</td><td class="l">'+(o.gpu_backed===true?'<b style="color:var(--warn)">예</b>':o.gpu_backed===false?'아니오':'–')+'</td><td class="l">'+(o.url?'<a href="'+esc(o.url)+'" target="_blank" rel="noopener" style="color:var(--hl-teal)">'+esc(o.filing||'원문')+'</a>':esc(o.filing||''))+'</td></tr>';}).join('')+'</tbody></table></div>';});
document.getElementById('rk-debt').innerHTML=dh;
// 출처별 최신일(11/23): 안내문에 실제 날짜를 쓰고, 4영업일 넘게 묵은 출처는 상단 배너(#stale)에 올린다
function lastD(a){return a&&a.length?a[a.length-1][0]:null;}
function maxD(l){return l.filter(Boolean).sort().pop()||null;}
var LD={finra:maxD(R.dc.map(function(d){return lastD(d.series);}).concat(R.issuers.filter(function(i){return i.tk!=='CRWV';}).map(function(i){return lastD(i.series);}))),
  cds:maxD(R.issuers.map(function(i){return lastD(i.cds_series);})),
  oas:R.fred&&R.fred.series?lastD(R.fred.series.hy):null,
  breadth:R.breadth&&R.breadth.sets&&R.breadth.sets.pub?lastD(R.breadth.sets.pub['high yield']):null};
function mdS(d){return d?(+d.slice(5,7))+'/'+(+d.slice(8,10)):'–';}
document.getElementById('rk-asof').textContent=(R.finra_blocked?'⚠ FINRA 수집 멈춤('+R.finra_blocked+') — 채권 가격은 마지막 값 · ':'')+'표·선 = FINRA 일별 종가(최신 '+mdS(LD.finra)+', 영업일 1일 늦음) · CDS = DTCC 공개 체결(최신 '+mdS(LD.cds)+') · ICE OAS '+mdS(LD.oas)+' · 개인 리서치용';
(function(){var MM=window.__MACRO__||{},now=new Date(),lim=4;
  function bdays(d){if(!d) return 0;var a=new Date(d.slice(0,10)+'T00:00:00'),n=0;a.setDate(a.getDate()+1);while(a<=now){var w=a.getDay();if(w!==0&&w!==6) n++;a.setDate(a.getDate()+1);}return n;}
  var src=[['FINRA 채권 가격',LD.finra],['CDS(DTCC)',LD.cds],['ICE OAS(FRED)',LD.oas],['회사채 등락(FINRA API)',LD.breadth],
    ['미 국채 금리(재무부)',MM.asof&&MM.asof.treasury&&MM.asof.treasury.date],['텀프리미엄(NY Fed)',MM.asof&&MM.asof.acm&&MM.asof.acm.date],['FedWatch',MM.fedwatch&&MM.fedwatch.asof]];
  var late=src.filter(function(x){return x[1]&&bdays(x[1])>lim;}).map(function(x){return x[0]+'('+mdS(x[1])+')';});
  if(!late.length) return;var s=document.getElementById('stale');if(!s) return;
  var msg='<span>⚠︎</span><span>수집이 멈췄을 수 있습니다 — '+late.join(', ')+' 이후 값이 '+lim+'영업일 넘게 없습니다. 맥미니 logs/risk_*.log · daily_*.log 와 data/risk/FINRA_BLOCKED 를 확인하세요.</span>';
  if(s.hidden){s.hidden=false;s.innerHTML=msg;}else s.innerHTML+='<br>'+msg;})();
var SHOWN=false;var rp0=ls('rp');var RP=RPR.filter(function(p){return p[0]===rp0;})[0]||RPR[1];rSet(rIdx(RP[1]),RN-1,RP[0]);
window.RISK={show:function(){if(!SHOWN){SHOWN=true;draw();}}};
if(!root.hidden) window.RISK.show();
})();

"""


def risk_data_json() -> str:
    rp = ROOT / "data" / "risk.json"
    return rp.read_text(encoding="utf-8") if rp.exists() else "null"

SEIBRO_JS = r"""
(function(){
'use strict';
var SB=window.__SEIBRO__;if(!SB) return;
var grid=document.getElementById('grid');if(!grid) return;
var css=getComputedStyle(document.documentElement);function cv(n){return css.getPropertyValue(n).trim();}
var COL={text:cv('--text'),dim:cv('--text-dim'),muted:cv('--text-muted'),up:cv('--up'),down:cv('--down'),grid:'rgba(151,252,228,.13)'};
var TC={SOXL:'#e8823a',MU:'#3987e5',SPCX:'#6cc3c1',KORU:'#d55181',QQQ:'#d4a72c'};
function nf(v,d){return v==null?'–':Number(v).toLocaleString('ko-KR',{minimumFractionDigits:d,maximumFractionDigits:d});}
function ls(k,v){try{if(v===undefined) return localStorage.getItem('krflow.sb.'+k);localStorage.setItem('krflow.sb.'+k,v);}catch(e){return null;}}
function el(t,c,h){var e=document.createElement(t);if(c) e.className=c;if(h!=null) e.innerHTML=h;return e;}
var sec=el('section','card');sec.id='card-seibro';
sec.innerHTML='<div class="card-head"><div><div class="card-title">한국인 미국주식 결제 (SEIBro)</div><div class="card-sub" id="sb-sub"></div></div>'+
  '<div class="card-tools"><div class="seg" id="sb-v"></div><div class="seg" id="sb-t"></div><div class="seg" id="sb-p"></div></div></div><div class="chart-box"><canvas id="sb-c"></canvas></div>'+
  '<div class="legend" style="margin-top:6px"><span class="note">출처: 한국예탁결제원 증권정보포털(SEIBro) · 단위 백만달러 · 날짜 = 미국 매매일(SEIBro 한국시간 결제일에서 하루 당김) · 종목은 그날 매수결제 상위 50위 안일 때만 값(빈칸 = 50위 밖)</span></div>';
var after=document.getElementById('card-vkospi');if(after&&after.nextSibling) grid.insertBefore(sec,after.nextSibling);else grid.appendChild(sec);
// 투자자예탁금(금투협, 억원) + 원/달러(매크로 탭 데이터)
var FL=window.__FLOWS__||{},FD=FL.dates||[],DEP=(FL.series||{}).deposit||[],MX=window.__MACRO__||{},KD=MX.dates||[],KR=(MX.series||{}).usdkrw||[];
function fxAt(d){for(var i=KD.length-1;i>=0;i--) if(KD[i]<=d&&KR[i]!=null) return KR[i];for(i=0;i<KR.length;i++) if(KR[i]!=null) return KR[i];return 1350;}
// 11/25 Jae: SEIBro 날짜는 한국시간 결제일 → 미국 매매일로 하루 당긴다(미국 휴장일 '당일'에 큰 금액·다음 날 0 으로 확인).
//   기준 달력 = 같이 받은 미국 시세 날짜(거래일). 결제일 D → D 보다 앞선 마지막 미국 거래일. 한국 휴일로 이틀치가 한 날에 몰리거나
//   휴장 다음 날 0 이 같은 미국 날로 겹치면 합친다. 보관금액(custody, 잔액)은 그대로 둔다.
var USD=(function(){var m={};Object.keys(SB.prices||{}).forEach(function(k){((SB.prices[k]||{}).px||[]).forEach(function(r){m[r[0]]=1;});});return Object.keys(m).sort();})();
function toUS(d){var lo=0,hi=USD.length-1,j=-1;while(lo<=hi){var mid=(lo+hi)>>1;if(USD[mid]<d){j=mid;lo=mid+1;}else hi=mid-1;}
  if(j>=0&&(j<USD.length-1||USD[j]>=prevWk(d))) return USD[j];return prevWk(d);}
function prevWk(d){var x=new Date(d+'T00:00:00Z');do{x.setUTCDate(x.getUTCDate()-1);}while(x.getUTCDay()===0||x.getUTCDay()===6);return x.toISOString().slice(0,10);}
function shiftRows(rows){var m={};(rows||[]).forEach(function(r){var k=toUS(r[0]),o=m[k]||(m[k]=[k,0,0]);o[1]+=r[1];o[2]+=r[2];});
  return Object.keys(m).sort().map(function(k){var o=m[k];return [k,Math.round(o[1]*100)/100,Math.round(o[2]*100)/100];}).filter(function(o){return o[1]||o[2];});}
var US=shiftRows(SB.us),TK={};Object.keys(SB.tick||{}).forEach(function(k){TK[k]=shiftRows(SB.tick[k]);});
var V=ls('v0')==null?3:+ls('v0'),PR=[['1M',1],['3M',3],['6M',6],['1Y',12],['2Y',24]],P=ls('p')||'6M',CH=null;
function since(m){var t=new Date();t.setMonth(t.getMonth()-m);return t.toISOString().slice(0,10);}
function segs(id,items,cur,on){var b=document.getElementById(id);b.innerHTML='';items.forEach(function(x){var e=el('button',x[0]===cur?'on':null,x[1]);e.type='button';e.onclick=function(){on(x[0]);};b.appendChild(e);});}
function draw(){
  segs('sb-v',[[3,'예탁금 + 미국주식 (합산)'],[0,'미국주식 순매수'],[1,'종목 순매수'],[4,'종목별 + 지수'],[2,'종목 매수액']],V,function(i){V=i;ls('v0',i);draw();});
  segs('sb-p',PR.map(function(p){return [p[0],p[0]];}),P,function(p){P=p;ls('p',p);draw();});
  var PXS=SB.prices||{},TS=ls('t')||'SOXL';
  if(V===4) segs('sb-t',Object.keys(TK).map(function(k){return [k,k];}),TS,function(k){ls('t',k);draw();});else document.getElementById('sb-t').innerHTML='';
  var lo=since(PR.filter(function(p){return p[0]===P;})[0][1]),ds,L,y1fmt=function(v){return '$'+nf(v/1000,1)+'bn';},yfmt=function(v){return '$'+nf(v,0)+'M';},tip=function(v){return '$'+nf(v,1)+'M';};
  if(V===3){
    // 날짜별: 예탁금 증감(전 영업일 대비, 조원) + 미국주식 순매수(USD × 그날 원/달러, 조원)
    var dm={},prev=null;
    FD.forEach(function(d,i){var v=DEP[i];if(v==null) return;if(prev!=null&&d>=lo) (dm[d]=dm[d]||[0,0])[0]=(v-prev)/1e4;prev=v;});
    US.forEach(function(r){if(r[0]>=lo) (dm[r[0]]=dm[r[0]]||[0,0])[1]=(r[1]-r[2])*1e6*fxAt(r[0])/1e12;});
    L=Object.keys(dm).sort();var a1=0,a2=0;
    var cumT=[],cum1=[],cum2=[];L.forEach(function(d){a1+=dm[d][0];a2+=dm[d][1];cum1.push(Math.round(a1*100)/100);cum2.push(Math.round(a2*100)/100);cumT.push(Math.round((a1+a2)*100)/100);});
    ds=[
        {type:'line',label:'합산 누적',data:cumT,borderColor:'#F2FFFC',backgroundColor:'#F2FFFC',borderWidth:2.6,pointRadius:0,tension:0,yAxisID:'y',order:1},
        {type:'line',label:'예탁금 누적',data:cum1,borderColor:'#3987e5',backgroundColor:'#3987e5',borderWidth:2,pointRadius:0,tension:0,yAxisID:'y',order:2},
        {type:'line',label:'미국주식 누적',data:cum2,borderColor:'#e8823a',backgroundColor:'#e8823a',borderWidth:2,pointRadius:0,tension:0,yAxisID:'y',order:2}];
    yfmt=function(v){return nf(v,0)+'조';};tip=function(v){return (v>0?'+':'')+nf(v,2)+'조';};
    var tA=a1+a2;
    // 잔액(수준): 예탁금(금투협, 억원) + 미국주식 보관금액(SEIBro, 종가 기준 $M × 그날 원/달러)
    var CU=SB.custody||[];
    function depAt(d,first){var j=-1;for(var i=0;i<FD.length;i++){if(DEP[i]==null) continue;if(first?FD[i]>=d:FD[i]<=d){j=i;if(first) break;}}return j<0?null:[FD[j],DEP[j]/1e4];}
    function cuAt(d,first){var j=-1;for(var i=0;i<CU.length;i++){if(first?CU[i][0]>=d:CU[i][0]<=d){j=i;if(first) break;}}return j<0?null:[CU[j][0],CU[j][1]*fxAt(CU[j][0])/1e6];}
    var d0=depAt(lo,true),c0=cuAt(lo,true),d1=depAt('9999',false),c1=cuAt('9999',false);
    var lvl=(d0&&c0&&d1&&c1)?'<br><b>잔액</b> 기준일 '+d0[0].slice(5)+': 예탁금 '+nf(d0[1],1)+'조 + 미국주식 보관 '+nf(c0[1],1)+'조 = <b>'+nf(d0[1]+c0[1],1)+'조</b> → 최신 '+d1[0].slice(5)+': 예탁금 '+nf(d1[1],1)+'조 + 미국주식 '+nf(c1[1],1)+'조 = <b>'+nf(d1[1]+c1[1],1)+'조</b> (미국주식 보관 = 종가 평가액, 주가 효과 포함)':'';
    document.getElementById('sb-sub').innerHTML='기간 합산 <b>'+(tA>0?'+':'')+nf(tA,1)+'조원</b> = 예탁금 증감 '+(a1>0?'+':'')+nf(a1,1)+'조'+(a1*a2>0?' ('+nf(a1/tA*100,0)+'%)':'')+' + 미국주식 순매수 '+(a2>0?'+':'')+nf(a2,1)+'조'+(a1*a2>0?' ('+nf(a2/tA*100,0)+'%)':'')+(a1*a2<0?' — 방향이 엇갈림(국내 예탁금 '+(a1<0?'유출':'유입')+', 미국주식 '+(a2>0?'유입':'유출')+')':'')+' · 미국주식은 그날 원/달러로 환산 · 예탁금은 금투협(T+1)'+lvl;
  }
  else if(V===4){
    var tk=TS,px=(PXS[tk]||{}).px||[],fm={},pm={};(TK[tk]||[]).forEach(function(r){if(r[0]>=lo) fm[r[0]]=Math.round((r[1]-r[2])*10)/10;});px.forEach(function(r){if(r[0]>=lo) pm[r[0]]=r[1];});
    var dm2={};Object.keys(fm).forEach(function(d){dm2[d]=1;});Object.keys(pm).forEach(function(d){dm2[d]=1;});L=Object.keys(dm2).sort();
    var nm=(PXS[tk]||{}).name||tk,acc2=0;
    ds=[{type:'bar',label:tk+' 순매수 (일별)',data:L.map(function(d){return fm[d]==null?null:fm[d];}),backgroundColor:L.map(function(d){return (fm[d]||0)>=0?COL.up:COL.down;}),yAxisID:'y',order:2},
        {type:'line',label:nm,data:L.map(function(d){return pm[d]==null?null:pm[d];}),borderColor:'#F2FFFC',backgroundColor:'#F2FFFC',borderWidth:2,pointRadius:0,tension:0,spanGaps:true,yAxisID:'y1',order:1}];
    y1fmt=function(v){return nf(v,v>=1000?0:1);};
    tip=function(v){return v;};
    var s1=0,b1=0,n1=0;(TK[tk]||[]).forEach(function(r){if(r[0]>=lo){s1+=r[1]-r[2];b1+=r[1];n1++;}});var pa=px.filter(function(r){return r[0]>=lo;});
    document.getElementById('sb-sub').innerHTML=tk+' 기간 순매수 <b>$'+nf(s1,0)+'M</b> (매수 $'+nf(b1,0)+'M, 상위 50위 안에 든 '+n1+'일) · '+nm+(pa.length>1?' '+nf(pa[0][1],1)+' → '+nf(pa[pa.length-1][1],1)+' ('+((pa[pa.length-1][1]/pa[0][1]-1)>0?'+':'')+nf((pa[pa.length-1][1]/pa[0][1]-1)*100,1)+'%)':'')+' · 막대·선 모두 미국 매매일 기준(결제일에서 하루 당김)';
  }
  else if(V===0){var rows=US.filter(function(r){return r[0]>=lo;}),acc=0;L=rows.map(function(r){return r[0];});
    ds=[{type:'bar',label:'일별 순매수',data:rows.map(function(r){return Math.round((r[1]-r[2])*10)/10;}),backgroundColor:rows.map(function(r){return r[1]-r[2]>=0?COL.up:COL.down;}),yAxisID:'y',order:2},
        {type:'line',label:'누적 순매수(기간 시작부터)',data:rows.map(function(r){acc+=r[1]-r[2];return Math.round(acc);}),borderColor:'#F2FFFC',backgroundColor:'#F2FFFC',borderWidth:2,pointRadius:0,tension:0,yAxisID:'y1',order:1}];
    var tb=rows.reduce(function(s,r){return s+r[1];},0),tsl=rows.reduce(function(s,r){return s+r[2];},0),la=rows[rows.length-1];
    document.getElementById('sb-sub').innerHTML='기간 매수 $'+nf(tb/1000,1)+'bn · 매도 $'+nf(tsl/1000,1)+'bn · <b>순매수 $'+nf((tb-tsl)/1000,2)+'bn</b>'+(la?' · 최신 '+la[0].slice(5)+' 순 '+nf(la[1]-la[2],0)+'$M':'');}
  else{var dm={};Object.keys(TK).forEach(function(k){TK[k].forEach(function(r){if(r[0]>=lo) dm[r[0]]=1;});});US.forEach(function(r){if(r[0]>=lo) dm[r[0]]=1;});L=Object.keys(dm).sort();
    ds=Object.keys(TK).map(function(k){var m={};TK[k].forEach(function(r){m[r[0]]=V===1?Math.round((r[1]-r[2])*10)/10:r[1];});
      return {type:V===1?'bar':'line',label:k,data:L.map(function(d){return m[d]==null?null:m[d];}),backgroundColor:TC[k]||'#9db3b0',borderColor:TC[k]||'#9db3b0',borderWidth:1.8,pointRadius:0,spanGaps:false,tension:0,yAxisID:'y'};});
    var sums=Object.keys(TK).map(function(k){var s=0,b=0;TK[k].forEach(function(r){if(r[0]>=lo){s+=r[1]-r[2];b+=r[1];}});return k+' 순 '+nf(s,0)+' / 매수 '+nf(b,0);});
    document.getElementById('sb-sub').innerHTML='기간 합계($M): '+sums.join(' · ');}
  if(CH) CH.destroy();
  CH=new Chart(document.getElementById('sb-c'),{type:'bar',data:{labels:L,datasets:ds},options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{display:true,labels:{color:COL.dim,boxWidth:12,boxHeight:3,font:{size:12.5}}},tooltip:{backgroundColor:'rgba(6,30,32,.95)',borderColor:'rgba(151,252,228,.25)',borderWidth:1,titleColor:COL.text,bodyColor:COL.text,
      filter:function(it){return it.raw!=null;},callbacks:{label:function(it){return ' '+it.dataset.label+'  '+(V===4?(it.dataset.yAxisID==='y1'?nf(it.raw,2):'$'+nf(it.raw,1)+'M'):tip(it.raw));}}}},
    scales:{x:{stacked:false,grid:{display:false},ticks:{color:COL.muted,maxRotation:0,autoSkip:true,maxTicksLimit:8,font:{size:12},callback:function(v){var s=this.getLabelForValue(v);return s.slice(2,7).replace('-','.')+(L.length<70?'.'+s.slice(8):'');}}},
      y:{stacked:false,grid:{color:function(g){return g.tick&&g.tick.value===0?'rgba(151,252,228,.3)':COL.grid;}},border:{display:false},ticks:{color:COL.muted,font:{size:12},maxTicksLimit:7,callback:function(v){return yfmt(v);}}},
      y1:{display:V===0||V===4,position:'right',grid:{display:false},border:{display:false},ticks:{color:'#F2FFFC',font:{size:12},maxTicksLimit:6,callback:function(v){return y1fmt(v);}}}}}});
}
var shown=false;function show(){if(!shown){shown=true;draw();}else if(CH) CH.resize();}
window.SEIBRO={show:show};
if(!document.getElementById('tab-market').hidden) show();
document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-tab=market],[data-top=flow]');if(t) setTimeout(function(){if(!document.getElementById('tab-market').hidden) show();},50);});
})();

"""


def seibro_data_json() -> str:
    p = ROOT / "data" / "seibro.json"
    return p.read_text(encoding="utf-8") if p.exists() else "null"


def _fund_json() -> str:
    p = ROOT / "data" / "funding.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _pb_json() -> str:
    p = ROOT / "data" / "pce_breadth.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _pce_json() -> str:
    p = ROOT / "data" / "pce.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _emp_json() -> str:
    p = ROOT / "data" / "emp.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _cons_json() -> str:
    """scripts/consensus_data.py — 시장 예상치·첫 발표치(기준월별). FF 원장(events)은 화면에 안 씀."""
    p = ROOT / "data" / "consensus.json"
    if not p.exists():
        return "null"
    d = json.loads(p.read_text(encoding="utf-8"))
    return json.dumps({"cons": d.get("cons", {}), "updated": d.get("updated"), "ok": d.get("ok")}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _claims_json() -> str:
    p = ROOT / "data" / "claims.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _retail_json() -> str:
    p = ROOT / "data" / "retail.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def _ppi_json() -> str:
    p = ROOT / "data" / "ppi.json"
    return p.read_text(encoding="utf-8").replace("</", "<\\/") if p.exists() else "null"


def macro_html() -> str:
    return MACRO_HTML.replace("__LINKS__", _links_html()).replace("__PPIDATA__", _ppi_json()).replace("__RETAILDATA__", _retail_json()).replace("__EMPDATA__", _emp_json()).replace("__CONSDATA__", _cons_json()).replace("__CLAIMSDATA__", _claims_json()).replace("__PCEDATA__", _pce_json()).replace("__PBDATA__", _pb_json()).replace("__FUNDDATA__", _fund_json())


def macro_data_json() -> str:
    return MACRO_PATH.read_text(encoding="utf-8") if MACRO_PATH.exists() else "null"
