#!/usr/bin/env python3
"""Build a page of simple picture slides from a lesson file.

One idea per card. Each card has: a kicker, a one-line title, an SVG stage drawn from a shared
icon sprite, a "next step" button that reveals the stage layer by layer, a numbered step list,
one caption sentence, and optional teacher notes. Icons idle gently (bob, shake, fade, pulse,
flowing dashes). The page is complete at rest: every card starts on its last step.

Usage:
    python3 build_slides.py <lesson.py> <out.html>

The lesson is a Python file that defines PAGE (a dict). It runs with this module's helpers in
scope (ic, tx, box, arrow, grp, prompt_box, ...), so stages are short to write.
"""
import html
import json
import runpy
import sys

# ---------------------------------------------------------------- icon sprite (48x48 each)
ICONS = {
    "robot": '<rect x="10" y="14" width="28" height="22" rx="7" fill="var(--card)"/><circle cx="19" cy="24" r="2.6" fill="currentColor" stroke="none"/><circle cx="29" cy="24" r="2.6" fill="currentColor" stroke="none"/><path d="M19 31h10M24 14V8M10 25H6M42 25h-4"/><circle cx="24" cy="6" r="2.4" fill="currentColor" stroke="none"/>',
    "person": '<circle cx="24" cy="15" r="7" fill="var(--card)"/><path d="M10 42c0-9 6-14 14-14s14 5 14 14" fill="var(--card)"/>',
    "people": '<circle cx="17" cy="16" r="6" fill="var(--card)"/><path d="M5 40c0-8 5-12 12-12s12 4 12 12" fill="var(--card)"/><circle cx="32" cy="14" r="5.5" fill="var(--card)"/><path d="M27 27c2-1 3.5-1.5 5-1.5 6.5 0 11 4 11 11.5"/>',
    "coin": '<circle cx="24" cy="24" r="16" fill="var(--gold-wash)"/><circle cx="24" cy="24" r="11"/><path d="M28 19c-1-1.4-2.6-2-4.4-2-2.6 0-4.4 1.4-4.4 3.4 0 4.7 9.2 2.4 9.2 7.4 0 2.1-2 3.6-4.8 3.6-2 0-3.8-.8-4.8-2.3M24 14v3M24 31v3"/>',
    "bag": '<path d="M18 10h12l-3 6h-6z" fill="var(--gold-wash)"/><path d="M21 16c-9 4-13 12-11 19 1 5 6 7 14 7s13-2 14-7c2-7-2-15-11-19z" fill="var(--gold-wash)"/><path d="M27 24c-.8-1-2-1.5-3.2-1.5-2 0-3.3 1-3.3 2.5 0 3.5 6.8 1.8 6.8 5.5 0 1.6-1.5 2.7-3.6 2.7-1.5 0-2.8-.6-3.6-1.7M24 20v2.3M24 34v2.3"/>',
    "rocket": '<path d="M24 4c7 6 10 14 8 24l-4 6h-8l-4-6c-2-10 1-18 8-24z" fill="var(--card)"/><circle cx="24" cy="19" r="4"/><path d="M16 28l-6 6 1 6 7-4M32 28l6 6-1 6-7-4"/><path d="M21 38c0 4 1.5 6 3 7 1.5-1 3-3 3-7" fill="var(--gold-wash)"/>',
    "chat": '<path d="M8 10h32a4 4 0 0 1 4 4v16a4 4 0 0 1-4 4H22l-9 7v-7H8a4 4 0 0 1-4-4V14a4 4 0 0 1 4-4z" fill="var(--card)"/><path d="M14 20h20M14 26h13"/>',
    "code": '<rect x="5" y="9" width="38" height="30" rx="5" fill="var(--card)"/><path d="M18 19l-6 5 6 5M30 19l6 5-6 5M26 16l-4 16"/>',
    "building": '<rect x="10" y="8" width="20" height="34" rx="2" fill="var(--card)"/><path d="M30 18h8v24h-8M15 15h3M22 15h3M15 22h3M22 22h3M15 29h3M22 29h3M17 42v-6h6v6"/>',
    "chart": '<path d="M6 42h36"/><rect x="10" y="26" width="7" height="14" rx="1.5" fill="var(--card)"/><rect x="21" y="18" width="7" height="22" rx="1.5" fill="var(--card)"/><rect x="32" y="9" width="7" height="31" rx="1.5" fill="var(--card)"/>',
    "search": '<circle cx="20" cy="20" r="11" fill="var(--card)"/><path d="M28 28l12 12"/>',
    "phone": '<rect x="14" y="4" width="20" height="40" rx="4" fill="var(--card)"/><path d="M21 9h6M22 39h4"/>',
    "laptop": '<rect x="9" y="11" width="30" height="20" rx="2.5" fill="var(--card)"/><path d="M4 36h40l-3 4H7z" fill="var(--card)"/>',
    "star": '<path d="M24 5l5.8 11.8 13 1.9-9.4 9.2 2.2 12.9L24 34.6 12.4 40.8l2.2-12.9-9.4-9.2 13-1.9z" fill="var(--gold-wash)"/>',
    "download": '<path d="M24 6v24M14 21l10 10 10-10M8 34v6h32v-6"/>',
    "funnel": '<path d="M6 8h36L28 26v12l-8 4V26z" fill="var(--card)"/>',
    "table": '<rect x="6" y="9" width="36" height="30" rx="3" fill="var(--card)"/><path d="M6 18h36M6 27h36M18 9v30M30 9v30"/>',
    "heart": '<path d="M24 41S7 31 7 18.5A8.5 8.5 0 0 1 24 13a8.5 8.5 0 0 1 17 5.5C41 31 24 41 24 41z" fill="var(--bad-wash)"/>',
    "medal": '<path d="M16 4l5 12M32 4l-5 12"/><circle cx="24" cy="29" r="13" fill="var(--gold-wash)"/><path d="M24 22l2.3 4.6 5 .7-3.6 3.5.9 5-4.6-2.4-4.6 2.4.9-5-3.6-3.5 5-.7z"/>',
    "globe": '<circle cx="24" cy="24" r="18" fill="var(--card)"/><path d="M6 24h36M24 6c5 5 7 11 7 18s-2 13-7 18c-5-5-7-11-7-18s2-13 7-18z"/>',
    "gamepad": '<path d="M14 15h20c6 0 10 6 10 14 0 6-3 9-6 9-4 0-5-5-8-5H18c-3 0-4 5-8 5-3 0-6-3-6-9 0-8 4-14 10-14z" fill="var(--card)"/><path d="M14 23v8M10 27h8"/><circle cx="32" cy="24" r="1.8" fill="currentColor" stroke="none"/><circle cx="36" cy="29" r="1.8" fill="currentColor" stroke="none"/>',
    "network": '<circle cx="24" cy="10" r="5" fill="var(--card)"/><circle cx="10" cy="36" r="5" fill="var(--card)"/><circle cx="38" cy="36" r="5" fill="var(--card)"/><path d="M21.5 14.5l-9 17M26.5 14.5l9 17M15 36h18"/>',
    "bird": '<path d="M8 28c0-9 7-15 16-15 6 0 10 3 12 7l6 1-5 4c0 8-7 13-15 13-8 0-14-4-14-10z" fill="var(--gold-wash)"/><circle cx="31" cy="21" r="2" fill="currentColor" stroke="none"/><path d="M12 27c4 1 8 0 11-4"/>',
    "ad": '<rect x="4" y="12" width="40" height="24" rx="4" fill="var(--sky-wash)"/><path d="M12 30l4-12 4 12M13.5 26h5M26 18v12h4a6 6 0 0 0 0-12z"/>',
    "calendar": '<rect x="6" y="9" width="36" height="33" rx="4" fill="var(--card)"/><path d="M6 18h36M16 5v8M32 5v8M14 26h4M22 26h4M30 26h4M14 33h4M22 33h4"/>',
    "check": '<circle cx="24" cy="24" r="18" fill="var(--good-wash)"/><path d="M15 24l6 6 12-13"/>',
    "cross": '<circle cx="24" cy="24" r="18" fill="var(--bad-wash)"/><path d="M17 17l14 14M31 17L17 31"/>',
    "lock": '<rect x="10" y="21" width="28" height="21" rx="4" fill="var(--card)"/><path d="M16 21v-6a8 8 0 0 1 16 0v6M24 29v5"/>',
    "shield": '<path d="M24 4l16 6v12c0 10-7 17-16 21C15 39 8 32 8 22V10z" fill="var(--good-wash)"/><path d="M17 23l5 5 9-10"/>',
    "doc": '<path d="M12 4h17l9 9v31H12z" fill="var(--card)"/><path d="M29 4v9h9M17 22h15M17 29h15M17 36h10"/>',
    "cap": '<path d="M4 18l20-9 20 9-20 9z" fill="var(--card)"/><path d="M12 22v9c3 3 8 5 12 5s9-2 12-5v-9M40 20v12"/>',
    "megaphone": '<path d="M6 19h8l18-10v30L14 29H6z" fill="var(--card)"/><path d="M14 29l3 11h5l-2-9M38 18c2 2 2 10 0 12"/>',
    "leaf": '<path d="M40 6C18 6 8 17 8 30c0 5 2 9 4 12 3-11 10-19 20-23-9 6-14 13-16 22 15 1 24-10 24-35z" fill="var(--good-wash)"/>',
    "bottle": '<path d="M19 4h10v6l4 7v23a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4V17l4-7z" fill="var(--card)"/><path d="M15 24h18M19 10h10"/>',
    "tag": '<path d="M6 6h18l18 18-18 18L6 24z" fill="var(--gold-wash)"/><circle cx="15" cy="15" r="3"/>',
    "gift": '<rect x="7" y="18" width="34" height="24" rx="2" fill="var(--card)"/><path d="M5 12h38v6H5zM24 12v30M24 12c-3-6-12-7-12-2 0 3 6 2 12 2zM24 12c3-6 12-7 12-2 0 3-6 2-12 2z"/>',
    "cart": '<path d="M4 8h6l5 22h22l5-15H13"/><circle cx="18" cy="38" r="3"/><circle cx="34" cy="38" r="3"/>',
    "gauge": '<path d="M8 34a16 16 0 1 1 32 0" fill="var(--card)"/><path d="M24 34l8-10"/><circle cx="24" cy="34" r="2.5" fill="currentColor" stroke="none"/>',
    "wrench": '<path d="M30 6a10 10 0 0 0-9 14L6 35l7 7 15-15a10 10 0 0 0 14-9l-6 6-6-2-2-6z" fill="var(--card)"/>',
    "warning": '<path d="M24 5l20 36H4z" fill="var(--bad-wash)"/><path d="M24 18v11M24 34v1"/>',
    "clock": '<circle cx="24" cy="24" r="18" fill="var(--card)"/><path d="M24 13v11l7 5"/>',
    "hand": '<path d="M16 26V11a3 3 0 0 1 6 0v12V8a3 3 0 0 1 6 0v15V11a3 3 0 0 1 6 0v17c0 9-5 15-13 15-6 0-9-3-12-8l-5-9a3 3 0 0 1 5-3l3 4z" fill="var(--card)"/>',
    "book": '<path d="M6 9h14a5 5 0 0 1 4 2 5 5 0 0 1 4-2h14v30H28a5 5 0 0 0-4 2 5 5 0 0 0-4-2H6z" fill="var(--card)"/><path d="M24 11v30"/>',
    "store": '<rect x="6" y="6" width="36" height="36" rx="9" fill="var(--sky-wash)"/><path d="M17 33l7-18 7 18M15 27h18"/>',
    "spark": '<path d="M24 4v10M24 34v10M4 24h10M34 24h10M10 10l7 7M31 31l7 7M38 10l-7 7M17 31l-7 7"/>',
    "pie": '<circle cx="24" cy="24" r="17" fill="var(--gold-wash)"/><path d="M24 24V7a17 17 0 0 1 16.2 22.2z" fill="var(--card)"/><path d="M24 24l16.2 5.2"/>',
}

MARKER_COLORS = ("ink", "gold", "bad", "good", "sky", "soft")


def esc(s):
    return html.escape(str(s), quote=True)


def _attrs(step=None, until=None, pos=None, cls=None, style=None, extra=None):
    a = []
    if step is not None:
        a.append(f'data-step="{step}"')
    if until is not None:
        a.append(f'data-until="{until}"')
    if pos is not None:
        a.append("data-pos='" + json.dumps(pos) + "'")
    if cls:
        a.append(f'class="{cls}"')
    if style:
        a.append(f'style="{style}"')
    if extra:
        a.append(extra)
    return (" " + " ".join(a)) if a else ""


# ---------------------------------------------------------------- stage helpers for specs
def ic(name, x, y, s=48, color="ink", step=None, until=None, cls=None, pos=None):
    """One icon from the sprite. cls: bob | shake | fade | pulse (idle motion)."""
    assert name in ICONS, f"unknown icon {name}"
    style = f"color:var(--{color})"
    if cls and "pulse" in cls.split():
        # Chrome scales a <use> with a large x/y around the wrong centre (icon drifts ~20px, reported by
        # Place it at 0,0 inside a translated group so the centre is right.
        use = (f'<g transform="translate({x} {y})"><use href="#i-{name}" x="0" y="0" width="{s}" height="{s}"'
               f'{_attrs(None, None, None, cls, style)}/></g>')
    else:
        use = f'<use href="#i-{name}" x="{x}" y="{y}" width="{s}" height="{s}"{_attrs(None, None, None, cls, style)}/>'
    if step is None and until is None and pos is None:
        return use
    return f"<g{_attrs(step, until, pos)}>{use}</g>"


def tx(x, y, text, size=16, color="ink", weight=700, anchor="middle", step=None, until=None, cls=None):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="var(--{color})" '
            f'text-anchor="{anchor}"{_attrs(step, until, None, cls)}>{esc(text)}</text>')


def box(x, y, w, h, fill="card", stroke="line", r=12, sw=2, step=None, until=None, cls=None, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="var(--{fill})" '
            f'stroke="var(--{stroke})" stroke-width="{sw}"{d}{_attrs(step, until, None, cls)}/>')


def arrow(d, color="gold", step=None, until=None, flow=False, sw=3, head=True):
    assert color in MARKER_COLORS, color
    m = f' marker-end="url(#ah-{color})"' if head else ""
    return (f'<path d="{d}" fill="none" stroke="var(--{color})" stroke-width="{sw}" stroke-linecap="round"{m}'
            f'{_attrs(step, until, None, "flow" if flow else None)}/>')


def grp(*parts, step=None, until=None, pos=None, cls=None):
    return f"<g{_attrs(step, until, pos, cls)}>" + "".join(parts) + "</g>"


def raw(svg):
    return svg


def prompt_box(pid, label, text):
    return (f'<div class="prompt"><div class="prompt-bar"><span>{esc(label)}</span>'
            f'<button type="button" data-copy="{pid}">Chép câu lệnh</button></div>'
            f'<pre id="{pid}">{esc(text)}</pre></div>')


# ---------------------------------------------------------------- page shell
CSS = r"""
/* Layout: a picture book of animated stages; each card = one idea, one moving drawing, a step list, one sentence */
:root{--paper:#f4f6f9;--card:#ffffff;--ink:#16223a;--soft:#5b6478;--gold:#b8892a;--gold-wash:#f6ead0;--line:#d8dde6;--bad:#b8483e;--bad-wash:#f7e0dc;--good:#2f7a55;--good-wash:#dcefe4;--sky:#3b6db3;--sky-wash:#dfe8f6;
--display:"Fraunces",Georgia,"Times New Roman",serif;--body:"Be Vietnam Pro",-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--mono:ui-monospace,Menlo,monospace}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#0f1726;--card:#172238;--ink:#eef1f6;--soft:#a7b0c2;--gold:#e0b45a;--gold-wash:#3b3221;--line:#2c3954;--bad:#ec8f85;--bad-wash:#3f2525;--good:#82d4a6;--good-wash:#1f3a2d;--sky:#8fb4ea;--sky-wash:#1e2f4b;color-scheme:dark}}
:root[data-theme="dark"]{--paper:#0f1726;--card:#172238;--ink:#eef1f6;--soft:#a7b0c2;--gold:#e0b45a;--gold-wash:#3b3221;--line:#2c3954;--bad:#ec8f85;--bad-wash:#3f2525;--good:#82d4a6;--good-wash:#1f3a2d;--sky:#8fb4ea;--sky-wash:#1e2f4b;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--body);line-height:1.5;margin:0;font-size:17px}
.wrap{max-width:900px;margin:0 auto;padding-block:28px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:28px}
a{color:var(--sky)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--sky);outline-offset:2px}
.top{display:grid;gap:12px}
.kicker{margin:0;text-transform:uppercase;letter-spacing:.08em;font-size:.78rem;font-weight:700;color:var(--gold)}
h1{font-family:var(--display);font-weight:800;font-size:clamp(2rem,5.4vw,3.1rem);line-height:1.08;margin:0;text-wrap:balance}
h2{font-family:var(--display);font-weight:800;font-size:clamp(1.35rem,3.4vw,1.9rem);line-height:1.15;margin:0;text-wrap:balance}
.lead{font-size:clamp(1.05rem,2.4vw,1.25rem);color:var(--soft);margin:0;max-width:40em}
.chips{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.chip{display:grid;grid-template-columns:44px minmax(0,1fr);gap:2px 12px;align-items:center;padding:12px 14px;border-radius:14px;background:var(--card);border:2px solid var(--line);color:var(--ink);text-decoration:none}
a.chip:hover{border-color:var(--gold)}
.chip svg{grid-row:span 2;width:44px;height:44px}
.chip b{font-family:var(--display);font-size:1.15rem;line-height:1.2}
.chip span{font-size:.9rem;color:var(--soft)}
.chapter{display:grid;grid-template-columns:auto minmax(0,1fr);gap:16px;align-items:center;margin-top:12px;scroll-margin-top:16px}
.chapter>b{font-family:var(--display);font-size:clamp(1.8rem,4vw,2.5rem);line-height:1;color:var(--card);background:var(--ink);border-radius:14px;padding:12px 16px}
.chapter.sky>b{background:var(--sky)}.chapter.gold>b{background:var(--gold)}.chapter.bad>b{background:var(--bad)}.chapter.good>b{background:var(--good)}
.chapter p{margin:2px 0 0;color:var(--soft)}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 18px 20px;display:grid;grid-template-columns:minmax(0,1fr);gap:12px;min-width:0;scroll-margin-top:16px}
.tagline{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.tag{font-family:var(--mono);font-size:.78rem;font-weight:700;letter-spacing:.06em;color:var(--gold);background:var(--gold-wash);padding:3px 8px;border-radius:6px}
.stage{overflow-x:auto;border-radius:14px;background:var(--paper)}
.stage svg{display:block;width:100%;height:auto;min-width:560px;font-family:var(--body)}
.ctrl{display:flex;align-items:center;gap:12px}
.play{font:inherit;font-weight:700;font-size:.95rem;display:inline-flex;align-items:center;gap:8px;padding:9px 16px;border-radius:999px;border:2px solid var(--gold);background:var(--gold-wash);color:var(--ink);cursor:pointer;white-space:nowrap}
.play svg{width:14px;height:14px}
.bar{flex:1;height:6px;border-radius:3px;background:var(--line);overflow:hidden}
.bar i{display:block;height:100%;width:100%;background:var(--gold);transition:width .5s}
.steps{list-style:none;margin:0;padding:0;display:grid;gap:6px;counter-reset:st}
.steps li{display:grid;grid-template-columns:30px 1fr;gap:10px;align-items:start;padding:7px 10px;border-radius:10px;color:var(--soft);counter-increment:st;transition:background .4s,color .4s;cursor:pointer}
.steps li::before{content:counter(st);width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:.85rem;background:var(--line);color:var(--ink);transition:background .4s}
.steps li.done{color:var(--ink)}
.steps li.done::before{background:var(--gold-wash)}
.steps li.now{background:var(--gold-wash);color:var(--ink)}
.steps li.now::before{background:var(--gold);color:var(--card)}
.cap{margin:0;font-size:clamp(1.12rem,2.7vw,1.38rem);font-weight:600;line-height:1.35;text-wrap:balance}
.quote{margin:0;font-family:var(--display);font-size:clamp(1.15rem,3vw,1.5rem);line-height:1.3;font-weight:600;border-left:5px solid var(--gold);padding:4px 0 4px 14px}
.notes{border-top:1px dashed var(--line);padding-top:8px;font-size:.92rem;color:var(--soft)}
.notes summary{cursor:pointer;font-weight:700;color:var(--ink)}
.notes p,.notes ul,.notes ol{margin:8px 0 0}
.fig-img{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:14px;align-items:start}
.fig-img img{width:100%;height:auto;border-radius:12px;display:block}
.prompt{border:2px solid var(--gold);border-radius:12px;overflow:hidden;background:var(--paper);min-width:0}
.prompt-bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 12px;padding:8px 12px;border-bottom:1px solid var(--line)}
.prompt-bar span{font-weight:700;font-size:.92rem}
.prompt-bar button,.exsw button{font:inherit;font-weight:700;font-size:.9rem;min-height:40px;padding:0 16px;border-radius:999px;border:2px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.exsw{display:flex;flex-wrap:wrap;gap:8px}
.exsw button[aria-pressed="true"]{background:var(--gold);border-color:var(--gold);color:#16223a}
.prompt pre{margin:0;padding:12px 14px;white-space:pre-wrap;word-break:break-word;font:.9rem/1.6 var(--body);color:var(--ink)}
.comment{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;padding:12px 16px;border-radius:12px;border:2px dashed var(--gold)}
.comment b{font-family:var(--display);font-size:1.25rem;color:var(--gold)}
.end{background:var(--gold-wash);border-radius:18px;padding:20px;display:grid;gap:12px}
.end h2{font-size:clamp(1.3rem,3.2vw,1.7rem)}
footer{display:grid;gap:6px;color:var(--soft);font-size:.88rem;border-top:1px solid var(--line);padding-top:14px}
footer ol{margin:0;padding-left:20px;display:grid;gap:4px}
[data-step],[data-pos],[data-until]{transition:opacity .6s ease,transform .9s cubic-bezier(.3,.7,.2,1)}
.off{opacity:0!important}
[data-ex-show]{transition:opacity .4s}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}
@keyframes fade{0%,100%{opacity:.95}50%{opacity:.25}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}
@keyframes flow{to{stroke-dashoffset:-28}}
.bob{animation:bob 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.shake{animation:shake 1.2s ease-in-out infinite;transform-box:fill-box}
.fade{animation:fade 2.2s ease-in-out infinite}
.pulse{animation:pulse 1.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.flow{stroke-dasharray:8 6;animation:flow 1.1s linear infinite}
@media (max-width:640px){.fig-img{grid-template-columns:minmax(0,1fr)}}
@media (prefers-reduced-motion: reduce){.bob,.shake,.fade,.pulse,.flow{animation:none!important}[data-step],[data-pos],[data-until],.bar i,.steps li{transition:none!important}}
"""

PLAYER_JS = r"""
(function () {
  function Player(root) {
    var n = +root.dataset.steps;
    var steps = root.querySelectorAll('[data-step]'), untils = root.querySelectorAll('[data-until]');
    var moves = root.querySelectorAll('[data-pos]'), caps = root.querySelectorAll('[data-cap]');
    var bar = root.querySelector('.bar i'), btn = root.querySelector('.play');
    function posFor(el, k) {
      var p = JSON.parse(el.getAttribute('data-pos')), best = null;
      Object.keys(p).map(Number).sort(function (a, b) { return a - b; }).forEach(function (key) { if (key <= k) best = p[key]; });
      return best;
    }
    function show(k) {
      steps.forEach(function (e) { e.classList.toggle('off', +e.getAttribute('data-step') > k); });
      untils.forEach(function (e) { if (k > +e.getAttribute('data-until')) e.classList.add('off'); else if (!e.hasAttribute('data-step') || +e.getAttribute('data-step') <= k) e.classList.remove('off'); });
      moves.forEach(function (e) { var b = posFor(e, k); if (b) e.style.transform = 'translate(' + b[0] + 'px,' + b[1] + 'px)'; });
      caps.forEach(function (c) { var i = +c.getAttribute('data-cap'); c.classList.toggle('now', i === k); c.classList.toggle('done', i < k); });
      if (bar) bar.style.width = Math.min(100, ((k + 1) / n) * 100) + '%';
    }
    /* On a phone the drawing is wider than the screen, so scroll it sideways to what this step just added or moved.
       A moving item is still on its way when this runs: add the distance it has left to travel. */
    var stage = root.querySelector('.stage'), calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    function follow(k) {
      if (!stage || stage.scrollWidth <= stage.clientWidth + 1) return;
      var box = stage.getBoundingClientRect(), svg = stage.querySelector('svg'), unit = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width, spans = [];
      function add(e) {
        var r = e.getBoundingClientRect(), left = 0, m = e.closest('[data-pos]');
        if (!r.width || e.closest('.off')) return;
        if (m && root.contains(m)) { var to = posFor(m, k), at = new DOMMatrix(getComputedStyle(m).transform); if (to) left = (to[0] - at.m41) * unit; }
        spans.push([r.left + left - box.left, r.right + left - box.left]);
      }
      function parts(g) { if (g.matches('text,use,image')) return [g]; var i = g.querySelectorAll('text,use,image'); return i.length ? Array.prototype.slice.call(i) : [g]; }
      steps.forEach(function (e) { if (+e.getAttribute('data-step') === k) parts(e).forEach(add); });
      moves.forEach(function (e) { if (k > 0 && k in JSON.parse(e.getAttribute('data-pos')) && !e.closest('.off')) parts(e).forEach(add); });
      if (!spans.length) return;
      /* the spot that shows the most new items; among equal spots, the one that centres them */
      var w = box.width, lo = Infinity, hi = -Infinity, best = null;
      spans.forEach(function (s) { lo = Math.min(lo, s[0]); hi = Math.max(hi, s[1]); });
      var spots = [(lo + hi - w) / 2, lo - 8, hi - w + 8];
      spans.forEach(function (s) { spots.push(s[0] - 8, s[1] - w + 8); });
      var max = stage.scrollWidth - stage.clientWidth;
      spots.forEach(function (x) {
        x = Math.max(-stage.scrollLeft, Math.min(max - stage.scrollLeft, x));
        var whole = spans.filter(function (s) { return s[0] >= x - 1 && s[1] <= x + w + 1; }).length;
        if (!best || whole > best[1]) best = [x, whole];
      });
      stage.scrollTo({left: stage.scrollLeft + best[0], behavior: calm ? 'auto' : 'smooth'});
    }
    var cur = n - 1;
    if (btn) btn.addEventListener('click', function () { cur = cur >= n - 1 ? 0 : cur + 1; show(cur); follow(cur); });
    caps.forEach(function (c) { c.addEventListener('click', function () { cur = +c.getAttribute('data-cap'); show(cur); follow(cur); }); });
    show(n - 1);
    caps.forEach(function (c) { c.classList.add('done'); c.classList.remove('now'); }); /* complete at rest */
  }
  document.querySelectorAll('.player').forEach(function (r) { Player(r); });

  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pre = document.getElementById(btn.getAttribute('data-copy')); if (!pre) return;
      var sel = function () { var s = window.getSelection(), r = document.createRange(); r.selectNodeContents(pre); s.removeAllRanges(); s.addRange(r); };
      var done = function () { btn.textContent = 'Đã chép'; setTimeout(function () { btn.textContent = 'Chép câu lệnh'; }, 1800); };
      var fail = function () { sel(); btn.textContent = 'Đã bôi đen, bấm Cmd+C'; };
      try { navigator.clipboard.writeText(pre.textContent).then(done, fail); } catch (e) { fail(); }
    });
  });

  document.querySelectorAll('.exsw').forEach(function (grp) {
    var target = document.getElementById(grp.getAttribute('data-target'));
    grp.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        var ex = b.getAttribute('data-ex');
        if (target) target.querySelectorAll('[data-ex-show]').forEach(function (el) { el.classList.toggle('off', el.getAttribute('data-ex-show') !== ex); });
        grp.querySelectorAll('button').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      });
    });
  });
})();
"""

PLAY_ICON = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5l9 5.5-9 5.5z" fill="currentColor"/></svg>'


def sprite():
    syms = "".join(
        f'<symbol id="i-{k}" viewBox="0 0 48 48"><g fill="none" stroke="currentColor" stroke-width="2.6" '
        f'stroke-linecap="round" stroke-linejoin="round">{v}</g></symbol>' for k, v in ICONS.items())
    marks = "".join(
        f'<marker id="ah-{c}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--{c})"/></marker>' for c in MARKER_COLORS)
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{syms}{marks}</defs></svg>'


def chip_icon(name, color):
    return f'<svg viewBox="0 0 48 48" aria-hidden="true"><use href="#i-{name}" style="color:var(--{color})"/></svg>'


def render_card(c):
    n = len(c["steps"])
    assert n >= 2, f"card {c['id']} needs at least 2 steps"
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in c.get("tags", []))
    kicker = f'<p class="kicker">{esc(c["kicker"])}</p>' if c.get("kicker") else ""
    tagline = f'<div class="tagline">{tags}</div>' if tags else ""
    caps = "".join(f'<li data-cap="{i}">{esc(s)}</li>' for i, s in enumerate(c["steps"]))
    before = c.get("before", "")
    after = c.get("after", "")
    notes = f'<details class="notes"><summary>Ghi chú cho người dạy</summary>{c["notes"]}</details>' if c.get("notes") else ""
    cap = f'<p class="cap">{esc(c["caption"])}</p>' if c.get("caption") else ""
    view = c.get("view", "0 0 720 360")
    return (f'<section class="card player" id="{c["id"]}" data-steps="{n}" aria-labelledby="h-{c["id"]}">'
            f'{kicker}{tagline}<h2 id="h-{c["id"]}">{esc(c["title"])}</h2>{before}'
            f'<div class="stage"><svg viewBox="{view}" role="img" aria-label="{esc(c.get("alt", c["title"]))}">{c["stage"]}</svg></div>'
            f'<div class="ctrl"><button type="button" class="play">{PLAY_ICON}Bước tiếp</button><div class="bar"><i></i></div></div>'
            f'<ol class="steps">{caps}</ol>{cap}{after}{notes}</section>')


def render(page):
    out = []
    out.append(f'<title>{esc(page["title"])}</title>')
    out.append('<meta name="claude:viewport-fit-sides" content="cover">')
    out.append('<meta charset="utf-8">')
    out.append('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap">')
    if page.get("comment"):
        out.append(f'<!-- {page["comment"]} -->')
    out.append(f"<style>{CSS}{page.get('css', '')}</style>")
    out.append(sprite())
    out.append('<div class="wrap">')
    top = [f'<p class="kicker">{esc(page["kicker"])}</p>', f'<h1>{esc(page["h1"])}</h1>']
    if page.get("lead"):
        top.append(f'<p class="lead">{esc(page["lead"])}</p>')
    if page.get("ask"):
        top.append('<div class="chips" aria-label="Câu hỏi mở đầu">' + "".join(
            f'<div class="chip">{chip_icon(i, col)}<b>{esc(b)}</b><span>{esc(s)}</span></div>' for (i, col, b, s) in page["ask"]) + "</div>")
    if page.get("route"):
        top.append('<nav class="chips" aria-label="Lộ trình">' + "".join(
            f'<a class="chip" href="#{h}">{chip_icon(i, col)}<b>{esc(b)}</b><span>{esc(s)}</span></a>' for (i, col, b, s, h) in page["route"]) + "</nav>")
    out.append('<header class="top">' + "".join(top) + "</header>")
    for blk in page["blocks"]:
        if "chapter" in blk:
            ch = blk["chapter"]
            out.append(f'<div class="chapter {ch.get("tone", "")}" id="{ch["id"]}"><b>{esc(ch["badge"])}</b>'
                       f'<div><h2>{esc(ch["title"])}</h2><p>{esc(ch.get("sub", ""))}</p></div></div>')
        elif "card" in blk:
            out.append(render_card(blk["card"]))
        elif "html" in blk:
            out.append(blk["html"])
    if page.get("end"):
        out.append(page["end"])
    if page.get("sources"):
        out.append('<footer><strong>Nguồn</strong><ol>' + "".join(f"<li>{s}</li>" for s in page["sources"]) + "</ol>"
                   + "".join(f"<p>{p}</p>" for p in page.get("footnotes", [])) + "</footer>")
    out.append("</div>")
    out.append(f"<script>{PLAYER_JS}</script>")
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    helpers = {k: v for k, v in globals().items() if not k.startswith("_") or k == "_attrs"}
    ns = runpy.run_path(sys.argv[1], init_globals=helpers)
    page = ns["PAGE"]
    html_out = render(page)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"built {sys.argv[2]}: {len(html_out)} bytes, {sum(1 for b in page['blocks'] if 'card' in b)} cards")


if __name__ == "__main__":
    main()
