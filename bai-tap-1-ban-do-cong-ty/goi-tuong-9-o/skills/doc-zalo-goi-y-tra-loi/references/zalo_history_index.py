#!/usr/bin/env python3
"""Print the Zalo chat-history store as a compact index for __zalo.dueForSave() (zalo-reader.js).

Run it from the project folder: the store and the skip list are looked up in du-lieu-rieng/zalo/.

    python3 -I zalo_history_index.py            -> [[encId, [names], last message ISO, saved ISO], ...]
    python3 -I zalo_history_index.py --js       -> one line to paste into mcp__Claude_Browser__javascript_tool:
                                                   JSON.stringify(__zalo.dueForSave(INDEX, CFG)) with the skip list
                                                   (luon_doc and khong_mo of danh-sach-bo-qua.json) inlined
Ids are printed as «~» + base 36 («g~...» for groups) because the tool output hides long digit runs as card
numbers. The output holds chat names (real people): keep it local, do not run it while the screen is shared.
"""
import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_LIST = os.path.join("du-lieu-rieng", "zalo", "danh-sach-bo-qua.json")


def load_saver():
    spec = importlib.util.spec_from_file_location("save_zalo_chat", os.path.join(HERE, "save_zalo_chat.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_index(store, enc_id):
    rows = []
    for fn in sorted(os.listdir(store)):
        if not fn.endswith(".json") or fn.startswith("."):
            continue
        try:
            with open(os.path.join(store, fn), encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(d, dict):
            continue
        names = []
        for n in [d.get("hoi_thoai", "")] + list(d.get("ten_da_dung", [])):
            if n and n not in names:
                names.append(n)
        msgs = d.get("tin") or []
        last = max((m.get("ts") or "" for m in msgs), default="")
        rows.append([enc_id(d.get("uid", "")), names, last, d.get("cap_nhat_luc") or last])
    return rows


def main():
    for out in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8")
    saver = load_saver()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kho", default=saver.DEFAULT_DIR, help="history store folder")
    ap.add_argument("--bo-qua", default=SKIP_LIST, help="skip list JSON (luon_doc, khong_mo)")
    ap.add_argument("--js", action="store_true", help="print the javascript_tool line for __zalo.dueForSave")
    a = ap.parse_args()
    index = build_index(a.kho, saver.enc_id) if os.path.isdir(a.kho) else []  # nothing saved yet
    if not a.js:
        print(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
        return 0
    try:
        with open(a.bo_qua, encoding="utf-8") as f:
            skip = json.load(f)
    except (OSError, ValueError) as e:
        print(f"ERROR: skip list unreadable: {e}", file=sys.stderr)
        return 2
    names = lambda arr: [x if isinstance(x, str) else (x or {}).get("ten", "") for x in arr or []]
    cfg = {"luon_doc": names(skip.get("luon_doc")), "khong_mo": names(skip.get("khong_mo"))}  # names only: shorter paste
    print("JSON.stringify(__zalo.dueForSave(" + json.dumps(index, ensure_ascii=False, separators=(",", ":"))
          + "," + json.dumps(cfg, ensure_ascii=False, separators=(",", ":")) + "))")
    print(f"index: {len(index)} chats in the store", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
