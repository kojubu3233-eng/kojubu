"""영업계획 월력 저장소 — 자동화시스템 시트의 '영업계획' 탭 (Apps Script 웹앱 경유).

Streamlit Secrets 는 매출 조회와 동일한 2개를 그대로 사용합니다.
    SALES_API_URL, SALES_API_TOKEN

Apps Script 액션
  GET  ?action=plan_get&token=...            -> {"cells": {"YYYY-MM-DD|본부장": "..."}, "memo": {"YYYY-MM": "..."}}
  POST {action:"plan_save", token, cells:{키:내용}, memo:{월:내용}}  (빈 문자열 = 삭제)  -> {"ok": true, "n": 처리 건수}
"""
import json

import requests
import streamlit as st


def enabled() -> bool:
    try:
        return bool(st.secrets["SALES_API_URL"]) and bool(st.secrets["SALES_API_TOKEN"])
    except Exception:
        return False


def load():
    """(cells, memo) 반환. 실패 시 예외."""
    r = requests.get(st.secrets["SALES_API_URL"],
                     params={"action": "plan_get", "token": st.secrets["SALES_API_TOKEN"]}, timeout=30)
    r.raise_for_status()
    js = r.json()
    if js.get("error"):
        raise RuntimeError(js["error"])
    cells = {k: v for k, v in (js.get("cells") or {}).items() if str(v).strip()}
    memo = {k: v for k, v in (js.get("memo") or {}).items() if str(v).strip()}
    return cells, memo


def save(cells: dict, memo: dict):
    """변경분만 전송. 값이 빈 문자열이면 시트에서 삭제."""
    body = {"action": "plan_save", "token": st.secrets["SALES_API_TOKEN"], "cells": cells, "memo": memo}
    r = requests.post(st.secrets["SALES_API_URL"], data=json.dumps(body).encode('utf-8'),
                      headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=30)
    r.raise_for_status()
    js = r.json()
    if js.get("error"):
        raise RuntimeError(js["error"])
    return js


def diff(cur: dict, saved: dict) -> dict:
    """저장본 대비 변경분 (삭제는 빈 문자열)."""
    out = {k: v for k, v in cur.items() if saved.get(k) != v}
    out.update({k: "" for k in saved if k not in cur})
    return out
