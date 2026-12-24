#!/usr/bin/env python3
"""Read the saved Zalo history of one chat BEFORE opening that chat to send a message.

Read the store first; when the store has nothing for that chat, chat as with a new person.
Run it from the project folder: the store is du-lieu-rieng/zalo/lich-su-chat.

Lookup order: <store>/<slug of name>.json (same naming as save_zalo_chat.py), then any stored file whose
chat name or past names (ten_da_dung) match after Unicode normalisation, then --uid.
Prints how the owner wants this person addressed (see ADDRESS_FILE), a summary, the last N messages, and the
care logs (*.md in the store's parent folder) that mention the chat name. Message text is printed: do not run
while the screen is shared or recorded.

ADDRESS_FILE is a tab-separated file in the store's parent folder with the columns ten_zalo, uid, goi (what we
call them), tu_xung (what we call ourselves; empty = avoid it) and nguon (the owner's words and their date).
Only the owner's own choices go there. It is append-only: for one person the lowest line wins.

Exit codes: 0 found · 3 not in store (chat as new) · 2 bad call or unreadable store.

Usage:
    python3 -I read_zalo_chat.py --ten "<chat name>" [--so-tin 30 | --tat-ca] [--uid <zalo uid>] [--kho <dir>]
"""
import argparse
import importlib.util
import json
import os
import re
import sys
import unicodedata

SAVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "doc-zalo-goi-y-tra-loi", "references", "save_zalo_chat.py")
ADDRESS_FILE = "xung-ho.tsv"


def load_saver():
    """Reuse slugify and DEFAULT_DIR from the saver so both tools name files the same way."""
    if not os.path.exists(SAVER):
        return None
    spec = importlib.util.spec_from_file_location("save_zalo_chat", SAVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # the saver only runs main() under __main__
    return mod


def fallback_slugify(name):
    # keep in sync with save_zalo_chat.slugify; used only when the saver file is missing
    s = unicodedata.normalize("NFD", name or "")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80] or "khong-ten"


def norm(name):
    return " ".join(unicodedata.normalize("NFC", name or "").casefold().split())


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def find_history(store, name, uid, slugify):
    """Id first. By name only when exactly one stored chat carries that name; two groups can share one name,
    so several hits come back as a list for the caller to report, never as a silent pick."""
    entries = []
    for fn in sorted(os.listdir(store)):
        if fn.endswith(".json") and not fn.startswith("."):
            data = load_json(os.path.join(store, fn))
            if isinstance(data, dict):
                entries.append((os.path.join(store, fn), data))
    if uid:
        for path, data in entries:
            if data.get("uid") == uid:
                return path, data, []
    if not name:
        return None, None, []
    want_name, want_slug = norm(name), slugify(name)
    hits = [(p, d) for p, d in entries
            if any(norm(n) == want_name or slugify(n) == want_slug
                   for n in [d.get("hoi_thoai", "")] + list(d.get("ten_da_dung", [])) if n)]
    if len(hits) == 1:
        return hits[0][0], hits[0][1], []
    return None, None, hits


def care_logs(folder, name):
    if not name or not os.path.isdir(folder):
        return []
    want = unicodedata.normalize("NFC", name)
    hits = []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".md"):
            continue
        try:
            with open(os.path.join(folder, fn), encoding="utf-8") as f:
                if want in unicodedata.normalize("NFC", f.read()):
                    hits.append(fn)
        except OSError:
            continue
    return hits


def address_rule(folder, names, uid):
    """Owner-dictated form of address for this person: by uid first, then by any known chat name."""
    try:
        with open(os.path.join(folder, ADDRESS_FILE), encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip() and not ln.startswith("#")]
    except OSError:
        return None
    if not lines:
        return None
    head = lines[0].split("\t")
    rows = [dict(zip(head, ln.split("\t"))) for ln in lines[1:]]
    rows.reverse()  # append-only file: the lowest line for a person wins
    if uid:
        for r in rows:
            if r.get("uid") == uid:
                return r
    wanted = {norm(n) for n in names if n}
    for r in rows:
        if norm(r.get("ten_zalo")) in wanted:
            return r
    return None


def print_address(rule):
    if rule and rule.get("goi"):
        own = rule.get("tu_xung")
        ourselves = f"call ourselves «{own}»" if own else "avoid calling ourselves anything"
        print(f"ADDRESS (owner's rule, wins over the history): call them «{rule['goi']}» · {ourselves}"
              f" · source: {rule.get('nguon') or '?'}")
    else:
        print("ADDRESS: no owner rule on file. Follow how the OWNER addressed them in the history; "
              "a message the AI wrote is not a precedent. No precedent -> ask the owner before sending.")


def main():
    for out in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8")
    saver = load_saver()
    slugify = getattr(saver, "slugify", fallback_slugify)
    default_store = getattr(saver, "DEFAULT_DIR",
                            os.path.join("du-lieu-rieng", "zalo", "lich-su-chat"))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ten", default="", help="chat name exactly as Zalo shows it")
    ap.add_argument("--uid", default="", help="Zalo uid, when known")
    ap.add_argument("--so-tin", type=int, default=30, help="how many last messages to print (default 30)")
    ap.add_argument("--tat-ca", action="store_true", help="print every stored message")
    ap.add_argument("--kho", default=default_store, help="history store folder")
    a = ap.parse_args()
    name = (a.ten or "").strip()
    if not name and not a.uid:
        print("ERROR: give --ten (chat name) or --uid", file=sys.stderr)
        return 2
    if not os.path.isdir(a.kho):
        print(f"NOT IN STORE: nothing saved yet in {a.kho} -> chat as new (still read the open chat on screen before writing).")
        return 3

    uid = a.uid.strip()
    dec = getattr(saver, "dec_id", None)
    if dec and uid:
        uid = dec(uid)  # the reader prints ids as ~base36 (g~... for groups) so the tool output keeps them whole
    path, data, many = find_history(a.kho, name, uid, slugify)
    if many:
        enc = getattr(saver, "enc_id", lambda x: x)
        print(f"AMBIGUOUS: {len(many)} saved chats carry this name (two groups with one name?). "
              "Run again with --uid <id>; the id of the open chat is __zalo.encId(__zalo.openId()).")
        for p, d in many:
            kind = "group" if d.get("nhom") or str(d.get("uid", "")).startswith("g") else "chat"
            msgs = d.get("tin", [])
            last = (msgs[-1].get("ts", "?") if msgs else "?")[:16]
            print(f"  {kind} · id {enc(d.get('uid', '')) or '(none)'} · {len(msgs)} messages · last {last} UTC")
        return 2
    folder = os.path.dirname(os.path.abspath(a.kho))
    logs = care_logs(folder, name)
    known = data or {}
    print_address(address_rule(folder, [name, known.get("hoi_thoai", "")] + list(known.get("ten_da_dung", [])),
                               known.get("uid") or uid))
    if not path:
        print(f"NOT IN STORE: no saved history for this chat in {a.kho} -> chat as new "
              "(still read the open chat on screen before writing).")
        if logs:
            print("care logs that mention this name: " + ", ".join(logs))
        return 3

    msgs = data.get("tin", [])
    print(f"STORE: {os.path.basename(path)} · {len(msgs)} messages · saved up to {data.get('cap_nhat_luc', '?')}")
    if data.get("ten_da_dung"):
        print("names used: " + " | ".join(data["ten_da_dung"]))
    if msgs:
        last = msgs[-1]
        who = "us (our side)" if last.get("ben") in ("chu", "anh") else "them (customer side)"
        print(f"first {msgs[0].get('ts', '?')[:16]} UTC · last {last.get('ts', '?')[:16]} UTC, from {who}")
    print("care logs: " + (", ".join(logs) if logs else "none found"))
    shown = msgs if a.tat_ca else msgs[-max(a.so_tin, 0):] if a.so_tin > 0 else []
    if shown:
        print(f"--- last {len(shown)} of {len(msgs)} messages (UTC; London = UTC in winter, Vietnam = UTC+7) ---")
    for m in shown:
        side = "US" if m.get("ben") in ("chu", "anh") else "THEM"
        sender = m.get("nguoi_gui") or ""
        if side == "THEM" and sender:
            side = f"THEM({sender})"
        kind = "" if m.get("loai") in ("", "text", None) else f"[{m.get('loai')}] "
        reply = f" (reply to {m['tra_loi']})" if m.get("tra_loi") else ""
        text = (m.get("noi_dung") or "").replace("\n", " / ")
        print(f"{(m.get('ts') or '?')[:16].replace('T', ' ')} | {side} | {kind}{text}{reply}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
