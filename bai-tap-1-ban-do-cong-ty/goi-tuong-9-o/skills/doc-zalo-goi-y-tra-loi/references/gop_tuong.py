#!/usr/bin/env python3
"""Merge the customer walls into one data file for sinh-tuong.py.

Usage: python3 gop_tuong.py <out.json> <today YYYY-MM-DD> <wall1.json> <wall2.json> ...
Cards keep their own code (ma). A card whose last_validated is more than 90 days before
<today> becomes tang "bui" (grey: not re-checked recently); its original tang is kept in tang_goc.
"""
import json, sys, datetime
out, today, srcs = sys.argv[1], sys.argv[2], sys.argv[3:]
t0 = datetime.date.fromisoformat(today)
cut = t0 - datetime.timedelta(days=90)
the, seen, nguon, co_mau = [], set(), [], 0
for s in srcs:
    d = json.load(open(s, encoding="utf-8"))
    nguon.append(f"{s.split('/')[-1]} ({len(d['the'])} thẻ, chạy {d.get('ngay_chay','')})")
    co_mau += d.get("co_mau_nguoi") or 0
    for c in d["the"]:
        if c["ma"] in seen:
            raise SystemExit(f"trùng mã thẻ {c['ma']} giữa hai tường, dừng")
        seen.add(c["ma"])
        c = dict(c)
        lv = c.get("last_validated") or ""
        if lv and datetime.date.fromisoformat(lv[:10]) < cut and c.get("tang") != "bui":
            c["tang_goc"] = c.get("tang")
            c["tang"] = "bui"
            c["ly_do_tang"] = f"quét lần cuối {lv[:10]}, quá 90 ngày (trước {cut}) nên tô xám, có thể không còn đúng hiện tại · tầng gốc: {c['tang_goc']}"
        the.append(c)
bui = sum(1 for c in the if c.get("tang") == "bui")
gop = {"lan_chay": 1, "ngay_chay": today, "tong_the": len(the), "the_moi_lan_nay": 0,
       "phan_khuc": "Tường khách hàng gộp nhiều nguồn (Zalo và các nguồn hội thoại khác)",
       "co_mau_nguoi": co_mau,
       "canh_bao": f"Gộp {len(srcs)} tường. {bui} thẻ quét lần cuối trước {cut} (quá 90 ngày) đã tô xám.",
       "ty_le_tu_noi_dung_minh": "", "viec_di_kiem": [], "nguon_me_2": nguon, "the": the}
json.dump(gop, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"gộp {len(the)} thẻ · xám {bui} · mốc 90 ngày {cut} · {out}")
