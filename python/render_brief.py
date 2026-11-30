"""Render report/executive_brief.html to one PNG per page (Playwright + Chrome)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
html = ROOT / "report" / "executive_brief.html"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1600, "height": 1520}, device_scale_factor=1.5)
    pg.goto(html.as_uri())
    pg.wait_for_timeout(500)
    for i, el in enumerate(pg.query_selector_all("section.page"), 1):
        el.screenshot(path=str(ROOT / "images" / f"brief_page{i}.png"))
    b.close()
print("rendered")
