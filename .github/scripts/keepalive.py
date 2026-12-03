"""Streamlit Community Cloud 앱이 12시간 무접속으로 잠들지 않게, 실제 브라우저로 접속해 둔다.
(HTTP 요청만으로는 앱이 깨어나지 않으므로 헤드리스 브라우저 사용)
"""
import sys
import time

from playwright.sync_api import sync_playwright

URL = "https://kojubu.streamlit.app/"


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=120_000)
        pg.wait_for_timeout(5_000)
        wake = pg.get_by_role("button", name="Yes, get this app back up!")
        if wake.count() > 0:
            print("앱이 잠들어 있어 깨우는 중...")
            wake.first.click()
        deadline = time.time() + 240
        ok = False
        while time.time() < deadline:                     # 앱 화면(탭)이 뜰 때까지 대기
            if pg.get_by_role("tab").count() > 0:
                ok = True
                break
            pg.wait_for_timeout(3_000)
        if ok:
            pg.wait_for_timeout(10_000)                   # 접속 상태를 잠시 유지
        print("OK: 앱 정상 응답" if ok else "FAIL: 앱 화면을 확인하지 못함")
        b.close()
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
