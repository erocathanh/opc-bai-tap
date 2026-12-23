"""Photograph a few cards of a slide page side by side, so the AI can look at its own drawing before publishing.

Usage: python3 shoot_slides.py <slides.html> <out.png> <card id> [<card id> ...]
"""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

src, out, ids = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
shots, errors = [], []
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1000, "height": 900})
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(src.as_uri())
    page.wait_for_timeout(600)
    for i in ids:
        # section.card: chapter headings use the ids p1, p2 ..., so a bare #id could match two elements
        shot = out.with_name(f"{out.stem}.{i}.png")
        page.locator(f"section.card#{i}").screenshot(path=str(shot))
        shots.append(shot)
    browser.close()
images = [Image.open(s).convert("RGB") for s in shots]
w, h = max(i.width for i in images), max(i.height for i in images)
sheet = Image.new("RGB", (len(images) * (w + 12), h), "#888")
for n, m in enumerate(images):
    sheet.paste(m, (n * (w + 12), 0))
if sheet.width > 1900:
    sheet = sheet.resize((1900, sheet.height * 1900 // sheet.width))
sheet.save(out)
for s in shots:
    s.unlink()
print("page errors:", errors or "none", "| picture:", out)
sys.exit(1 if errors else 0)
