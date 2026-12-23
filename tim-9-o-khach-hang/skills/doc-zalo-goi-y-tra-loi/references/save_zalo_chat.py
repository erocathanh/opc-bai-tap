#!/usr/bin/env python3
"""Merge Zalo chat exports into private per-chat history files (JSON).

Save when a conversation is over, when nobody has answered for an hour, or on the daily saving run. Not after
every single message: that is slow and wasteful.

Inputs (one of):
  --file <export.json> | stdin   the object from __zalo.exportChat() {hoi_thoai, uid, nhom, doc_luc, tin: [...]}
  --ma <token> (repeatable)      a page from __zalo.exportCompact() or __zalo.openAndExport(), read back from the
                                 Claude Code session transcripts, so the chat text is never pasted into a shell
                                 command (it already sits in the transcript as the javascript tool's result)
Output: <dir>/<slug>.json (dir 700, file 600). Messages are keyed by Zalo's message id, so saving again only adds new
messages. A file is found by Zalo id first (private chat: the peer uid; group: g...), so a renamed chat keeps its file
and two groups with the same name keep two files. A group export without its id is refused (exit 4): open the group
from the conversation list (__zalo.open or __zalo.openAndExport) so the export carries the id.
A compact page that is not the last one («het»: false) does not move «cap_nhat_luc» (the time the chat was last saved
in full), so a half-saved chat still shows up as due in __zalo.dueForSave().
Prints counts only, never message text. The file name carries the chat name (a real person's name), so it is printed
only with --in-ten (screens may be shared on a class).
Exit: 0 saved · 2 bad input · 3 token not found or unreadable in the transcripts · 4 group without its id.

Usage:
    python3 save_zalo_chat.py --file export.json [--ra <dir>] [--in-ten]
    python3 save_zalo_chat.py --ma <token> [--ma <token> ...] [--ban-ghi <dir or .jsonl>] [--ra <dir>]
Default <dir>: du-lieu-rieng/zalo/lich-su-chat inside the folder you run this from, so run it from the project folder
(people's words stay on this machine: not in git, not on the web).
"""
import argparse
import json
import os
import re
import sys
import tempfile
import time
import unicodedata

DEFAULT_DIR = os.path.join("du-lieu-rieng", "zalo", "lich-su-chat")
TRANSCRIPTS = os.path.expanduser("~/.claude/projects")
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


class SaveError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def slugify(name):
    s = unicodedata.normalize("NFD", name or "")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "khong-ten"


def enc_id(uid):
    """Digits -> «~» + base 36 (groups «g~...»), the form zalo-reader.js z.encId() prints."""
    s = str(uid or "")

    def b36(n):
        n, out = int(n), ""
        while True:
            n, r = divmod(n, 36)
            out = B36[r] + out
            if not n:
                return out

    if s.isdigit():
        return "~" + b36(s)
    if s[:1] == "g" and s[1:].isdigit():
        return "g~" + b36(s[1:])
    return s


def dec_id(x):
    """Inverse of enc_id; anything else is returned unchanged."""
    x = str(x or "")
    try:
        if x.startswith("g~"):
            return "g" + str(int(x[2:], 36))
        if x.startswith("~"):
            return str(int(x[1:], 36))
    except ValueError:
        pass
    return x


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def find_file(folder, uid, slug):
    """Same id wins over same name. Same name but another id: a second file (two groups with one name)."""
    if uid:
        for fn in sorted(os.listdir(folder)):
            if fn.endswith(".json") and not fn.startswith("."):
                d = load(os.path.join(folder, fn))
                if isinstance(d, dict) and d.get("uid") == uid:
                    return os.path.join(folder, fn)
    path = os.path.join(folder, slug + ".json")
    if uid and os.path.exists(path):
        other = (load(path) or {}).get("uid", "")
        if other and other != uid:
            return os.path.join(folder, f"{slug}-{uid[-6:]}.json")
    return path


def key_of(m):
    return m.get("id") or (m.get("ts", "") + "|" + (m.get("noi_dung") or "")[:40])


def from_compact(p):
    """A page from __zalo.exportCompact(): t = [[encId, ts, 'A'|'H', sender, kind, text, quote], ...]."""
    own = p.get("o") or ""
    tin = []
    for row in p.get("t") or []:
        i, ts, side, sender, kind, text, quote = (list(row) + [""] * 7)[:7]
        mine = side == "A"
        tin.append({"id": dec_id(i), "ts": ts or "", "ngay_hien": "", "ben": "chu" if mine else "ho",
                    "nguoi_gui": own if mine else (sender or ""), "loai": kind or "text",
                    "noi_dung": text or "", "tra_loi": quote or ""})
    return {"hoi_thoai": p.get("c") or "", "uid": dec_id(p.get("u")), "nhom": bool(p.get("g")),
            "doc_luc": p.get("r") or "", "tin": tin, "het": bool(p.get("het", True)),
            "tong": p.get("tong"), "tu": p.get("tu") or 0}


def save_export(data, folder):
    name = (data.get("hoi_thoai") or "").strip()
    uid = (data.get("uid") or "").strip()
    msgs = data.get("tin")
    if not name or not isinstance(msgs, list):
        raise SaveError(2, "export has no chat name or no message list")
    if data.get("nhom") and not uid:
        raise SaveError(4, "group export without its group id: open the group from the conversation list "
                           "(__zalo.open or __zalo.openAndExport) and export again")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    os.chmod(folder, 0o700)
    path = find_file(folder, uid, slugify(name))
    old = load(path) if os.path.exists(path) else None
    old = old if isinstance(old, dict) else {"tin": []}

    by_key = {key_of(m): m for m in old.get("tin", [])}
    added = 0
    for m in msgs:
        k = key_of(m)
        if k not in by_key:
            added += 1
        by_key[k] = m  # the newer read wins (a recalled message then shows as recalled)

    names = list(old.get("ten_da_dung", []))
    if name not in names:
        names.append(name)
    full = data.get("het", True)
    out = {
        "hoi_thoai": name,
        "uid": uid or old.get("uid", ""),
        "nhom": bool(data.get("nhom") or old.get("nhom")),
        "ten_da_dung": names,
        "nguon": "chat.zalo.me (Zalo web chỉ có các tin đã đồng bộ về trình duyệt)",
        "cap_nhat_luc": data.get("doc_luc", "") if full else old.get("cap_nhat_luc", ""),
        "tin": sorted(by_key.values(), key=lambda m: (m.get("ts", ""), m.get("id", ""))),
    }
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    return path, len(out["tin"]), added, full


# ---------- reading compact pages back from the session transcripts ----------

def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


def _find(val, token, depth=6):
    """The export with this token inside val, also when it was wrapped in JSON.stringify(), a list or an object."""
    if isinstance(val, str) and depth and token in val:
        try:
            return _find(json.loads(val), token, depth - 1)
        except ValueError:
            return None
    if isinstance(val, dict) and val.get("__mk") == token:
        return val
    for v in (val.values() if isinstance(val, dict) else val if isinstance(val, list) else ()):
        hit = _find(v, token, depth - 1) if depth else None
        if hit is not None:
            return hit
    return None


def _decode_at_start(s, token):
    if not s.startswith(('"', '{', '[')):
        return None
    try:
        val, _ = json.JSONDecoder().raw_decode(s)
    except ValueError:
        return None
    return _find(val, token)


def _decode_payload(text, token):
    """The javascript tool returns the value as a JSON string literal, followed by tab notes.
    In a browser_batch result the literal comes after a "[javascript_tool:...]" label, and one
    text can hold several exports, so fall back to the literal that starts with this token."""
    val = _decode_at_start(text.lstrip(), token)
    if val is not None:
        return val
    mark = '"' + json.dumps('{"__mk":' + json.dumps(token))[1:-1]
    at = text.find(mark)
    while at >= 0:
        val = _decode_at_start(text[at:], token)
        if val is not None:
            return val
        at = text.find(mark, at + 1)
    return None


def _lines_backwards(path, block=8 << 20):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        pos, tail = f.tell(), b""
        while pos > 0:
            step = min(block, pos)
            pos -= step
            f.seek(pos)
            chunk = f.read(step) + tail
            parts = chunk.split(b"\n")
            tail = parts[0]
            for ln in reversed(parts[1:]):
                if ln:
                    yield ln
        if tail:
            yield tail


def find_payloads(tokens, roots, max_age_h=12):
    files = []
    for root in roots:
        if os.path.isfile(root):
            files.append(root)
            continue
        for dirpath, _dirs, fns in os.walk(root):
            for fn in fns:
                if fn.endswith(".jsonl"):
                    p = os.path.join(dirpath, fn)
                    try:
                        if time.time() - os.path.getmtime(p) <= max_age_h * 3600:
                            files.append(p)
                    except OSError:
                        continue
    files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    found, unreadable = {}, set()
    want = [t.encode() for t in tokens]
    for p in files:
        for ln in _lines_backwards(p):
            hit = [t for t, b in zip(tokens, want) if t not in found and b in ln]
            if not hit:
                continue
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            for text in _strings(o):
                for t in hit:
                    if t in text and t not in found:
                        payload = _decode_payload(text, t)
                        if payload is not None:
                            found[t] = payload
                        elif '"__mk' in text or '\\"__mk' in text:
                            unreadable.add(t)
            if len(found) == len(tokens):
                return found, unreadable
    return found, unreadable


def report(path, total, added, full, folder, show_name, page=None, group=False):
    where = os.path.basename(path) if show_name else "(file name hidden; add --in-ten to print it)"
    kind = "group" if group else "chat"
    extra = ""
    if page:
        tu, n, tong = page
        extra = f" · page {tu + 1}-{tu + n} of {tong}" + ("" if full else
                f" · MORE PAGES: export again with tu={tu + n} (same sau)")
    print(f"saved {kind} {where}: {total} messages ({added} new){extra} in {folder}")


def main():
    for out in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", help="export JSON file from __zalo.exportChat() (default: stdin)")
    ap.add_argument("--ma", action="append", default=[], help="token of an __zalo.exportCompact() page (repeatable)")
    ap.add_argument("--ban-ghi", action="append", default=[],
                    help="where to look for the tokens: a folder or .jsonl (default ~/.claude/projects, last 12 h)")
    ap.add_argument("--ra", default=DEFAULT_DIR, help="history folder")
    ap.add_argument("--in-ten", action="store_true", help="also print the saved file name (it holds the chat name)")
    a = ap.parse_args()

    try:
        if a.ma:
            found, unreadable = find_payloads(a.ma, a.ban_ghi or [TRANSCRIPTS])
            code = 0
            for t in a.ma:
                p = found.get(t)
                if p is None:
                    why = "found, but the output is not whole. Call the export ALONE in its own javascript_tool call and leave its " \
                          "result as it is: no slice(), no other text. Then save that new token. If the tool itself " \
                          "cut the output, export smaller pages with so=40" \
                        if t in unreadable else "not found in the transcripts"
                    print(f"ERROR: token {t} {why}", file=sys.stderr)
                    code = 3
                    continue
                if p.get("loi"):
                    print(f"ERROR: token {t}: the page reported {p['loi']}", file=sys.stderr)
                    code = 2
                    continue
                data = from_compact(p)
                path, total, added, full = save_export(data, a.ra)
                report(path, total, added, full, a.ra, a.in_ten, (data["tu"], len(data["tin"]), data["tong"]),
                       data["nhom"])
            return code
        if a.file:
            with open(a.file, encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = json.load(sys.stdin)
        path, total, added, full = save_export(data, a.ra)
        report(path, total, added, full, a.ra, a.in_ten, None, bool(data.get("nhom")))
        return 0
    except SaveError as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return e.code
    except (OSError, ValueError) as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
