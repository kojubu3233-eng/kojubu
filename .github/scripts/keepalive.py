"""Streamlit Community Cloud 앱이 12시간 무접속으로 잠들지 않게, 실제 브라우저로 접속해 둔다.
(HTTP 요청만으로는 앱이 깨어나지 않으므로 헤드리스 브라우저 사용)
앱 본문은 iframe 안에 렌더링되므로 모든 프레임을 검사한다.
"""
import re
import sys
import time

from playwright.sync_api import sync_playwright

URL = "https://kojubu.streamlit.app/"
WAKE = re.compile(r"get this app back up|wake|깨우", re.I)


def find_wake(pg):
    for fr in pg.frames:
        for loc in (fr.get_by_role("button", name=WAKE), fr.get_by_text(WAKE)):
            try:
                if loc.count() > 0:
                    return loc.first
            except Exception:
                pass
    return None


def app_up(pg) -> bool:
    for fr in pg.frames:
        try:
            if fr.locator('[data-testid="stApp"], [data-testid="stTab"]').count() > 0:
                return True
        except Exception:
            pass
    return False


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1400, "height": 900})
        pg.goto(URL, wait_until="domcontentloaded", timeout=120_000)
        pg.wait_for_timeout(8_000)
        deadline = time.time() + 300
        clicked, ok = False, False
        while time.time() < deadline:
            if app_up(pg):
                ok = True
                break
            w = None if clicked else find_wake(pg)
            if w is not None:
                print("앱이 잠들어 있어 깨우는 중...")
                w.click()
                clicked = True
            pg.wait_for_timeout(3_000)
        if ok:
            pg.wait_for_timeout(10_000)                   # 접속 상태를 잠시 유지
        else:                                             # 실패 시 원인 확인용 화면·프레임 정보
            pg.screenshot(path="keepalive_fail.png", full_page=True)
            print("frames:", [f.url for f in pg.frames])
            print("body:", pg.inner_text("body")[:500])
        print("OK: 앱 정상 응답" if ok else "FAIL: 앱 화면을 확인하지 못함")
        b.close()
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
