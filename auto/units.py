"""부대 분류 규칙 (부대별 분석 전용).

- 합계 매출(총매출·월별 추이·품목/구분 분석)에는 모든 거래처를 포함
- 부대별 세분화 분석에는 아래 UNIT_MASTER(자동화시스템 '부대별정보' 시트 기준)에 있는 부대만 포함
- 위 부대 중 연간 납품 3회 미만(납품일 기준)인 부대는 부대별 분석에서 제외
"""
import re
from datetime import datetime, timedelta, timezone

MIN_DELIVERIES = 3

# 자동화시스템 '부대별정보' 시트의 부대명 (신규 부대가 생기면 여기에 추가)
UNIT_MASTER = [
    "수기사", "1사단", "3사단", "5사단", "6사단", "7사단", "9사단", "11사단", "12사단", "15사단",
    "21사단", "22사단", "25사단", "51사단", "55사단", "17사단", "28사단",
    "12급양대", "10급양대", "6급양대", "7급양대", "8급양대", "동해안급양대", "1급양대", "2급양대",
    "3급양대", "5급양대", "진해급양대",
    "51군지단", "52군지단", "53군지단",
    "수방사", "해병군수단", "2해병대", "2함대", "육군훈련소", "공사교",
]


def normalize_unit(name) -> str:
    """하위 부대 표기를 상위 부대 하나로 통합.
    '51군지단/31사단' -> '51군지단', '7사단/3여단' -> '7사단' (슬래시 앞이 상위 부대)
    '7급양대(품평회)' -> '7급양대' (끝의 괄호 부가 표기 제거)
    """
    n = str(name).strip().split("/")[0].strip()
    return re.sub(r"\s*\(.*?\)\s*$", "", n).strip()


def delivery_key(val) -> str:
    """납품일을 '월-일' 키로 통일 ('10월 01일' / '2026-10-23' 혼용 대응)."""
    s = str(val).strip()
    m = re.search(r"(\d{1,2})월\s*(\d{1,2})일", s)
    if m:
        return f"{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"-(\d{1,2})-(\d{1,2})", s)
    if m:
        return f"{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    return s


KST = timezone(timedelta(hours=9))


def month_of(val) -> int:
    """납품일 문자열에서 월 추출 (실패 시 0)."""
    k = delivery_key(val)
    return int(k[:2]) if re.match(r"^\d{2}-\d{2}$", k) else 0


def ml(m: int) -> str:
    """월 번호 -> 표기. 1~12는 'N월', 전년 월은 0=전년12월, -1=전년11월 …"""
    m = int(m)
    return f"{m}월" if m >= 1 else f"전년{(m - 1) % 12 + 1}월"


def year_of(val):
    """납품일에 연도가 명시돼 있으면 연도, 없으면 None ('10월 01일' 형식)."""
    m = re.search(r"(20\d{2})-\d{1,2}-\d{1,2}", str(val))
    return int(m.group(1)) if m else None


def closed_through_month(override=None) -> int:
    """월 마감이 끝난 마지막 월. 이 월까지는 '확정 매출'만, 이후 월은 '확정 + 예정'으로 계산.
    - Streamlit Secrets에 CLOSED_THROUGH_MONTH(예: 10)가 있으면 그 값을 사용
    - 없으면 '전월'까지 마감된 것으로 간주 (당월·이후는 미마감)
    """
    if override not in (None, ""):
        return int(override)
    return datetime.now(KST).month - 1

# 중점 부대 (SMS 중점 관리 대상)
