#!/usr/bin/env python3.11
"""Headless QA on the VPS: python3.11 qa.py [base_url]
Writes shots/<width>-<section>.png and prints checks. Leaves no test data behind."""
import os, sys, json
from playwright.sync_api import sync_playwright

U = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8081/"
ROOT = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(ROOT, "shots")
os.makedirs(SHOTS, exist_ok=True)
SECTIONS = ["top", "invite", "story", "album", "events", "rsvp", "gift", "wishes"]
fail = []

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(390, 844), (768, 1024), (1440, 900)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, reduced_motion="reduce")
        pg = ctx.new_page()
        errs, bad = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("response", lambda r: bad.append((r.status, r.url)) if r.status >= 400 else None)
        pg.goto(U, wait_until="load")
        pg.wait_for_timeout(600)
        # load every lazy image
        pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
        pg.wait_for_timeout(1500)
        sw = pg.evaluate("document.documentElement.scrollWidth")
        broken = pg.evaluate("[...document.images].filter(i=>i.getAttribute('src')&&i.complete&&i.naturalWidth===0).map(i=>i.src)")
        print(f"{w}px scrollWidth={sw} consoleErrors={errs} http>=400={bad} brokenImgs={broken}")
        if sw > w or broken or [x for x in bad if 'google' not in x[1]]:
            fail.append(f"{w}: layout/asset problem")
        pg.add_style_tag(content='.tools,.dock{visibility:hidden!important}')
        for s in SECTIONS:
            el = pg.locator(f"#{s}")
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(250)
            el.screenshot(path=os.path.join(SHOTS, f"{w}-{s}.png"))
        pg.locator(".interlude").screenshot(path=os.path.join(SHOTS, f"{w}-interlude.png"))
        pg.locator(".thanks").screenshot(path=os.path.join(SHOTS, f"{w}-thanks.png"))
        pg.add_style_tag(content='.tools,.dock{visibility:visible!important}')
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(SHOTS, f"{w}-fold.png"))
        pg.locator("#events").scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0,500)"); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(SHOTS, f"{w}-scrolled-dock.png"))
        if w == 390:
            cd = pg.inner_text("#cd-d")
            print("countdown days:", cd)
            pg.click("[data-set=en]")
            print("EN:", pg.evaluate("document.documentElement.lang"), "|", pg.inner_text("#rsvp h2"))
            pg.click("[data-set=vi]")
            # lightbox
            pg.click("#gallery a >> nth=1"); pg.wait_for_timeout(300)
            print("lightbox open:", pg.evaluate("document.getElementById('lightbox').open"), pg.inner_text("#lb-count"))
            pg.screenshot(path=os.path.join(SHOTS, "390-lightbox.png"))
            pg.keyboard.press("ArrowRight"); print("after next:", pg.inner_text("#lb-count"))
            pg.keyboard.press("Escape")
            # RSVP
            pg.click("#rsvp-form button[type=submit]"); print("rsvp empty:", pg.inner_text("#rsvp-status"))
            pg.fill("#r-name", "QA Test"); pg.check("input[value=yes]"); pg.click("#rsvp-form button[type=submit]")
            pg.wait_for_timeout(500); print("rsvp ok:", pg.inner_text("#rsvp-status"))
            # wish
            pg.fill("#w-name", "QA Test"); pg.fill("#w-msg", "<b>Chúc hai bạn trăm năm hạnh phúc!</b>")
            pg.click("#wish-form button[type=submit]"); pg.wait_for_timeout(500)
            print("wish:", pg.inner_text("#wish-status"), "| first on wall:", pg.inner_text("#wall li >> nth=0"))
            pg.locator("#wishes").screenshot(path=os.path.join(SHOTS, "390-wishes-filled.png"))
            # personalised link
            pg.goto(U + "?to=Anh%20Minh", wait_until="load"); print("guest:", pg.inner_text("#guest"))
            # music button toggles
            pg.click("#music"); pg.wait_for_timeout(800); print("music pressed:", pg.get_attribute("#music", "aria-pressed"))
        ctx.close()
    b.close()

# remove QA records
for f in ("rsvp.jsonl", "wishes.jsonl"):
    path = os.path.join(ROOT, "data", f)
    if os.path.exists(path):
        rows = [l for l in open(path, encoding="utf-8") if '"QA Test"' not in l]
        open(path, "w", encoding="utf-8").writelines(rows)
print("FAIL" if fail else "PASS", fail)
