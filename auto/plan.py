"""영업계획 월력 탭 보조 모듈 (달력 HTML 렌더링 · 추천 부대 산정 · 저장/불러오기).

- 계획 데이터: DataFrame(날짜, 구분[본부장/담당], 부대, 내용)
- 달력 표기: [구분] 아래에 '부대/내용' 한 줄씩 (기존 엑셀 영업계획 양식과 동일)
"""
import calendar
import html
import json
from datetime import date, datetime

import pandas as pd

from auto.units import normalize_unit

CATS = ["본부장", "담당"]
CAT_COLOR = {"본부장": "#b99cf5", "담당": "#4fc3d4"}
COLS = ["날짜", "구분", "부대", "내용"]
WEEKDAYS = ["일요일", "월요일", "화요일", "수요일", "목요일", "금요일", "토요일"]

# 공휴일 (대체공휴일 포함) — 연도가 바뀌면 추가
HOLIDAYS = {
    date(2026, 1, 1): "신정", date(2026, 2, 16): "설날", date(2026, 2, 17): "설날", date(2026, 2, 18): "설날",
    date(2026, 3, 1): "삼일절", date(2026, 3, 2): "대체공휴일", date(2026, 5, 1): "근로자의 날",
    date(2026, 5, 5): "어린이날", date(2026, 5, 24): "부처님오신날", date(2026, 5, 25): "대체공휴일",
    date(2026, 6, 3): "지방선거", date(2026, 6, 6): "현충일", date(2026, 8, 15): "광복절",
    date(2026, 8, 17): "대체공휴일", date(2026, 9, 24): "추석", date(2026, 9, 25): "추석", date(2026, 9, 26): "추석",
    date(2026, 10, 3): "개천절", date(2026, 10, 5): "대체공휴일", date(2026, 10, 9): "한글날",
    date(2026, 12, 25): "성탄절",
}


def ck(d: date, cat: str) -> str:
    """셀 키: 'YYYY-MM-DD|구분'"""
    return f"{d.isoformat()}|{cat}"


def lines(text) -> list[str]:
    return [l.strip() for l in str(text or "").splitlines() if l.strip()]


def month_counts(cells: dict, year: int, month: int) -> dict:
    n = {c: 0 for c in CATS}
    for k, v in cells.items():
        d, c = k.split("|")
        if d.startswith(f"{year}-{month:02d}-") and c in n:
            n[c] += len(lines(v))
    return n


def planned_map(cells: dict, year: int, month: int) -> dict:
    """상위 부대명 -> 이번 달 계획 일자 목록 (각 줄의 '/' 앞이 부대명)."""
    out = {}
    for k, v in cells.items():
        d, _ = k.split("|")
        if not d.startswith(f"{year}-{month:02d}-"):
            continue
        for ln in lines(v):
            u = normalize_unit(ln)
            if u and not u.startswith("※"):   # ※ = 회의 등 일정 (부대 아님)
                out.setdefault(u, []).append(int(d[-2:]))
    return out


# ── 월력 입력칸 CSS (스트림릿 위젯용) + 추천 카드 ──
CSS = """
.pc-title{font-size:26px;font-weight:700;margin:0 0 8px;padding:4px 10px;background:#1d2230;border-radius:8px}
.wd{font-size:13px;font-weight:600;color:#aab1bf;padding:4px 2px;border-bottom:2px solid #3a4152;margin-bottom:4px}
.pc .dn,.dn{font-size:14px;font-weight:700;color:#d6d9e0;margin:2px 0 2px}
.dn.sun{color:#f06c6c}.dn.out{opacity:.45}.dn .hn{font-size:10.5px;font-weight:500;margin-left:4px}
.dn.today span.tdy{background:#6c8ef5;color:#fff;border-radius:6px;padding:0 6px}
[class*="st-key-wk_"]{padding:2px 4px 6px;border-bottom:1px dotted #3a4152;border-radius:6px}
.st-key-wk_1,.st-key-wk_3,.st-key-wk_5{background:#1b2030}
[class*="st-key-plb_"] textarea,[class*="st-key-plt_"] textarea{font-size:12px !important;line-height:1.35 !important;padding:5px 7px !important;min-height:56px !important}
[class*="st-key-plb_"] textarea{color:#b99cf5 !important}
[class*="st-key-plt_"] textarea{color:#4fc3d4 !important}
[class*="st-key-plb_"] textarea::placeholder{color:#6b5a96 !important}
[class*="st-key-plt_"] textarea::placeholder{color:#2f6f7a !important}
[class*="st-key-plb_"],[class*="st-key-plt_"]{margin-bottom:-10px}
[class*="st-key-pl_rp_"] button{padding:2px 7px !important;min-height:30px !important}
[class*="st-key-pl_rp_"] [data-testid="stButtonGroup"]{flex-wrap:wrap;gap:4px}
.pcs{display:flex;gap:8px;flex-wrap:wrap;margin:2px 0 8px}
.pcs span{font-size:12px;padding:2px 9px;border-radius:999px;background:#1d2230;border:1px solid #2a2f3a;color:#aab1bf}
.rc{border:1px solid #2a2f3a;border-radius:10px;padding:9px 11px;margin-bottom:8px;background:#161a23}
.rc .rh{display:flex;align-items:center;gap:7px;margin-bottom:4px;flex-wrap:wrap}
.rc .rk{display:inline-flex;width:20px;height:20px;border-radius:50%;background:#26314f;color:#8fb0ff;font-size:11.5px;font-weight:700;align-items:center;justify-content:center}
.rc .rn{font-size:14px;font-weight:700}
.rc .pr{margin-left:auto;font-size:10.5px;padding:1px 7px;border-radius:6px;background:#3a2530;color:#f09aa0}
.rc .pr.m{background:#3a3325;color:#f0c27c}.rc .pr.l{background:#25303a;color:#8fb0ff}
.rc .pl{font-size:10.5px;padding:1px 7px;border-radius:6px;background:#1f3a2e;color:#6fd8a0}
.rc ul{margin:0;padding:0;list-style:none}
.rc li{font-size:12px;color:#b4bac6;padding:2px 0;line-height:1.4}
.tg{display:inline-block;font-size:10px;font-weight:600;padding:0 5px;border-radius:4px;margin-right:5px}
.tg.down{background:#3a2530;color:#f09aa0}.tg.low{background:#3a3325;color:#f0c27c}
.tg.keep{background:#25303a;color:#8fb0ff}.tg.up{background:#1f3a2e;color:#6fd8a0}
"""


# ── 인쇄용 문서 ──────────────────────────────────
PRINT_CSS = """
@page{size:A4 landscape;margin:8mm}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:'Malgun Gothic','Apple SD Gothic Neo','Noto Sans KR',sans-serif;color:#111;margin:0}
h1{font-size:20pt;margin:0 0 4px;padding:3px 8px;background:#e6e6e6}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th{font-size:10pt;padding:3px 0;border-bottom:2px solid #333}
td{height:23mm;vertical-align:top;padding:2px 4px;border-bottom:1px dotted #777;border-right:1px dotted #ddd;font-size:8pt;line-height:1.3;overflow:hidden}
tr.alt td{background:#efefef}
.dn{font-size:9.5pt;font-weight:700}.sun{color:#d33}.out .dn{color:#aaa}.out .en{opacity:.6}
.hn{font-size:7pt;font-weight:500;margin-left:3px}
.ct{font-size:6.5pt;opacity:.7;margin-top:1px}
.b{color:#5b2d9e}.t{color:#0a6f7d}
.memo{margin-top:6px;border:1px solid #999;border-radius:4px;padding:4px 8px;font-size:9pt;white-space:pre-wrap;page-break-inside:avoid}
.memo b{font-size:9.5pt}
.noprint{margin:8px 0}
@media print{.noprint{display:none}}
"""


def render_print_html(year: int, month: int, cells: dict, memo: str = "") -> str:
    weeks = calendar.Calendar(firstweekday=6).monthdatescalendar(year, month)
    head = "".join(f"<th>{w}</th>" for w in WEEKDAYS)
    rows = []
    for wi, wk in enumerate(weeks):
        tds = []
        for d in wk:
            hol = HOLIDAYS.get(d)
            hn = f"<span class='hn'>{html.escape(hol)}</span>" if hol else ""
            body = ""
            for c, cls in (("본부장", "b"), ("담당", "t")):
                ls = lines(cells.get(ck(d, c), ""))
                if ls:
                    body += f"<div class='ct {cls}'>[{c}]</div>" + "".join(f"<div class='en {cls}'>{html.escape(l)}</div>" for l in ls)
            tds.append(f"<td class='{'out' if d.month != month else ''}'><div class='dn{' sun' if d.weekday() == 6 or hol else ''}'>{d.day}{hn}</div>{body}</td>")
        rows.append(f"<tr class='{'alt' if wi % 2 else ''}'>{''.join(tds)}</tr>")
    memo_html = f"<div class='memo'><b>메모</b>\n{html.escape(memo)}</div>" if memo.strip() else ""
    return (f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><title>{year}년 {month}월 영업계획</title>"
            f"<style>{PRINT_CSS}</style></head><body><div class='noprint'><button onclick='window.print()'>인쇄</button></div>"
            f"<h1>{year}년 {month}월 영업계획</h1><table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>{memo_html}</body></html>")


def print_button_html(doc: str, label: str = "🖨 인쇄") -> str:
    """새 창에 인쇄용 문서를 열고 인쇄 대화상자를 띄우는 버튼 (스트림릿 components.html용)."""
    payload = json.dumps(doc, ensure_ascii=False).replace("</", "<\\/")
    return f"""<button id="b" style="width:100%;height:36px;border-radius:8px;border:1px solid #6c8ef5;background:#6c8ef5;color:#fff;font-size:14px;font-weight:600;cursor:pointer;font-family:sans-serif">{label}</button>
<script>const H={payload};
document.getElementById('b').onclick=function(){{const w=window.open('','_blank');
if(!w){{alert('팝업이 차단되었습니다. 팝업 허용 후 다시 눌러주세요.');return;}}
w.document.open();w.document.write(H);w.document.close();w.focus();setTimeout(function(){{w.print();}},500);}};</script>"""


# ── 추천 부대 ────────────────────────────────────
def recommend(pv: pd.DataFrame, base: int, closed: int, fmt, topn: int = 5) -> list[dict]:
    """부대별 매출 피벗(월 컬럼)으로 영업 우선순위와 근거를 산정.
    영업 전략 인사이트 탭과 같은 기준(3개월 연속 하락·당월 급감·하위/핵심 부대 등)을 점수화한다."""
    cols = sorted(int(c) for c in pv.columns)
    prev = base - 1
    lbl = "예정" if base > closed else "매출"

    def v(u, m):
        return float(pv.at[u, m]) if m in pv.columns else 0.0

    upto = [m for m in cols if m <= base]
    if not upto:
        return []
    cum = pv[upto].sum(axis=1)
    act = (pv[upto] > 0).sum(axis=1) / max(len(upto), 1)
    pos = cum[cum > 0].sort_values()
    low = list(pos.index[:topn])
    steady = cum[(act >= 0.8) & (cum > 0)].sort_values(ascending=False)
    keep = [u for u in steady.index if u not in low][:topn]

    out = []
    for u in pv.index:
        if cum[u] <= 0:
            continue
        score, why = 0, []
        a, b, c = v(u, prev - 2), v(u, prev - 1), v(u, prev)
        cur, p = v(u, base), v(u, prev)
        if a > 0 and a > b > c:
            score += 3
            why.append(("down", "3개월 연속 하락", f"{prev - 2}→{prev}월 {fmt(a)}→{fmt(b)}→{fmt(c)} ({(c - a) / a * 100:+.0f}%)"))
        if p > 0 and cur < p * 0.5:
            score += 3
            why.append(("down", f"{base}월 {lbl} " + ("없음" if cur == 0 else "급감"),
                        f"{prev}월 {fmt(p)} → {base}월 {fmt(cur)}" + (f" ({(cur - p) / p * 100:+.0f}%)" if cur else "")))
        elif b > 0 and c <= b * 0.7:
            score += 1
            why.append(("down", "전월 대비 감소", f"{prev - 1}월 {fmt(b)} → {prev}월 {fmt(c)} ({(c - b) / b * 100:+.0f}%)"))
        if u in low:
            score += 2
            why.append(("low", "누적 매출 하위", f"1–{base}월 {fmt(cum[u])} · 하위 {topn}곳 · 매출 회복 대상"))
        if u in keep:
            score += 1
            why.append(("keep", "핵심 유지", f"매출 발생 월 {act[u] * 100:.0f}% · 누적 {fmt(cum[u])} · 이탈 방지"))
        if 0 < a < b < c:
            score += 1
            why.append(("up", "3개월 연속 상승", f"{fmt(a)}→{fmt(b)}→{fmt(c)} · 품목 확대 제안"))
        if score > 0:
            out.append(dict(unit=u, score=score, why=why, cum=float(cum[u])))
    out.sort(key=lambda r: (-r["score"], r["cum"]))
    return out


def render_reco(recs: list[dict], planned: dict, start: int = 1) -> str:
    if not recs:
        return "<div class='rc'>추천할 부대가 없습니다.</div>"
    cards = []
    for i, r in enumerate(recs, start):
        lv, cls = ("최우선", "") if r["score"] >= 5 else ("우선", "m") if r["score"] >= 3 else ("관리", "l")
        days = planned.get(r["unit"])
        chip = f"<span class='pl'>계획됨 {', '.join(f'{d}일' for d in sorted(days))}</span>" if days else ""
        li = "".join(f"<li><span class='tg {k}'>{html.escape(t)}</span>{html.escape(d)}</li>" for k, t, d in r["why"])
        cards.append(f"<div class='rc'><div class='rh'><span class='rk'>{i}</span><span class='rn'>{html.escape(r['unit'])}</span>"
                     f"{chip}<span class='pr {cls}'>{lv}</span></div><ul>{li}</ul></div>")
    return "".join(cards)


# ── 저장 / 불러오기 ──────────────────────────────
def to_json(cells: dict, memo: dict) -> str:
    return json.dumps({"cells": dict(sorted(cells.items())), "memo": memo}, ensure_ascii=False, indent=1)


def from_json(text: str):
    data = json.loads(text)
    cells = {k: str(v) for k, v in data.get("cells", {}).items() if v}
    for r in data.get("plan", []):          # 이전 형식(행 단위) 호환
        k = ck(datetime.strptime(r["날짜"], "%Y-%m-%d").date(), r["구분"])
        ln = (str(r.get("부대", "")).strip() + ("/" + str(r["내용"]).strip() if str(r.get("내용", "")).strip() and str(r.get("부대", "")).strip() else str(r.get("내용", "")).strip()))
        if ln:
            cells[k] = (cells[k] + "\n" if k in cells else "") + ln
    return cells, {str(k): str(v) for k, v in data.get("memo", {}).items()}
