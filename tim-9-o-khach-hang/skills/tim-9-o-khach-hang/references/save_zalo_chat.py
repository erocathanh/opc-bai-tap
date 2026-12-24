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


_VOICE_LENGTH = re.compile(r"(--|\d{1,2}):(--|\d{2})")


def is_voice(m):
    """zalo-reader.js before v1.34 called a voice message "other" and kept only its length, such as "00:10"."""
    return m.get("loai") == "voice" or (
        m.get("loai") == "other" and bool(_VOICE_LENGTH.fullmatch((m.get("noi_dung") or "").strip())))


def voice_words(m):
    """What was said, or "" while Zalo has not turned the message into words."""
    text = m.get("noi_dung") or ""
    return "" if m.get("loai") != "voice" or text.startswith("[tin thoại") else text


def key_of(m):
    if m.get("id"):
        return m["id"]
    if m.get("ts") and is_voice(m):  # no id, and the text changes once the message is turned into words
        return m["ts"] + "|voice"
    return m.get("ts", "") + "|" + (m.get("noi_dung") or "")[:40]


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
        elif is_voice(m) and voice_words(by_key[k]) and not voice_words(m):
            continue  # words read earlier stay: Zalo may show the button again after the page is reloaded
        by_key[k] = m  # the newer read wins
        if m.get("loai") == "recalled" and m.get("ben") == "ho" and m.get("ts"):
            # Taken back by the other side: what was said goes too. Zalo drops the id then, so the time is what is left to match.
            for old_key in [x for x, o in by_key.items() if o is not m and o.get("ben") == "ho" and o.get("ts") == m["ts"]
                            and o.get("loai") not in ("recalled", "image")]:
                del by_key[old_key]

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

_JAVASCRIPT_TOOL, _BROWSER_BATCH = "javascript_tool", "browser_batch"  # last part of the tool name
_BATCH_LABEL = re.compile(r"(?m)^[ \t]*\[([a-zA-Z_]\w*:[^\]\r\n]+)\][ \t]*")
_JSON = json.JSONDecoder()


def _output_values(content, tool):
    if not isinstance(content, list):
        content = [{"type": "text", "text": content}]
    for block in content:
        if not isinstance(block, dict) or block.get("type") != "text":
            continue
        text = block.get("text")
        if tool == _JAVASCRIPT_TOOL:
            yield text
        elif isinstance(text, str):
            labels = list(_BATCH_LABEL.finditer(text))
            for i, label in enumerate(labels):
                if label[1] == "javascript_tool:javascript_exec":
                    end = labels[i + 1].start() if i + 1 < len(labels) else len(text)
                    yield text[label.end():end]


def _decode_at_start(value):
    """Read the leading JSON value before tab notes, with at most two string wrappers."""
    if isinstance(value, str):
        try:
            value, _ = _JSON.raw_decode(value.lstrip())
            for _ in range(2):
                if isinstance(value, str):
                    value = json.loads(value)
        except (ValueError, RecursionError):
            return None
    return _page_in(value) or (value if isinstance(value, dict) else None)


def _page_in(value, depth=4):
    "The export page, also when it was wrapped in an object, a list or one more string."
    if isinstance(value, dict) and "__mk" in value:
        return value
    if isinstance(value, str) and '"__mk' in value.replace('\\', '') and depth:
        try:
            return _page_in(json.loads(value), depth - 1)
        except (ValueError, RecursionError):
            return None
    for part in (value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()):
        page = _page_in(part, depth - 1) if depth else None
        if page is not None:
            return page
    return None


def _has_token_prefix(value, token):
    """Recognize a cut page only if it starts with the exact export marker."""
    if not isinstance(value, str):
        return False
    value = value.lstrip()
    for ascii_only in (False, True):
        for separator in (":", ": "):
            marker = json.dumps({"__mk": token}, ensure_ascii=ascii_only, separators=(",", separator))[:-1]
            for _ in range(3):
                if value.startswith(marker):
                    return True
                marker = json.dumps(marker, ensure_ascii=ascii_only)[:-1]
    return False


def _valid_page(page):
    if not all(isinstance(page.get(key), str) for key in ("c", "u", "r", "o")):
        return False
    if not page["c"].strip() or not page["r"] or "loi" in page:
        return False
    if not all(type(page.get(key)) is int for key in ("v", "g", "tu", "tong")):
        return False
    if page["v"] != 1 or page["g"] not in (0, 1) or not isinstance(page.get("het"), bool):
        return False
    rows = page.get("t")
    if not isinstance(rows, list) or not 0 <= page["tu"] <= page["tu"] + len(rows) <= page["tong"]:
        return False
    if page["het"] != (page["tu"] + len(rows) == page["tong"]) or (not rows and not page["het"]):
        return False
    return all(isinstance(row, list) and len(row) == 7 and all(isinstance(part, str) for part in row)
               and row[2] in ("A", "H") for row in rows)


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
    found, unreadable, remaining = {}, set(), set(tokens)
    for p in files:
        pending = {}
        for ln in _lines_backwards(p):
            has_result = b"tool_result" in ln and b"__mk" in ln
            if not has_result and not (pending and b"tool_use" in ln):
                continue
            try:
                record = json.loads(ln)
            except (ValueError, RecursionError):
                continue
            if not isinstance(record, dict) or not isinstance(record.get("message"), dict):
                continue
            blocks = record["message"].get("content")
            if not isinstance(blocks, list):
                continue
            for block in reversed(blocks):
                if not isinstance(block, dict):
                    continue
                kind = record.get("type"), block.get("type")
                if kind == ("user", "tool_result") and has_result:
                    tool_id = block.get("tool_use_id")
                    if isinstance(tool_id, str) and tool_id:
                        # An oversized result keeps only a preview here; the full copy is in toolUseResult.
                        copies = [block.get("content")] + ([record.get("toolUseResult")] if len(blocks) == 1 else [])
                        pending.setdefault(tool_id, (copies, bool(block.get("is_error"))))
                elif kind == ("assistant", "tool_use"):
                    tool_id, tool = block.get("id"), str(block.get("name") or "").rsplit("__", 1)[-1]
                    if not isinstance(tool_id, str) or tool_id not in pending:
                        continue
                    copies, failed = pending.pop(tool_id)
                    # A batch stops at its first failed step; the exports finished before it are whole.
                    if tool not in (_JAVASCRIPT_TOOL, _BROWSER_BATCH) or (failed and tool != _BROWSER_BATCH):
                        continue
                    # In a reverse scan the result comes before its tool call. Trust only the linked result.
                    for value in (v for copy in copies for v in _output_values(copy, tool)):
                        page = _decode_at_start(value)
                        token = page.get("__mk") if page is not None else None
                        if isinstance(token, str) and token in remaining:
                            if _valid_page(page):
                                found[token] = page
                                remaining.remove(token)
                            else:
                                unreadable.add(token)
                        elif page is None and isinstance(value, str) and "__mk" in value:
                            unreadable.update(t for t in remaining if _has_token_prefix(value, t) or (
                                value.lstrip().startswith("<persisted-output>") and t in value))
            if not remaining:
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
            missing = [t for t in a.ma if t not in found]
            if missing:
                for t in missing:
                    why = ("kết quả bị cắt hoặc không đủ trường; gọi lệnh xuất một mình, để nguyên kết quả; "
                           "trang quá dài thì xuất lại với so: 40"
                           if t in unreadable else "không tìm thấy kết quả từ đúng công cụ")
                    print(f"LỖI: mã {t}: {why}.", file=sys.stderr)
                print(f"LỖI: chưa lưu trang nào trong lệnh này; sửa xong thì chạy lại đủ {len(a.ma)} mã.", file=sys.stderr)
                return 3
            for t in a.ma:
                data = from_compact(found[t])
                path, total, added, full = save_export(data, a.ra)
                report(path, total, added, full, a.ra, a.in_ten, (data["tu"], len(data["tin"]), data["tong"]),
                       data["nhom"])
            return 0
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
