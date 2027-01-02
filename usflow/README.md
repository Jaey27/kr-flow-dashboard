# usflow: 한국인 해외주식 매매 TOP 50

SEIBro(한국예탁결제원) 공개 통계로 만드는 화면. 2025년 1월부터 주간·일간, 미국 / 미국+해외.

- 화면: `docs/usflow.html` (대시보드 상단 「해외주식 TOP 50」 탭에서 iframe으로 표시)
- 실행: `python -X utf8 usflow/run.py` → 수집(collect.py) → 티커·시총·주가(meta.py) → 화면 자료(build.py) → 게시
- 주간 코멘트: `usflow/notes_new.json`을 쓰고 `python -X utf8 usflow/run.py notes` → 검사 통과 시 `notes.json`에 합쳐 게시

## 자료의 한계
- SEIBro는 국가·정렬(매수·매도·순매수)마다 상위 50개만 공개. ETF를 빼면 50개보다 적은 기간이 있음
- 한 종목이 매수·매도·순매수 어느 상위 50에도 없으면 0이 아니라 '확인 안 됨'
- 주간 목록에 없고 일간 목록에만 있는 종목은 확인된 날만 더한 값(partial=1, 화면의 ≥)
- SEIBro 날짜 = 미국 매매일 다음 평일
- 시총은 항상 현재 기준(과거 시점 시총이 아님)

## 파일
| 파일 | 내용 |
|---|---|
| `docs/usflow/meta.json` | 종목 목록(번호 순서), 주·일 목록, 기준일 |
| `docs/usflow/w/YYYY-MM.json`, `d/YYYY-MM.json` | 기간별 매수·매도(천 달러) |
| `docs/usflow/s/종목.json` | 종목별 지난달까지 주가·매매. 이번 달은 `now.json` |
| `docs/usflow/cum.json` | 누적 순매수·편입 주·수익률 |
| `docs/usflow/notes.json` | 주간 코멘트 |
| `usflow/raw`, `px`, `brief.json` | 이 PC에만 있음(.gitignore) |
