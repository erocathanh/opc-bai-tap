#!/usr/bin/env python3
"""Merge one Zalo chat export into a private per-contact history file (JSON).

Save each Zalo chat you take part in to a private JSON file on this machine.

Input:  the object returned by __zalo.exportChat() (zalo-reader.js), on stdin or with --file
        {hoi_thoai, uid, doc_luc, tin: [{id, ts, ngay_hien, ben, nguoi_gui, loai, noi_dung, tra_loi}]}
Output: <dir>/<slug of chat name>.json (dir 700, file 600). Messages are keyed by Zalo's global message id,
        so saving the same chat again only adds new messages. A contact renamed later is found again by
        its Zalo uid and keeps one file. Prints counts only, never message text.

Usage:
    python3 save_zalo_chat.py --file export.json [--ra <dir>]
    python3 save_zalo_chat.py [--ra <dir>] < export.json
Default <dir>: du-lieu-rieng/zalo/lich-su-chat inside the project folder (keep it out of git and off the web).
"""
import argparse
import json
import os
import re
import sys
import tempfile
import unicodedata

DEFAULT_DIR = os.path.join("du-lieu-rieng", "zalo", "lich-su-chat")


def slugify(name):
    s = unicodedata.normalize("NFD", name or "")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "khong-ten"


def find_file(folder, uid, slug):
    """Same uid wins over same name, so a renamed contact keeps its history."""
    if uid:
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".json"):
                continue
            try:
                with open(os.path.join(folder, fn), encoding="utf-8") as f:
                    if json.load(f).get("uid") == uid:
                        return os.path.join(folder, fn)
            except (OSError, ValueError):
                continue
    return os.path.join(folder, slug + ".json")


def key_of(m):
    return m.get("id") or (m.get("ts", "") + "|" + (m.get("noi_dung") or "")[:40])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", help="export JSON file (default: stdin)")
    ap.add_argument("--ra", default=DEFAULT_DIR, help="history folder")
    a = ap.parse_args()
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.load(sys.stdin)
    name = (data.get("hoi_thoai") or "").strip()
    uid = (data.get("uid") or "").strip()
    msgs = data.get("tin")
    if not name or not isinstance(msgs, list):
        sys.exit("ERROR: export has no chat name or no message list")

    os.makedirs(a.ra, mode=0o700, exist_ok=True)
    os.chmod(a.ra, 0o700)
    path = find_file(a.ra, uid, slugify(name))
    old = {"tin": []}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = json.load(f)

    by_key = {key_of(m): m for m in old.get("tin", [])}
    added = 0
    for m in msgs:
        k = key_of(m)
        if k not in by_key:
            added += 1
        by_key[k] = m  # the newer read wins (a recalled message then shows as recalled)

    names = old.get("ten_da_dung", [])
    if name not in names:
        names.append(name)
    out = {
        "hoi_thoai": name,
        "uid": uid or old.get("uid", ""),
        "ten_da_dung": names,
        "nguon": "chat.zalo.me (Zalo web chỉ có các tin đã đồng bộ về trình duyệt)",
        "cap_nhat_luc": data.get("doc_luc", ""),
        "tin": sorted(by_key.values(), key=lambda m: (m.get("ts", ""), m.get("id", ""))),
    }
    fd, tmp = tempfile.mkstemp(dir=a.ra, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    print(f"saved 1 chat history file: {len(out['tin'])} messages ({added} new)")


if __name__ == "__main__":
    main()
