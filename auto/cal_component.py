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
.cal{font-family:"Source Sans","Source Sans Pro","Noto Sans KR","Malgun Gothic",sans-serif;color:#1b2130;user-select:none;-webkit-user-select:none}
.ttl{font-size:20px;font-weight:700;padding:3px 10px;background:#e6eaf3;border-radius:8px;margin-bottom:4px}
.grid{position:relative;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border:1px solid #c5ccdc;border-radius:6px;overflow:hidden;background:#fff}
.wd{font-size:12.5px;font-weight:700;color:#3a4357;padding:5px 8px;background:#e6eaf3;border-bottom:2px solid #9aa6c0;border-left:1px solid #c5ccdc;text-align:center}
.wd:first-child{color:#d23a3a;border-left:0}.wd:nth-child(7){color:#2c5bd1}
.num{font-size:12.5px;font-weight:700;padding:3px 8px 2px;background:#f3f5fa;border-left:1px solid #c5ccdc;border-top:2px solid #9aa6c0;display:flex;align-items:center;gap:4px}
.num.c0{border-left:0}
.num.sun{color:#d23a3a}.num.sat{color:#2c5bd1}.num.out{opacity:.5}.num .hn{font-size:10px;font-weight:500}
.tdy{background:#2f63e8;color:#fff;border-radius:10px;padding:0 7px}
.cell{padding:1px 7px 3px;min-height:27px;border-left:1px solid #c5ccdc;font-size:12px;line-height:1.35;cursor:cell;overflow-wrap:anywhere;box-sizing:border-box}
.cell.c0{border-left:0}
.cell.b{color:#4b2fa6;background:#f3eefe;border-top:1px solid #d9ccff}
.cell.t{color:#0a5d70;background:#e4f5f8;border-top:1px dashed #86c9d6}
.cell.sun.b,.cell.sun.t{background-image:linear-gradient(rgba(210,58,58,.06),rgba(210,58,58,.06))}
.cell.sat.b,.cell.sat.t{background-image:linear-gradient(rgba(47,99,232,.06),rgba(47,99,232,.06))}
.cell.out{opacity:.55}
.cell.tdyc{box-shadow:inset 0 0 0 1px rgba(47,99,232,.8)}
.num.tdyn{background:#dbe5ff}
.cell .ln{white-space:pre-wrap;padding:1px 0;border-bottom:1px dotted rgba(0,0,0,.12)}
.cell .ln:last-child{border-bottom:0}
.cell.sel{outline:2px solid #2f63e8;outline-offset:-2px;background:rgba(47,99,232,.16)}
.mob{display:none}
@media (max-width:700px){
  .ttl,.grid{display:none}
  .mob{display:block;color:#1b2130}
  .mh{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
  .mt{font-size:19px;font-weight:700}
  .mb{height:32px;min-width:34px;padding:0 9px;border-radius:9px;border:1px solid #c5ccdc;background:#f3f5fa;color:#1b2130;font-size:13px;margin-left:4px;font-family:inherit}
  .mb.mtoday{background:#dbe5ff;color:#2a4fc0;border-color:#dbe5ff;font-weight:700}
  .mstrip{display:flex;gap:4px;overflow-x:auto;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch;scrollbar-width:none;padding-bottom:2px}
  .mstrip::-webkit-scrollbar{display:none}
  .md{flex:none;width:46px;text-align:center;border-radius:12px;padding:6px 0 3px;background:#f3f5fa;border:1px solid #e0e5f0;scroll-snap-align:start;cursor:pointer}
  .md i{display:block;font-style:normal;font-size:10px}
  .md b{display:block;font-size:17px;line-height:1.25}
  .md u{display:block;height:10px;font-size:7px;line-height:10px;text-decoration:none}
  .md .pb{color:#6a49c8;text-decoration:none}.md .pt{color:#0f7f94;text-decoration:none}
  .md.su i,.md.su b{color:#d23a3a}.md.sa i,.md.sa b{color:#2c5bd1}
  .md.tdy{box-shadow:inset 0 0 0 1.5px #2f63e8}
  .md.on{background:#2f63e8;border-color:#2f63e8}.md.on i,.md.on b{color:#fff}.md.on .pb,.md.on .pt{color:#fff}
  .mmap{display:flex;gap:1.5px;align-items:flex-end;height:22px;margin:6px 0 10px}
  .mmap div{flex:1;border-radius:2px;background:#dfe4ef;cursor:pointer}
  .mmap div.n1{background:#9db4f5}.mmap div.n2{background:#2f63e8}.mmap div.on{outline:1.5px solid #1b2130}
  .mdt{font-size:15px;font-weight:700;margin:2px 0 6px}
  .mbadge{font-size:11px;padding:1px 8px;border-radius:10px;background:#dbe5ff;color:#2a4fc0;margin-left:4px;font-weight:600}
  .mc{border-radius:14px;padding:9px 12px;margin-bottom:8px;min-height:84px}
  .mc.b{background:#f3eefe;border:1px solid #d9ccff;color:#4b2fa6}.mc.t{background:#e4f5f8;border:1px solid #b7e6ee;color:#0a5d70}
  .mch{display:flex;justify-content:space-between;align-items:center;margin-bottom:2px}
  .mtag{font-size:12px;font-weight:700;padding:2px 10px;border-radius:10px}
  .mc.b .mtag{background:#d9ccff}.mc.t .mtag{background:#b7e6ee}
  .madd,.mdone{border:0;background:none;color:#2a4fc0;font-size:13px;font-family:inherit;padding:4px 2px}
  .mln{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0;border-bottom:1px dotted rgba(0,0,0,.18);font-size:16.5px;line-height:1.35;overflow-wrap:anywhere}
  .mln:last-of-type{border-bottom:0}
  .mdel{border:0;background:none;color:#7a8398;font-size:15px;padding:4px 6px;font-family:inherit}
  .mph{font-size:13px;color:#7a8398;padding:12px 0}
  .mc textarea{display:block;width:100%;box-sizing:border-box;margin-top:6px;min-height:92px;resize:vertical;border:1.5px solid #2f63e8;border-radius:9px;background:#fff;color:#1b2130;font:inherit;font-size:16px;line-height:1.4;padding:8px 10px;outline:none}
  .mnote{font-size:11px;color:#5a6479;margin:0 0 4px}
  .mup{font-size:12px;font-weight:700;margin:12px 0 4px;color:#2a4fc0}
  .mu{display:flex;gap:8px;padding:5px 0;border-bottom:1px solid #e0e5f0;cursor:pointer}
  .mu .d{width:38px;text-align:center;font-size:10px}.mu .d b{display:block;font-size:15px}
  .mu .d.su,.mu .d.su b{color:#d23a3a}.mu .d.sa,.mu .d.sa b{color:#2c5bd1}
  .mu .c{flex:1;font-size:12.5px;line-height:1.45}.mu .c .e{font-size:12px;color:#667088}
  .mu .tg{font-size:9px;font-weight:700;padding:0 5px;border-radius:8px;margin-right:4px}
  .mu .tg.b{background:#d9ccff;color:#4b2fa6}.mu .tg.t{background:#b7e6ee;color:#0a5d70}
  .mu .lb{color:#4b2fa6}.mu .lt{color:#0a5d70}
  .msum{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
  .msum span{font-size:11px;padding:3px 9px;border-radius:12px;background:#f3f5fa;border:1px solid #c5ccdc}
}
.cell .lab{display:block;font-size:10.5px;opacity:.7}
.ed{position:absolute;opacity:0;pointer-events:none;z-index:5}
.ed.on{opacity:1;pointer-events:auto}
.ed textarea{display:block;width:100%;box-sizing:border-box;resize:none;border:2px solid #2f63e8;border-radius:3px;background:#fff;color:#1b2130;font:inherit;font-size:12px;line-height:1.35;padding:14px 5px 3px;overflow:hidden;outline:none;min-height:26px}
.ed .elab{position:absolute;left:7px;top:3px;font-size:10.5px;opacity:.75;pointer-events:none}
.ed.b .elab{color:#6a49c8}.ed.t .elab{color:#0f7f94}
"""

JS = r"""
export default function(component) {
  const { data, parentElement, setStateValue } = component;
  let S = parentElement.__calState;
  if (S) { S.set = setStateValue; S.regions = data.regions || {}; return; }          // 재실행(데이터 갱신)은 화면·선택 상태를 유지
  S = parentElement.__calState = { set: setStateValue, edits: {}, n: 0, regions: data.regions || {} };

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
      const cls = 'num c' + c + ((c === 0 || hol) ? ' sun' : '') + (c === 6 ? ' sat' : '') + (d.getMonth() !== M-1 ? ' out' : '') + (k === data.today ? ' tdyn' : '');
      const dn = (k === data.today) ? `<span class="tdy">${d.getDate()}</span>` : d.getDate();
      html += `<div class="${cls}">${dn}${hol ? `<span class="hn">${hol}</span>` : ''}</div>`;
    });
    CATS.forEach((cat, ci) => {
      const row = [];
      days.forEach((d, c) => {
        const k = iso(d);
        row.push({ key: k + '|' + cat, cat });
        html += `<div class="cell ${ci ? 't' : 'b'} c${c}${c === 0 ? ' sun' : ''}${c === 6 ? ' sat' : ''}${d.getMonth() !== M-1 ? ' out' : ''}${k === data.today ? ' tdyc' : ''}" data-r="${2*w+ci}" data-c="${c}"></div>`;
      });
      cellKeys.push(row);
    });
  }
  html += `<div class="ed"><span class="elab"></span><textarea rows="1" spellcheck="false" autocomplete="off"></textarea></div></div>`;
  root.innerHTML = html + '<div class="mob"></div>';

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
  const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  function autoRegion(text) {                          // 부대만 적으면 (지역) 자동 추가: 51군지단 → 51군지단(장성)
    const R = S.regions || {};
    text.split('\n').forEach(l => {                    // 이번에 직접 적은 '부대(지역)'은 즉시 학습
      for (const m of l.matchAll(/(?<![0-9A-Za-z가-힣])((?:\d+[가-힣]*?|[가-힣]+?)(?:급양대|급양|사단|군지단|해병대|기사|방사|여단|지원단|함대|군수단|훈련소))\(([^()\/0-9\s][^()\/0-9\s]{0,5})\)/g)) {
        if (!['영업','입회','미팅','방문','자료','수집','품평회'].includes(m[2])) R[m[1]] = m[2];
      }
    });
    Object.keys(R).sort((a, b) => b.length - a.length).forEach(name => {
      const base = name.endsWith('급양대') ? name.slice(0, -1) : name;
      const pat = reEsc(base) + (/급양$/.test(base) ? '(?:대)?' : '');
      text = text.replace(new RegExp('(?<![0-9A-Za-z가-힣])(' + pat + ')(?![0-9A-Za-z가-힣(])', 'g'), '$1(' + R[name] + ')');
    });
    return text;
  }
  function setValue(r, c, text) {
    const { key } = cellKeys[r][c];
    const v = norm(autoRegion(norm(text)));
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

  // ───────── 모바일: 오늘부터 보이는 월 스트립 + 큰 카드 + 다음 일정 ─────────
  const mob = root.querySelector('.mob');
  const WDK = '일월화수목금토';
  const monthDays = Array.from({ length: nDays }, (_, i) => new Date(Y, M-1, i+1));
  const monthIso = monthDays.map(iso);
  if (!S.sel) S.sel = monthIso.includes(data.today) ? data.today : monthIso[0];
  const parseIso = k => new Date(+k.slice(0,4), +k.slice(5,7)-1, +k.slice(8,10));
  const lnOf = key => (vals[key] || '').split('\n').filter(Boolean);
  let mEditKey = null;

  function setByKey(key, text) {
    const v = norm(autoRegion(norm(text)));
    if ((vals[key] || '') === v) return;
    if (v) vals[key] = v; else delete vals[key];
    S.edits[key] = v;
    for (let r = 0; r < R; r++) for (let c = 0; c < 7; c++) if (cellKeys[r][c].key === key) paint(r, c);
    S.set('edits', { cells: Object.assign({}, S.edits), n: ++S.n });
  }
  function ensureVisible(strip, center) {
    const el = strip.querySelector('.md.on'); if (!el) return;
    if (center) { strip.scrollLeft = el.offsetLeft - 8; return; }
    const l = el.offsetLeft, r = l + el.offsetWidth;
    if (l < strip.scrollLeft + 4) strip.scrollLeft = l - 8;
    else if (r > strip.scrollLeft + strip.clientWidth - 4) strip.scrollLeft = r - strip.clientWidth + 8;
  }
  function moveDay(n) {
    const i = Math.max(0, Math.min(nDays - 1, monthIso.indexOf(S.sel) + n));
    S.sel = monthIso[i]; mEditKey = null; renderMob(false);
  }
  function renderMob(center) {
    const prev = mob.querySelector('.mstrip'); const keep = prev ? prev.scrollLeft : 0;
    const sel = S.sel, selD = parseIso(sel), todayD = parseIso(data.today);
    const diff = Math.round((selD - todayD) / 86400000);
    const badge = diff === 0 ? '오늘' : diff > 0 ? `${diff}일 뒤` : `${-diff}일 전`;
    let h = `<div class="mh"><span class="mt">${Y}년 ${M}월</span><span><button type="button" class="mb mtoday">오늘</button><button type="button" class="mb mprev">◀</button><button type="button" class="mb mnext">▶</button></span></div>`;
    h += '<div class="mstrip">' + monthDays.map(d => {
      const k = iso(d), c = d.getDay();
      return `<div class="md${k === sel ? ' on' : ''}${k === data.today ? ' tdy' : ''}${c === 0 ? ' su' : ''}${c === 6 ? ' sa' : ''}" data-k="${k}"><i>${WDK[c]}</i><b>${d.getDate()}</b><u>${vals[k+'|본부장'] ? '<s class="pb">●</s>' : ''}${vals[k+'|담당'] ? '<s class="pt">●</s>' : ''}</u></div>`;
    }).join('') + '</div>';
    h += '<div class="mmap">' + monthDays.map(d => {
      const k = iso(d), n = lnOf(k+'|본부장').length + lnOf(k+'|담당').length;
      return `<div class="${n >= 2 ? 'n2' : n === 1 ? 'n1' : ''}${k === sel ? ' on' : ''}" data-k="${k}" style="height:${6 + Math.min(n, 3) * 5}px"></div>`;
    }).join('') + '</div>';
    h += `<div class="mdt">${selD.getMonth()+1}월 ${selD.getDate()}일 ${WDK[selD.getDay()]}요일<span class="mbadge">${badge}</span></div>`;
    h += '<div class="mnote">카드를 탭해 입력 · 좌우로 스와이프하면 전날·다음날 · 한 줄에 부대(지역)/품목</div><div class="mcards">';
    CATS.forEach(cat => {
      const key = sel + '|' + cat, ls = lnOf(key), cl = cat === '본부장' ? 'b' : 't';
      if (mEditKey === key) {
        h += `<div class="mc ${cl}" data-key="${key}"><div class="mch"><span class="mtag">${cat}</span><button type="button" class="mdone">완료</button></div><textarea spellcheck="false" autocomplete="off">${esc(vals[key] || '')}</textarea></div>`;
      } else {
        h += `<div class="mc ${cl}" data-key="${key}"><div class="mch"><span class="mtag">${cat}</span><button type="button" class="madd">+ 추가</button></div>` +
          ls.map((l, i) => `<div class="mln"><span>${esc(l)}</span><button type="button" class="mdel" data-i="${i}">✕</button></div>`).join('') +
          (ls.length ? '' : '<div class="mph">탭하여 부대/품목 입력</div>') + '</div>';
      }
    });
    h += '</div><div class="mup">다음 일정 (7일)</div>';
    for (let i = 1; i <= 7; i++) {
      const d = new Date(selD.getFullYear(), selD.getMonth(), selD.getDate() + i), k = iso(d), c = d.getDay();
      const b = lnOf(k+'|본부장'), t = lnOf(k+'|담당');
      const body = b.map(x => `<div><span class="tg b">본</span><span class="lb">${esc(x)}</span></div>`).join('') + t.map(x => `<div><span class="tg t">담</span><span class="lt">${esc(x)}</span></div>`).join('') || '<div class="e">계획 없음</div>';
      h += `<div class="mu" data-k="${k}"><div class="d${c === 0 ? ' su' : c === 6 ? ' sa' : ''}">${WDK[c]}<b>${d.getDate()}</b></div><div class="c">${body}</div></div>`;
    }
    const nb = monthIso.reduce((a, k) => a + lnOf(k+'|본부장').length, 0), nt = monthIso.reduce((a, k) => a + lnOf(k+'|담당').length, 0);
    h += `<div class="msum"><span>${M}월 본부장 ${nb}건</span><span>담당 ${nt}건</span><span>계획 있는 날 ${monthIso.filter(k => lnOf(k+'|본부장').length + lnOf(k+'|담당').length).length}일</span></div>`;
    mob.innerHTML = h;

    const strip = mob.querySelector('.mstrip');
    strip.scrollLeft = keep; ensureVisible(strip, center);
    const pick = k => { if (monthIso.includes(k)) { S.sel = k; mEditKey = null; renderMob(false); } };
    mob.querySelectorAll('.md,.mmap div,.mu').forEach(el => el.addEventListener('click', () => pick(el.dataset.k)));
    mob.querySelector('.mtoday').onclick = () => { if (monthIso.includes(data.today)) { S.sel = data.today; mEditKey = null; renderMob(true); } };
    mob.querySelector('.mprev').onclick = () => moveDay(-1);
    mob.querySelector('.mnext').onclick = () => moveDay(1);
    mob.querySelectorAll('.mdel').forEach(b => b.addEventListener('click', ev => {
      ev.stopPropagation();
      const key = b.closest('.mc').dataset.key, ls = lnOf(key); ls.splice(+b.dataset.i, 1);
      setByKey(key, ls.join('\n')); renderMob(false);
    }));
    mob.querySelectorAll('.mc').forEach(card => card.addEventListener('click', ev => {
      if (mEditKey === card.dataset.key || ev.target.closest('.mdel')) return;
      mEditKey = card.dataset.key; renderMob(false);
      const ta = mob.querySelector('.mc textarea'); if (ta) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); }
    }));
    const ta = mob.querySelector('.mc textarea');
    if (ta) {
      const finish = () => { const key = mEditKey; mEditKey = null; setByKey(key, ta.value); renderMob(false); };
      mob.querySelector('.mdone').addEventListener('mousedown', ev => ev.preventDefault());
      mob.querySelector('.mdone').addEventListener('click', ev => { ev.stopPropagation(); finish(); });
      ta.addEventListener('blur', () => { if (mEditKey) setByKey(mEditKey, ta.value); });   // 포커스를 잃으면 저장만 (화면 갱신은 다음 동작에서)
    }
    let x0 = null, y0 = null;                              // 좌우 스와이프: 전날·다음날
    const cards = mob.querySelector('.mcards');
    cards.addEventListener('touchstart', ev => { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
    cards.addEventListener('touchend', ev => {
      if (x0 === null || mEditKey) return;
      const dx = ev.changedTouches[0].clientX - x0, dy = ev.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(dy)) moveDay(dx < 0 ? 1 : -1);
    }, { passive: true });
  }
  renderMob(true);
}
"""

_cal = st.components.v2.component("sales_plan_calendar", html=HTML, css=CSS, js=JS)


def calendar_input(year: int, month: int, cells: dict, holidays: dict, today: str, rev: int, regions: dict = None):
    """월력 입력 컴포넌트를 그리고, 사용자가 수정한 셀 {키: 값}을 돌려준다 (없으면 {})."""
    res = _cal(
        key=f"plcal_{year}-{month:02d}_{rev}",
        data={"year": year, "month": month, "cells": cells, "holidays": holidays, "today": today, "regions": regions or {}},
        on_edits_change=lambda: None,
    )
    e = getattr(res, "edits", None)
    return (e or {}).get("cells", {}) if isinstance(e, dict) else {}
