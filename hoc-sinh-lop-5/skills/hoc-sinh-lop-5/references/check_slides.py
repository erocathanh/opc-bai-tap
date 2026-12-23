#!/usr/bin/env python3
"""Measure a slide page: enough icons, some motion, few words.

Usage:
    python3 check_slides.py <board.html>

Per card it counts: icons used from the sprite, idle motions, stage layers, visible words outside
the drawing (teacher notes and copy-prompt boxes excluded), words inside the drawing. Prints one
row per card and a final line VERDICT: PASS or VERDICT: FAIL with the reasons.
Thresholds live in LIMITS below; the skill text points here instead of repeating the numbers.
"""
import html
import re
import sys

LIMITS = {
    "card_words_max": 70,        # visible words per card outside the drawing (title + steps + caption + other)
    "caption_words_max": 24,     # the one sentence under the stage
    "step_words_max": 14,        # each step line
    "stage_words_max": 45,       # words written inside the drawing
    "icons_min": 3,              # sprite icons per card
    "icons_per_10_words_min": 1.0,
    "idle_min": 1,               # bob, shake, fade, pulse or flow per card
    "steps_min": 2,
    "steps_max": 5,              # more than five steps is hard to follow
    "title_words_max": 12,       # counted by whitespace
}
BANNED = []  # words you never want on a slide, for example ["cheap"]


def words(s):
    return len(re.findall(r"\w+", s, flags=re.UNICODE))


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def count_banned(text, word):
    """Whole words for letters (so «car» does not match «card»); plain substring for symbols."""
    w = word.lower()
    if re.search(r"\w", w):
        return len(re.findall(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text))
    return text.count(w)


def title_words(s):
    return len(s.split())


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    src = open(sys.argv[1], encoding="utf-8").read()
    fails = []
    cards = re.findall(r'(<section class="card player" id="([^"]+)" data-steps="(\d+)".*?</section>)', src, flags=re.S)
    if not cards:
        print("no cards found")
        print("VERDICT: FAIL")
        sys.exit(1)
    print(f"{'card':<10}{'steps':>6}{'icons':>7}{'idle':>6}{'layers':>8}{'words':>7}{'stageW':>8}{'icon/10w':>10}  notes")
    for block, cid, n in cards:
        n = int(n)
        stage = re.search(r'<div class="stage">(.*?)</div><div class="ctrl">', block, flags=re.S)
        stage = stage.group(1) if stage else ""
        icons = len(re.findall(r'<use href="#i-', block))
        idle = len(re.findall(r'class="[^"]*\b(bob|shake|fade|pulse|flow)\b', block))
        layers = len(re.findall(r'data-step="', stage))
        stage_words = sum(words(strip(t)) for t in re.findall(r"<text[^>]*>(.*?)</text>", stage, flags=re.S))
        outside = re.sub(r'<div class="stage">.*?</div><div class="ctrl">', "", block, flags=re.S)
        outside = re.sub(r'<details class="notes">.*?</details>', "", outside, flags=re.S)
        outside = re.sub(r'<div class="prompt">.*?</pre></div>', "", outside, flags=re.S)
        outside = re.sub(r'<span class="tag">.*?</span>', "", outside, flags=re.S)
        outside = re.sub(r'<p class="kicker">.*?</p>', "", outside, flags=re.S)
        outside = re.sub(r'<svg.*?</svg>', "", outside, flags=re.S)
        outside = re.sub(r'<button.*?</button>', "", outside, flags=re.S)
        w = words(strip(outside))
        cap = re.search(r'<p class="cap">(.*?)</p>', block, flags=re.S)
        capw = words(strip(cap.group(1))) if cap else 0
        stepw = [words(strip(s)) for s in re.findall(r'<li data-cap="\d+">(.*?)</li>', block, flags=re.S)]
        ratio = icons / max(1.0, w / 10.0)
        why = []
        title = re.search(r'<h2 id="h-[^"]*">(.*?)</h2>', block, flags=re.S)
        tw = title_words(strip(title.group(1))) if title else 0
        if n > LIMITS["steps_max"]:
            why.append(f"nhiều dòng bước ({n})")
        if tw > LIMITS["title_words_max"]:
            why.append(f"tiêu đề dài ({tw} chữ)")
        if n < LIMITS["steps_min"]:
            why.append("ít bước")
        if icons < LIMITS["icons_min"]:
            why.append("ít icon")
        if idle < LIMITS["idle_min"]:
            why.append("không có chuyển động nền")
        if layers < n - 1:
            why.append("ít lớp hình theo bước")
        if w > LIMITS["card_words_max"]:
            why.append(f"nhiều chữ ({w})")
        if capw > LIMITS["caption_words_max"]:
            why.append(f"câu dưới hình dài ({capw})")
        if stepw and max(stepw) > LIMITS["step_words_max"]:
            why.append(f"bước dài ({max(stepw)})")
        if stage_words > LIMITS["stage_words_max"]:
            why.append(f"chữ trong hình nhiều ({stage_words})")
        if ratio < LIMITS["icons_per_10_words_min"]:
            why.append(f"tỷ lệ icon thấp ({ratio:.1f})")
        if why:
            fails.append(f"{cid}: " + ", ".join(why))
        print(f"{cid:<10}{n:>6}{icons:>7}{idle:>6}{layers:>8}{w:>7}{stage_words:>8}{ratio:>10.1f}  {'; '.join(why) or 'đạt'}")
    page_checks = {
        "có prefers-reduced-motion": "prefers-reduced-motion" in src,
        "mở trang thấy bước cuối (show(n - 1))": "show(n - 1)" in src,
        "có thư viện icon (symbol)": '<symbol id="i-' in src,
    }
    # A lesson says what it is, why it matters, how to do it, and shows an example. Count the tags on the page.
    tags = " ".join(strip(t) for t in re.findall(r'<span class="tag">(.*?)</span>', src, flags=re.S)).upper()
    for label in ("WHAT", "WHY", "HOW", "VÍ DỤ"):
        page_checks[f"có thẻ {label}"] = label in tags
    for k, ok in page_checks.items():
        print(f"trang · {k}: {'đạt' if ok else 'THIẾU'}")
        if not ok:
            fails.append(f"trang: {k}")
    body = re.sub(r"<style>.*?</style>|<script>.*?</script>|<!--.*?-->", "", src, flags=re.S)
    text = strip(body).lower()
    for b in BANNED:
        c = count_banned(text, b)
        if c:
            fails.append(f"trang: chữ cấm số {BANNED.index(b) + 1} xuất hiện {c} lần")
    print(f"cards: {len(cards)}")
    if fails:
        print("VERDICT: FAIL")
        for f in fails:
            print("  - " + f)
        sys.exit(1)
    print("VERDICT: PASS")


if __name__ == "__main__":
    main()
