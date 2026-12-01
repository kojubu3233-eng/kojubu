"""엑셀처럼 조작하는 월력 입력 컴포넌트 (Streamlit Components v2, 양방향).

- 방향키: 셀 이동 / Enter: 입력 완료(아래 셀로 이동) / Alt+Enter: 셀 안 줄바꿈
- Tab·Shift+Tab: 좌우 이동 / F2 또는 더블클릭: 기존 내용 수정 / Esc: 취소 / Delete: 비우기
- Ctrl+C·X·V: 셀 복사·잘라내기·붙여넣기
- 한글 IME 조합 중 Enter·방향키는 조합이 끝난 뒤 처리
- 입력 완료 시 수정된 셀만 Python으로 전달 (setStateValue('edits'))
"""
import streamlit as st

HTML = '<div class="cal"></div>'

CSS = """
:host{display:block}
.cal{font-family:"Source Sans","Source Sans Pro","Noto Sans KR","Malgun Gothic",sans-serif;color:#d6d9e0;user-select:none;-webkit-user-select:none}
.ttl{font-size:20px;font-weight:700;padding:3px 10px;background:#1d2230;border-radius:8px;margin-bottom:4px}
.grid{position:relative;display:grid;grid-template-columns:repeat(7,minmax(0,1fr))}
.wd{font-size:12.5px;font-weight:600;color:#aab1bf;padding:3px 6px;border-bottom:2px solid #3a4152}
.num{font-size:12.5px;font-weight:700;padding:3px 6px 0}
.num.sun{color:#f06c6c}.num.out{opacity:.45}.num .hn{font-size:10px;font-weight:500;margin-left:4px}
.tdy{background:#6c8ef5;color:#fff;border-radius:5px;padding:0 5px}
.cell{padding:1px 6px 3px;min-height:26px;border-right:1px dotted #232836;font-size:12px;line-height:1.35;cursor:cell;overflow-wrap:anywhere;box-sizing:border-box}
.cell .lab{display:block;font-size:10.5px;opacity:.7}
.cell .ln{white-space:pre-wrap}
.cell.b{color:#b99cf5}.cell.t{color:#4fc3d4;border-bottom:1px dotted #3a4152}
.alt{background:#1b2030}
.cell.sel{outline:2px solid #6c8ef5;outline-offset:-2px;background:rgba(108,142,245,.14)}
.ed{position:absolute;opacity:0;pointer-events:none;z-index:5}
.ed.on{opacity:1;pointer-events:auto}
.ed textarea{display:block;width:100%;box-sizing:border-box;resize:none;border:2px solid #6c8ef5;border-radius:3px;background:#0e1117;color:#e6e8ee;font:inherit;font-size:12px;line-height:1.35;padding:14px 5px 3px;overflow:hidden;outline:none;min-height:26px}
.ed .elab{position:absolute;left:7px;top:3px;font-size:10.5px;opacity:.75;pointer-events:none}
.ed.b .elab{color:#b99cf5}.ed.t .elab{color:#4fc3d4}
"""

JS = r"""
export default function(component) {
  const { data, parentElement, setStateValue } = component;
  let S = parentElement.__calState;
  if (S) { S.set = setStateValue; return; }          // 재실행(데이터 갱신)은 화면·선택 상태를 유지
  S = parentElement.__calState = { set: setStateValue, edits: {}, n: 0 };

  const root = parentElement.querySelector('.cal');
  const WD = ['일요일','월요일','화요일','수요일','목요일','금요일','토요일'];
  const CATS = ['본부장','담당'];
  const pad = n => String(n).padStart(2, '0');
  const iso = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
  const vals = Object.assign({}, data.cells || {});
  const Y = data.year, M = data.month;
  const first = new Date(Y, M-1, 1);
  const nDays = new Date(Y, M, 0).getDate();
  const weeks = Math.ceil((first.getDay() + nDays) / 7);

  let html = `<div class="ttl">${Y}년 ${M}월</div><div class="grid">`;
  html += WD.map(w => `<div class="wd">${w}</div>`).join('');
  const cellKeys = [];                                 // cellKeys[r][c] = {key, iso, cat}
  for (let w = 0; w < weeks; w++) {
    const alt = (w % 2) ? ' alt' : '';
    const days = [];
    for (let c = 0; c < 7; c++) days.push(new Date(Y, M-1, 1 - first.getDay() + w*7 + c));
    days.forEach((d, c) => {
      const k = iso(d), hol = (data.holidays || {})[k];
      const cls = 'num' + alt + ((c === 0 || hol) ? ' sun' : '') + (d.getMonth() !== M-1 ? ' out' : '');
      const dn = (k === data.today) ? `<span class="tdy">${d.getDate()}</span>` : d.getDate();
      html += `<div class="${cls}">${dn}${hol ? `<span class="hn">${hol}</span>` : ''}</div>`;
    });
    CATS.forEach((cat, ci) => {
      const row = [];
      days.forEach((d, c) => {
        const k = iso(d);
        row.push({ key: k + '|' + cat, cat });
        html += `<div class="cell ${ci ? 't' : 'b'}${alt}" data-r="${2*w+ci}" data-c="${c}"></div>`;
      });
      cellKeys.push(row);
    });
  }
  html += `<div class="ed"><span class="elab"></span><textarea rows="1" spellcheck="false" autocomplete="off"></textarea></div></div>`;
  root.innerHTML = html;

  const grid = root.querySelector('.grid');
  const ed = root.querySelector('.ed'), ta = ed.querySelector('textarea'), elab = ed.querySelector('.elab');
  const R = cellKeys.length;
  const cellEl = (r, c) => grid.querySelector(`.cell[data-r="${r}"][data-c="${c}"]`);
  const esc = s => s.replace(/[&<>]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));

  function paint(r, c) {
    const { key, cat } = cellKeys[r][c];
    const v = vals[key] || '';
    cellEl(r, c).innerHTML = `<span class="lab">[${cat}]</span>` + v.split('\n').filter(Boolean).map(l => `<div class="ln">${esc(l)}</div>`).join('');
  }
  for (let r = 0; r < R; r++) for (let c = 0; c < 7; c++) paint(r, c);

  let sel = null, mode = 'sel', typed = false, pending = null, orig = '';
  const norm = t => t.replace(/\r/g, '').split('\n').map(s => s.trim()).filter(Boolean).join('\n');

  function place() {
    const el = cellEl(sel.r, sel.c);
    ed.style.left = el.offsetLeft + 'px'; ed.style.top = el.offsetTop + 'px'; ed.style.width = el.offsetWidth + 'px';
    ta.style.height = 'auto';
    ta.style.height = Math.max(el.offsetHeight, mode === 'edit' ? ta.scrollHeight + 2 : 0) + 'px';
  }
  function select(r, c, focus = true) {
    r = Math.max(0, Math.min(R - 1, r)); c = Math.max(0, Math.min(6, c));
    if (sel) cellEl(sel.r, sel.c).classList.remove('sel');
    sel = { r, c };
    cellEl(r, c).classList.add('sel');
    const { cat } = cellKeys[r][c];
    elab.textContent = `[${cat}]`; ed.classList.toggle('b', r % 2 === 0); ed.classList.toggle('t', r % 2 === 1);
    mode = 'sel'; typed = false; ed.classList.remove('on'); ta.value = '';
    place();
    if (focus) ta.focus({ preventScroll: true });
  }
  function startEdit(withText, isTyped) {
    mode = 'edit'; typed = isTyped;
    const { key } = cellKeys[sel.r][sel.c];
    orig = vals[key] || '';
    if (withText) { ta.value = orig; }
    ed.classList.add('on'); place();
    ta.focus({ preventScroll: true });
    if (withText) ta.setSelectionRange(ta.value.length, ta.value.length);
  }
  function setValue(r, c, text) {
    const { key } = cellKeys[r][c];
    const v = norm(text);
    if ((vals[key] || '') === v) return;
    if (v) vals[key] = v; else delete vals[key];
    S.edits[key] = v;
    paint(r, c);
    S.set('edits', { cells: Object.assign({}, S.edits), n: ++S.n });
  }
  function commit() {
    if (mode !== 'edit') return;
    setValue(sel.r, sel.c, ta.value);
  }
  function move(dr, dc) {
    const { r, c } = sel; select(r + dr, c + dc);
  }
  function act(code, alt, shift) {                       // 편집 중 이동·완료 키
    if (code === 'Enter') {
      if (alt) { ta.setRangeText('\n', ta.selectionStart, ta.selectionEnd, 'end'); place(); return true; }
      commit(); move(shift ? -1 : 1, 0); return true;
    }
    if (code === 'Tab') { commit(); move(0, shift ? -1 : 1); return true; }
    if (typed) {
      if (code === 'ArrowUp') { commit(); move(-1, 0); return true; }
      if (code === 'ArrowDown') { commit(); move(1, 0); return true; }
      if (code === 'ArrowLeft') { commit(); move(0, -1); return true; }
      if (code === 'ArrowRight') { commit(); move(0, 1); return true; }
    }
    return false;
  }

  ta.addEventListener('keydown', e => {
    const comp = e.isComposing || e.keyCode === 229;
    if (comp) {                                          // 한글 조합 중: 조합 종료 후 처리
      if (['Enter','Tab','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))
        pending = { code: e.code, alt: e.altKey, shift: e.shiftKey };
      return;
    }
    if (mode === 'sel') {
      const k = e.code;
      if (e.ctrlKey || e.metaKey) return;                // 복사·붙여넣기는 아래 clipboard 이벤트가 처리
      if (k === 'ArrowUp') { move(-1, 0); e.preventDefault(); }
      else if (k === 'ArrowDown') { move(1, 0); e.preventDefault(); }
      else if (k === 'ArrowLeft') { move(0, -1); e.preventDefault(); }
      else if (k === 'ArrowRight') { move(0, 1); e.preventDefault(); }
      else if (k === 'Tab') { move(0, e.shiftKey ? -1 : 1); e.preventDefault(); }
      else if (k === 'Enter' || k === 'F2') { startEdit(true, false); e.preventDefault(); }
      else if (k === 'Delete' || k === 'Backspace') { setValue(sel.r, sel.c, ''); e.preventDefault(); }
      else if (e.key.length === 1 && !e.altKey) { startEdit(false, true); }   // 입력 시작 → 기존 내용 대체
      return;
    }
    if (e.code === 'Escape') { ta.value = ''; select(sel.r, sel.c); e.preventDefault(); return; }
    if (e.code === 'F2') { typed = false; e.preventDefault(); return; }
    if (act(e.code, e.altKey, e.shiftKey)) e.preventDefault();
  });
  ta.addEventListener('compositionstart', () => { if (mode === 'sel') startEdit(false, true); });
  ta.addEventListener('compositionend', () => {
    if (!pending) return;
    const p = pending; pending = null;
    setTimeout(() => { if (mode === 'edit') act(p.code, p.alt, p.shift); }, 0);
  });
  ta.addEventListener('input', () => {
    if (mode === 'sel' && ta.value !== '') startEdit(false, true);
    if (mode === 'edit') place();
  });
  ta.addEventListener('blur', () => {
    if (mode === 'edit') { commit(); if (sel) select(sel.r, sel.c, false); }
  });
  ta.addEventListener('copy', e => {
    if (mode !== 'sel') return;
    e.clipboardData.setData('text/plain', vals[cellKeys[sel.r][sel.c].key] || ''); e.preventDefault();
  });
  ta.addEventListener('cut', e => {
    if (mode !== 'sel') return;
    e.clipboardData.setData('text/plain', vals[cellKeys[sel.r][sel.c].key] || ''); e.preventDefault();
    setValue(sel.r, sel.c, '');
  });
  ta.addEventListener('paste', e => {
    if (mode !== 'sel') return;
    setValue(sel.r, sel.c, e.clipboardData.getData('text/plain')); e.preventDefault();
  });

  grid.addEventListener('mousedown', e => {
    const el = e.target.closest('.cell');
    if (!el) return;
    if (mode === 'edit') commit();
    select(+el.dataset.r, +el.dataset.c);
    e.preventDefault();                                   // 텍스트 영역 포커스 유지
  });
  grid.addEventListener('dblclick', e => {
    const el = e.target.closest('.cell');
    if (el) { select(+el.dataset.r, +el.dataset.c); startEdit(true, false); }
  });
}
"""

_cal = st.components.v2.component("sales_plan_calendar", html=HTML, css=CSS, js=JS)


def calendar_input(year: int, month: int, cells: dict, holidays: dict, today: str, rev: int):
    """월력 입력 컴포넌트를 그리고, 사용자가 수정한 셀 {키: 값}을 돌려준다 (없으면 {})."""
    res = _cal(
        key=f"plcal_{year}-{month:02d}_{rev}",
        data={"year": year, "month": month, "cells": cells, "holidays": holidays, "today": today},
        on_edits_change=lambda: None,
    )
    e = getattr(res, "edits", None)
    return (e or {}).get("cells", {}) if isinstance(e, dict) else {}
