"""浏览器回归只使用合成票据，可通过命令行传入部署后的演示地址。"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

url = sys.argv[1] if len(sys.argv) > 1 else (Path(__file__).resolve().parents[1] / 'demo/index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    for width in (390, 1280):
        page = browser.new_page(viewport={"width": width, "height": 850})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        q = page.locator
        expect(q("#remaining")).to_have_text("5")
        q("#review").click()
        expect(q("#completed")).to_have_text("1")
        expect(q("#review")).to_be_disabled()
        q('[data-filter="review"]').click()
        expect(q(".case")).to_have_count(1)
        expect(q("#detail h2").first).to_contain_text("IN-004")
        expect(q("#review")).to_be_enabled()
        expect(q("#next")).to_be_disabled()
        q('[data-filter="high"]').click()
        for ticket in ("IN-002", "IN-003", "IN-001"):
            q("#next").click()
            expect(q(".selected")).to_have_attribute("data-id", ticket)
            expect(q("#detail h2").first).to_contain_text(ticket)
        q('[data-filter="all"]').click()
        q('[data-id="IN-001"]').click()
        expect(q("#review")).to_be_disabled()
        expect(q(".selected")).to_contain_text("已复核")
        expect(q("#remaining")).to_have_text("4")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
        print(width, "通过")
    browser.close()
