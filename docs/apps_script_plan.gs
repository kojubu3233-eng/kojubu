/**
 * 영업계획 월력 저장 — 자동화시스템 Apps Script(SALES 웹앱 프로젝트)에 추가하는 코드
 *
 * 1) 이 파일 내용을 기존 프로젝트에 새 파일(예: 영업계획.gs)로 붙여넣기
 * 2) 기존 doGet(e) 안, action 분기 맨 위에 아래 한 줄 추가
 *      if (e.parameter.action === 'plan_get') return planGet_(e);
 * 3) doPost(e) 가 없으면 아래 doPost 를 그대로 사용, 이미 있으면 맨 위에 아래 한 줄 추가
 *      var b = JSON.parse(e.postData.contents); if (b.action === 'plan_save') return planSave_(b);
 * 4) 배포 > 배포 관리 > 편집 > 새 버전 > 배포  (URL은 그대로 유지)
 *
 * 시트 탭 '영업계획': 날짜 | 구분 | 내용 | 수정시각   (구분 = 본부장 / 담당 / 메모, 메모의 날짜는 'YYYY-MM')
 * 토큰은 기존 매출 조회와 같은 값(SALES_TOKEN)을 사용합니다.
 */
var PLAN_SHEET_ = '영업계획';

function planJson_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
function planSheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(PLAN_SHEET_);
  if (!sh) {
    sh = ss.insertSheet(PLAN_SHEET_);
    sh.getRange('A1:D1').setValues([['날짜', '구분', '내용', '수정시각']]);
    sh.getRange('A:D').setNumberFormat('@');
  }
  return sh;
}

function planGet_(e) {
  if (e.parameter.token !== SALES_TOKEN) return planJson_({ error: 'unauthorized' });
  var v = planSheet_().getDataRange().getDisplayValues();
  var cells = {}, memo = {};
  for (var i = 1; i < v.length; i++) {
    var d = String(v[i][0]).trim(), c = String(v[i][1]).trim(), t = v[i][2];
    if (!d || !String(t).trim()) continue;
    if (c === '메모') memo[d] = t; else cells[d + '|' + c] = t;
  }
  return planJson_({ cells: cells, memo: memo });
}

function planSave_(b) {
  if (b.token !== SALES_TOKEN) return planJson_({ error: 'unauthorized' });
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var sh = planSheet_();
    var v = sh.getDataRange().getDisplayValues();
    var idx = {};                                   // 'YYYY-MM-DD|구분' -> 행 번호(1-base)
    for (var i = 1; i < v.length; i++) idx[String(v[i][0]).trim() + '|' + String(v[i][1]).trim()] = i + 1;
    var now = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm');
    var items = [];
    Object.keys(b.cells || {}).forEach(function (k) { items.push([k, b.cells[k]]); });
    Object.keys(b.memo || {}).forEach(function (m) { items.push([m + '|메모', b.memo[m]]); });
    var del = [], n = 0;
    items.forEach(function (it) {
      var key = it[0], val = String(it[1] == null ? '' : it[1]);
      var p = key.split('|'), row = idx[key];
      if (!val.trim()) { if (row) del.push(row); return; }
      if (row) sh.getRange(row, 3, 1, 2).setValues([[val, now]]);
      else { sh.appendRow([p[0], p[1], val, now]); idx[key] = sh.getLastRow(); }
      n++;
    });
    del.sort(function (a, b2) { return b2 - a; }).forEach(function (r) { sh.deleteRow(r); n++; });
    return planJson_({ ok: true, n: n });
  } finally { lock.releaseLock(); }
}

// doPost 가 아직 없는 경우에만 사용
function doPost(e) {
  var b = JSON.parse(e.postData.contents);
  if (b.action === 'plan_save') return planSave_(b);
  return planJson_({ error: 'unknown action' });
}
