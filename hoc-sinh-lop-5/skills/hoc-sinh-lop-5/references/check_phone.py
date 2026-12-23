#!/usr/bin/env python3
"""Phone check for a slide page: does each click on «Bước tiếp» bring the new picture into view?

On a phone the drawing is wider than the screen, so a new layer can appear in the hidden part.
For every step of every card this taps the real button on a 390 px wide page, waits for the
movement to finish, and counts how many of the step's new or moved items (labels, icons, photos)
have their centre inside the visible part of the drawing. A step fails when fewer than half do.

Usage:
    python3 check_phone.py <slides.html> [more boards] [--width 390] [--webkit] [--list]
--webkit uses Safari's engine (what an iPhone runs) instead of Chrome's; --list names each failing step.
Exit code 0 = every step passes, 1 = at least one step fails.
Each click waits one second, so the cards are shared out over eight browsers: about 20 seconds per 100 clicks.
"""
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

from playwright.sync_api import sync_playwright

PROBE = r"""
([cid, k]) => {
  const root = document.getElementById(cid), stage = root.querySelector('.stage'), box = stage.getBoundingClientRect();
  const fresh = [...root.querySelectorAll('.stage [data-step="' + k + '"]')];
  root.querySelectorAll('.stage [data-pos]').forEach(e => { if (k > 0 && k in JSON.parse(e.getAttribute('data-pos')) && !e.closest('.off')) fresh.push(e); });
  const items = new Set();
  fresh.forEach(g => {
    if (g.matches('text,use,image')) items.add(g);
    g.querySelectorAll('text,use,image').forEach(i => items.add(i));
  });
  if (!items.size) fresh.forEach(g => items.add(g));
  let all = 0, seen = 0, lo = Infinity, hi = -Infinity;
  items.forEach(i => { if (i.closest('.off')) return; const r = i.getBoundingClientRect(); if (!r.width) return;
    all++; const c = (r.left + r.right) / 2; if (c >= box.left && c <= box.right) seen++; });
  fresh.forEach(i => { const r = i.getBoundingClientRect(); if (r.width) { lo = Math.min(lo, r.left); hi = Math.max(hi, r.right); } });
  const span = hi > lo ? Math.max(0, Math.min(hi, box.right) - Math.max(lo, box.left)) / (hi - lo) : 1;
  return {all, seen, span, moved: fresh.filter(e => !e.hasAttribute('data-step') || +e.getAttribute('data-step') !== k).length, wide: stage.scrollWidth > stage.clientWidth + 1};
}
"""


CARD = re.compile(r'<section class="card player" id="([^"]+)" data-steps="(\d+)"')
CLICKS_PER_JOB = 14


def check(job):
    """Click through some cards of one board in a browser of its own."""
    path, cards, width, engine = job
    rows, errs = [], []
    with sync_playwright() as p:
        browser = getattr(p, engine).launch()
        page = browser.new_page(viewport={"width": width, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto("file://" + os.path.abspath(path))
        # The artifact host adds this tag; a local file has none, and a phone would then lay the page out 980 px wide.
        page.evaluate("""() => { if (!document.querySelector('meta[name=viewport]')) { const m = document.createElement('meta');
            m.name = 'viewport'; m.content = 'width=device-width, initial-scale=1'; document.head.appendChild(m); } }""")
        page.wait_for_timeout(400)
        layout = page.evaluate("document.documentElement.clientWidth")
        assert layout == width, f"page is laid out {layout} px wide, not {width}: the measurement would mean nothing"
        for cid, n in cards:
            btn = page.locator(f"#{cid} .ctrl button").first
            for k in range(n):
                btn.tap()
                page.wait_for_timeout(1050)
                rows.append((cid, k + 1, page.evaluate(PROBE, [cid, k])))
        browser.close()
    return rows, errs


def jobs_for(path, width, engine):
    cards = [(c, int(n)) for c, n in CARD.findall(open(path, encoding="utf-8").read())]
    out, group = [], []
    for card in cards:
        group.append(card)
        if sum(n for _, n in group) >= CLICKS_PER_JOB:
            out.append((path, group, width, engine))
            group = []
    return out + ([(path, group, width, engine)] if group else [])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    width = int(sys.argv[sys.argv.index("--width") + 1]) if "--width" in sys.argv else 390
    engine = "webkit" if "--webkit" in sys.argv else "chromium"
    boards = [a for a in args if a != str(width)]
    if not boards:
        print(__doc__)
        return 2
    bad_total = 0
    with ProcessPoolExecutor(max_workers=8) as pool:
        plan = [(path, [pool.submit(check, j) for j in jobs_for(path, width, engine)]) for path in boards]
        for path, parts in plan:
            done = [f.result() for f in parts]
            rows, errs = [r for d in done for r in d[0]], sorted({e for d in done for e in d[1]})
            if not rows:
                print(f"{os.path.basename(path)}: no cards found, is this a slide page?")
                bad_total += 1
                continue
            live = [r for r in rows if r[2]["all"]]
            bad = [r for r in live if r[2]["seen"] * 2 < r[2]["all"]]
            half = [r for r in live if r[2]["span"] < 0.5]
            full = [r for r in live if r[2]["seen"] == r[2]["all"]]
            bad_total += len(bad) + len(errs)
            wide = len({r[0] for r in rows if r[2]["wide"]})
            if not wide:
                print(f"{os.path.basename(path)}: no drawing is wider than {width} px, so there is nothing to follow")
            print(f"{os.path.basename(path)}: {len(rows)} clicks, {wide} drawings wider than the screen, {len(bad)} with most new items hidden, "
                  f"{len(half)} with under half the new layer in view, {len(full)} with every item in view, "
                  f"{sum(1 for r in live if r[2]['moved'])} with a moving item, page errors: {errs or 'none'}")
            if "--list" in sys.argv:
                for cid, k, r in bad:
                    print(f"   {cid} step {k}: {r['seen']}/{r['all']} items in view, layer {r['span']:.0%}, moved {r['moved']}")
    print("VERDICT:", "PASS" if not bad_total else f"FAIL ({bad_total} problems)")
    return 1 if bad_total else 0


if __name__ == "__main__":
    sys.exit(main())
