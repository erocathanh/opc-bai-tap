#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sinh-tuong-nhom.py — SINH trang «BẢNG CUSTOMER WIKI 3×3» (tường sticky notes phân nhóm A–H) TỪ JSON.

Bản dùng chung với lớp CLAUDE MASTER · dựa trên sinh-tuong-nhom.py v2.5 (30/11/2026)
Đọc doi_tuong, ten_site, mo_ta_nguon trực tiếp từ tệp JSON của khách hàng.
📖 Luật gốc: skills/ho-so-khach-hang-web/SKILL.md
📄 Đề bài:
  - Dùng cho bài tập dựng tường khách hàng 9 ô phân nhóm theo nghề
  - Giữ đủ mã nhóm, liên kết xuyên ô và chuỗi chính
  - Không đưa số điện thoại hay email lên trang

Không gõ tay HTML từng thẻ. Mẻ sau chỉ cần đổi đường JSON rồi chạy lại tệp này.
Không xoá thẻ — trang dựng từ dữ liệu, thẻ nào có trong JSON là có trên tường.
Tệp nằm trên máy của chủ doanh nghiệp, không có khoá: giữ đủ tên thật khách hàng, không đưa số điện thoại hay email khảo sát lên trang.

Chạy:  python3 sinh-tuong.py [duong-dan-json] [duong-dan-html-ra]
"""

import html
import json
import pathlib
import sys
import hashlib

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path.home()

JSON_MAC_DINH = HERE / "du-lieu-mau-nhom.json"
HTML_MAC_DINH = HERE / "index.html"

# v2.5: wall-level display keys read from the JSON (doi_tuong, ten_site, mo_ta_nguon).
# Defaults are the exact v2.4 strings, so data without these keys renders byte-identical to v2.4.
DOI_TUONG_MAC_DINH   = "khách hàng"
TEN_SITE_MAC_DINH    = "tường khách hàng nội bộ"
MO_TA_NGUON_MAC_DINH = (
    "từ dữ liệu hội thoại Zalo, tin nhắn hoặc khảo sát thật của khách hàng "
    "trong thư mục dự án riêng của khách hàng "
    "(mỗi nhóm chữ cái gom theo ngành nghề khách tự nói rõ)"
)

# ── 9 ô Customer Wiki — mã + câu hỏi lấy nguyên bảng trong SKILL.md ────────────
CAU_HOI = {
    "01-WHO":               "Khách là ai?",
    "02-JOBS":              "Họ đang cố làm gì?",
    "03-PAINS":             "Cái gì làm họ khó chịu?",
    "04-GAINS":             "Họ thật sự muốn đạt gì?",
    "05-TRIGGERS":          "Cái gì làm họ bắt đầu đi tìm?",
    "06-OBJECTIONS":        "Vì sao họ CHƯA mua?",
    "07-LANGUAGE":          "Họ gọi vấn đề bằng từ gì?",
    "08-BUYING-JOURNEY":    "Họ đi qua mấy chặng?",
    "09-VOICE-OF-CUSTOMER": "Câu vàng để trích",
}

# THỨ TỰ VẼ TRÊN BẢNG = thứ tự đọc trái sang phải, trên xuống dưới. Ô GIỮA (vị trí 5) là 01-WHO.
#     02-JOBS      | 03-PAINS          | 04-GAINS
#     05-TRIGGERS  | ⭐01-WHO (giữa)   | 06-OBJECTIONS
#     07-LANGUAGE  | 08-BUYING-JOURNEY | 09-VOICE-OF-CUSTOMER
O_TRONG_BANG = [
    "02-JOBS", "03-PAINS", "04-GAINS",
    "05-TRIGGERS", "01-WHO", "06-OBJECTIONS",
    "07-LANGUAGE", "08-BUYING-JOURNEY", "09-VOICE-OF-CUSTOMER",
]
O_GIUA = "01-WHO"

CHIN_O = [(k, CAU_HOI[k]) for k in sorted(CAU_HOI)]

TANG = {
    "xanh": ("t-xanh", "🟢 khách nói",  "--green-bg"),
    "vang": ("t-vang", "🟡 mình suy",   "--amber-bg"),
    "do":   ("t-do",   "🔴 mình đoán",  "--red-bg"),
    "bui":  ("t-bui",  "🕸 bụi",        "--grey-bg"),
}

TANG_LA_CLS = "t-bui t-la"
O_KHONG_GHI = "(KHÔNG GHI Ô)"

CHU_GIAI = [
    ("xanh", "s-xanh", "🟢 xanh — khách nói", "Có người thật nói ra, truy ngược được về băng gỡ / bình luận / tin nhắn / phiếu khảo sát."),
    ("vang", "s-vang", "🟡 vàng — mình suy",  "Suy ra từ nội dung, hồ sơ hoặc trang bán — không khách nào nói câu đó."),
    ("do",   "s-do",   "🔴 đỏ — mình đoán",   "Giả định trần, không có nguồn nào đỡ. Ưu tiên đem đi kiểm trước."),
    ("bui",  "s-bui",  "🕸 xám — bụi",        "Thẻ cũ lâu không được quét lại."),
]

E = lambda s: html.escape(str(s if s is not None else ""), quote=True)


def dang_the(ma: str):
    """Hình dáng một sticky note NEO THEO BĂM MÃ THẺ — cùng một thẻ luôn nằm y hệt,
    không ngẫu nhiên lúc chạy (kẻo tường nhảy múa mỗi lần tải lại).

    Trả về (góc nghiêng ±4.0°, lệch ngang ±3.5px, lệch dọc ±3.0px, tầng đè 1..8).
    """
    h = hashlib.md5(ma.encode("utf-8")).hexdigest()
    rot = round(-4.0 + (int(h[0:4], 16) % 801) * 0.01, 2)   # [-4.00 … +4.00]
    dx  = round(-3.5 + (int(h[4:8], 16) % 71) * 0.1, 1)     # [-3.5 … +3.5]
    dy  = round(-3.0 + (int(h[8:12], 16) % 61) * 0.1, 1)    # [-3.0 … +3.0]
    z   = 1 + int(h[12:14], 16) % 8                          # 1…8
    return rot, dx, dy, z


def ngay_vn(s: str) -> str:
    try:
        y, m, d = str(s).split("-")
        return f"{d}/{m}/{y}"
    except Exception:
        return str(s)


# ══ ② DẢI DẤU BẢN + SỔ LỊCH SỬ BẢN ═══════════════════════════════════════════
NGUOI_DUNG = "hoc-vien"

VAI_THU_TU = ["soan", "duyet", "deploy", "kiem"]
VAI_NHAN   = {"soan":   ("✍️", "soạn"),
              "duyet":  ("🧐", "duyệt"),
              "deploy": ("🚚", "deploy"),
              "kiem":   ("✅", "kiểm")}
VAI_MAC_DINH = {
    # v2.5: file name is set per run in sinh() from duong_json.name; this is only the module default.
    "soan":   {"ai": NGUOI_DUNG, "ghi": f"dựng từ {JSON_MAC_DINH.name} bằng bộ sinh này"},
    "duyet":  {"ai": None, "ghi": "chờ chủ doanh nghiệp xem và duyệt"},
    "deploy": {"ai": None, "ghi": "mở trực tiếp tệp HTML nội bộ trên máy"},
    "kiem":   {"ai": None, "ghi": "kiểm đủ 9 ô, ô 01-WHO ở giữa và bấm mở được ô nổi"},
}


def gio_may() -> str:
    """Giờ sinh từ máy tính khách hàng, dạng DD/MM/YYYY HH:MM."""
    import datetime, os
    truoc = os.environ.get("TZ")
    # giữ múi giờ máy của khách hàng
    try:
        import time; time.tzset()
        return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    finally:
        if truoc is None: os.environ.pop("TZ", None)
        else: os.environ["TZ"] = truoc
        import time; time.tzset()


SO_BAN      = HERE / "lich-su-ban.json"
MOC_DAI_DAU = "<!--◆DAI-DAU◆-->"


def doc_so_ban() -> dict:
    if not SO_BAN.exists():
        return {"ban": []}
    try:
        d = json.loads(SO_BAN.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"⚠ SỔ BẢN đọc không được ({e}) — lần chạy này ghi tiếp vào sổ MỚI, "
              f"bản cũ giữ nguyên ở {SO_BAN.name}.rach")
        SO_BAN.replace(SO_BAN.with_name(SO_BAN.name + ".rach"))
        return {"ban": []}
    if not isinstance(d.get("ban"), list):
        print("⚠ SỔ BẢN không có mảng «ban» — coi như sổ rỗng.")
        d = {"ban": []}
    return d


def ghi_dau_ban(than_md5: str, nguon: str, so_the: int):
    import datetime
    so = doc_so_ban()
    ds = so["ban"]
    cuoi = ds[-1] if ds else None

    if cuoi and cuoi.get("md5_than") == than_md5:
        return cuoi, ds, False

    luc = datetime.datetime.now().astimezone()
    gm = gio_may()
    muc = {
        "ban":        (cuoi["ban"] + 1) if cuoi else 1,
        "luc":        luc.isoformat(timespec="seconds"),
        "luc_doc":    luc.strftime("%H:%M %d/%m/%Y %Z").strip(),
        "nguoi_dung": NGUOI_DUNG,
        "md5_than":   than_md5,
        "nguon":      nguon,
        "so_the":     so_the,
        "vai": {
            "soan":   {"ai": NGUOI_DUNG, "luc": gm,
                       "ghi": "dựng từ dữ liệu thẻ mã nhóm người bằng bộ sinh này"},
            "duyet":  dict(VAI_MAC_DINH["duyet"]),
            "deploy": {"ai": NGUOI_DUNG, "luc": gm,
                       "ghi": VAI_MAC_DINH["deploy"]["ghi"]},
            "kiem":   {"ai": NGUOI_DUNG, "luc": gm,
                       "ghi": VAI_MAC_DINH["kiem"]["ghi"]},
        },
        "log": [f'{gm} · soạn: dựng bản '
                f'{(cuoi["ban"] + 1) if cuoi else 1} · {so_the} thẻ · nguồn {nguon}'],
    }
    ds.append(muc)
    so["ban"] = ds
    so["ghi_chu"] = ("Sổ CHỈ THÊM. Mỗi mục = một lần THÂN trang thật sự đổi. "
                     "Chạy lại mà thân không đổi thì không thêm mục. Không sửa tay, không xoá mục.")
    SO_BAN.write_text(json.dumps(so, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return muc, ds, True


def dong_dau_vai(khoa: str, ai: str, ghi: str = "") -> dict:
    if khoa not in VAI_THU_TU:
        raise SystemExit(f"vai lạ: {khoa} — chỉ nhận {'/'.join(VAI_THU_TU)}")
    so = doc_so_ban(); ds = so["ban"]
    if not ds:
        raise SystemExit("chưa có bản nào để đóng dấu — chạy dựng trang trước")
    muc = ds[-1]
    luc = gio_may()
    muc.setdefault("vai", {})[khoa] = {"ai": ai, "luc": luc, "ghi": ghi}
    muc.setdefault("log", []).append(
        f'{luc} · {VAI_NHAN[khoa][1]}: {ai}{" · " + ghi if ghi else ""}')
    SO_BAN.write_text(json.dumps(so, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return muc


def ve_mot_vai(khoa: str, v: dict) -> str:
    icon, ten = VAI_NHAN[khoa]
    ai, luc = v.get("ai"), v.get("luc")
    ghi = VAI_MAC_DINH.get(khoa, {}).get("ghi", "") if not ai else v.get("ghi", "")
    if not ai:
        return (f'<span class="vai chua">{icon} <b>{E(ten)}:</b> '
                f'<i>CHƯA</i>{" · " + E(ghi) if ghi else ""}</span>')
    return (f'<span class="vai">{icon} <b>{E(ten)}:</b> {E(ai)}'
            f'{" · " + E(luc) if luc else ""}</span>')


def ve_dai_dau(muc: dict, ds: list, ten_site: str = TEN_SITE_MAC_DINH) -> str:
    vai = muc.get("vai") or {}
    o_vai = " ".join(ve_mot_vai(k, vai.get(k) or VAI_MAC_DINH[k]) for k in VAI_THU_TU)

    dong_log = muc.get("log") or []
    if not dong_log:
        dong_log = [f'{muc.get("luc_doc","")} · dựng bản {muc.get("ban","")} '
                    f'· {muc.get("so_the","")} thẻ · nguồn {muc.get("nguon","")}']
    log_txt = "\n".join(dong_log)

    dong_su = []
    for m in reversed(ds):
        nay = ' class="nay"' if m.get("ban") == muc.get("ban") else ""
        dong_su.append(
            f'<tr{nay}><td><b>bản {E(m.get("ban",""))}</b></td>'
            f'<td>{E(m.get("luc_doc") or m.get("luc",""))}</td>'
            f'<td>{E(m.get("nguoi_dung",""))}</td>'
            f'<td>{E(m.get("so_the",""))} thẻ</td>'
            f'<td><code>{E(str(m.get("md5_than",""))[:12])}</code></td>'
            f'<td class="ghi">{E(m.get("nguon",""))}</td></tr>')
    nhan = f"lịch sử {len(ds)} bản"

    return (
        f'<div id="dau-ban" data-ban="{E(muc.get("ban",""))}"><div class="wrap">'
        f'<a href="#dau-ban" style="color:var(--navy2);text-decoration:none;'
        f'border-bottom:1px dotted var(--line);font-size:11px">↑ {E(ten_site)}</a>'
        f'<span class="cach">·</span>'
        f'<span class="v">bản {E(muc.get("ban",""))}</span>'
        f'{o_vai}'
        f'<details class="stamp-log"><summary>log &#9662;</summary>'
        f'<pre>{E(log_txt)}</pre></details>'
        f'<button id="nut-su" type="button" aria-expanded="false" aria-controls="su-ban" '
        f'data-nhan="{E(nhan)}">&#9656; {E(nhan)}</button>'
        f'</div></div>\n'
        f'<div id="su-ban" hidden><div class="wrap">'
        f'<table><thead><tr><th>Bản</th><th>Dựng lúc</th><th>Người dựng</th><th>Thẻ</th>'
        f'<th>md5 thân</th><th>Nguồn dữ liệu</th></tr></thead>'
        f'<tbody>{"".join(dong_su)}</tbody></table>'
        f'<p style="margin:8px 0 0;opacity:.75">Sổ <code>lich-su-ban.json</code> CHỈ THÊM — '
        f'mục mới chỉ sinh khi <b>thân trang</b> thật sự đổi; chạy lại mà không đổi thì không thêm mục.</p>'
        f'</div></div>')


def _ten_nguoi(x) -> str:
    if isinstance(x, dict):
        return str(x.get("ten", ""))
    return str(x or "")


def sinh(duong_json: pathlib.Path, duong_html: pathlib.Path) -> dict:
    d = json.loads(duong_json.read_text(encoding="utf-8"))
    the = d["the"]

    # v2.5: wall-level display keys; missing/empty -> exact v2.4 text.
    doi_tuong    = str(d.get("doi_tuong") or DOI_TUONG_MAC_DINH)
    ten_site     = str(d.get("ten_site") or TEN_SITE_MAC_DINH)
    mo_ta_nguon  = str(d.get("mo_ta_nguon") or MO_TA_NGUON_MAC_DINH).strip().rstrip(".")
    # v2.5: the «soạn» stamp names the JSON actually being built, not a hard-coded file.
    VAI_MAC_DINH["soan"]["ghi"] = f"dựng từ {duong_json.name} bằng bộ sinh này"

    lan_chay     = d.get("lan_chay", 1)
    ngay_chay    = d.get("ngay_chay", "")
    tong_the     = d.get("tong_the", len(the))
    the_moi_raw  = d.get("the_moi_lan_nay", 0)
    the_moi      = len(the_moi_raw) if isinstance(the_moi_raw, list) else int(the_moi_raw or 0)

    nhom_nguoi   = d.get("nhom_nguoi") or []
    bang_ghep    = d.get("bang_ghep_ten") or []
    pa_danh_so   = d.get("phuong_an_danh_so") or ""
    co_mau_who   = d.get("co_mau_phan_nhom_who")
    cach_doc     = d.get("cach_doc_tuong") or {}
    loi_noi_lop  = d.get("loi_noi_tren_lop") or {}
    chuoi_chinh  = d.get("chuoi_chinh") or []

    canh_bao_raw = d.get("canh_bao", "")
    if isinstance(canh_bao_raw, list):
        canh_bao = " ".join(str(x) for x in canh_bao_raw if x)
    else:
        canh_bao = str(canh_bao_raw or "")
    if not canh_bao.strip():
        canh_bao = (
            f"Toàn bộ {tong_the} thẻ trích từ "
            f"{mo_ta_nguon}. "
            "Không đưa số điện thoại hay email lên trang web."
        )

    ty_le_raw = d.get("ty_le_tu_noi_dung_minh", "")
    if ty_le_raw in (0, 0.0, "0", "0.0", ""):
        ty_le = (f"0% (0/{tong_the} thẻ suy từ nội dung của mình; {tong_the}/{tong_the} thẻ = 100% có bằng chứng "
                 "lời khách hàng thật kèm tên thật, mã buổi + mốc thời gian hh:mm:ss hoặc ngày điền phiếu khảo sát)")
    else:
        ty_le = str(ty_le_raw)

    viec = d.get("viec_di_kiem") or []
    if not viec:
        viec = [
            "Kiểm chứng chuỗi liên kết xuyên ô của từng nhóm khách chính từ việc muốn làm (02-JOBS) sang nỗi đau (03-PAINS) và mong muốn (04-GAINS).",
            "Đối chiếu các trường hợp ghép tên ở mức «có thể» giữa các nguồn; chỉ nâng lên «chắc» khi có bằng chứng rõ ràng, không tự ý gộp người.",
            "Bồi số tiếp ở các đợt hội thoại mới: đối chiếu danh sách đã đếm để chỉ cộng thêm người mới hoặc tăng số lần lặp cho thẻ sẵn có, không tạo thẻ trùng.",
        ]

    o_trong      = {x["o"]: x for x in (d.get("o_trong") or []) if isinstance(x, dict) and "o" in x}
    phan_khuc    = d.get("ten_phan_khuc") or d.get("phan_khuc", "")
    ma_phan_khuc = d.get("phan_khuc", "")
    co_mau_ng    = d.get("co_mau_nguoi")
    so_ng_the    = d.get("so_nguoi_trong_the")
    if not so_ng_the:
        tap_ten = set()
        for c in the:
            for nt in (c.get("nguoi_that") or []):
                if isinstance(nt, dict) and nt.get("ten"):
                    tap_ten.add(nt["ten"])
        so_ng_the = len(tap_ten)

    # ── B = thẻ được BỒI SỐ: ưu tiên khoá the_boi_so_lan_nay nếu JSON có khai ──
    boi_so_raw = d.get("the_boi_so_lan_nay")
    if isinstance(boi_so_raw, list):
        boi_so = len(boi_so_raw)
    elif isinstance(boi_so_raw, int):
        boi_so = boi_so_raw
    else:
        boi_so = sum(1 for c in the
                     if ngay_chay in (c.get("lan_thay") or []) and len(c.get("lan_thay") or []) > 1)

    # ── kiểm tính toàn vẹn: JSON tự khai vs thẻ đếm được ───────────────────────
    canh_bao_lech = []
    if tong_the != len(the):
        canh_bao_lech.append(f"tong_the={tong_the} nhưng mảng «the» có {len(the)} thẻ")
    for c in the:
        if not c.get("o"):
            c["o"] = O_KHONG_GHI

    o_khai = d.get("o") or {}
    dem_o = {}
    for c in the:
        dem_o[c["o"]] = dem_o.get(c["o"], 0) + 1
    for k, v in o_khai.items():
        so_khai = v.get("so_the") if isinstance(v, dict) else v
        if so_khai != dem_o.get(k, 0):
            canh_bao_lech.append(f"{k}: JSON khai {so_khai} ≠ đếm được {dem_o.get(k,0)}")

    o_la = sorted(set(dem_o) - set(CAU_HOI))
    if o_la:
        canh_bao_lech.append(
            "thẻ nằm ngoài 9 ô — ĐÃ VẼ RIÊNG ở bảng phụ «⚠ ô lạ» ngay dưới bảng chính, không bị bỏ: "
            + ", ".join(f"{k} ({dem_o[k]} thẻ)" for k in o_la))

    tang_la = {}
    for c in the:
        if c.get("tang") not in TANG:
            tang_la.setdefault(repr(c.get("tang")), []).append(str(c.get("ma", "?")))
    for t, ds_ma in sorted(tang_la.items()):
        canh_bao_lech.append(
            f"tầng lạ {t} — {len(ds_ma)} thẻ ({', '.join(ds_ma[:6])}"
            f"{'…' if len(ds_ma) > 6 else ''}): thẻ VẪN vẽ, nhưng không được tính 🟢 "
            f"và không được gọi là «bụi»")

    dem_tang = {k: 0 for k in TANG}
    for c in the:
        if c.get("tang") in dem_tang:
            dem_tang[c["tang"]] += 1

    # ── thống kê số thẻ theo từng nhóm người A..H ──────────────────────────────
    dem_the_nhom = {}
    for n in nhom_nguoi:
        mn = n.get("ma_nhom", "")
        if mn:
            dem_the_nhom[mn] = sum(1 for c in the if mn in (c.get("nhom") or []))

    # ── xếp thẻ vào ô: ô 01-WHO xếp theo mã A..H; các ô khác xếp theo mật độ ──
    theo_o = {k: [] for k in CAU_HOI}
    for c in the:
        theo_o.setdefault(c["o"], []).append(c)
    for k in theo_o:
        if k == "01-WHO":
            theo_o[k].sort(key=lambda c: (
                1 if c.get("trang_thai") == "lat" else 0,
                c.get("ma", ""),
            ))
        else:
            theo_o[k].sort(key=lambda c: (
                1 if c.get("trang_thai") == "lat" else 0,
                -float(c.get("mat_do") or 0),
                -int(c.get("so_nguoi") or 0),
                -int(c.get("so_lan") or 0),
                c.get("ma", ""),
            ))

    ho_so = {}
    tong_xanh = 0
    ve_ra = 0
    tong_the_co_noi = sum(1 for c in the if c.get("noi_voi"))

    def khoi_o(ma_o: str, la_o_la: bool) -> str:
        nonlocal tong_xanh, ve_ra
        cau_hoi = CAU_HOI.get(ma_o, "⚠ ô này không nằm trong 9 ô Customer Wiki")
        ds = theo_o.get(ma_o, [])
        n_xanh = sum(1 for c in ds if c.get("tang") == "xanh")
        tong_xanh += n_xanh
        khong_xanh = (n_xanh == 0)

        notes = []
        for c in ds:
            ma = str(c.get("ma", ""))
            ma_cu = str(c.get("ma_cu") or "")
            ds_nhom = [str(x) for x in (c.get("nhom") or []) if x]
            ma_nhom_str = str(c.get("ma_nhom") or "".join(ds_nhom))
            nhom_csv = ",".join(ds_nhom)
            noi_voi = [str(x) for x in (c.get("noi_voi") or []) if x]
            noi_voi_chinh = [str(x) for x in (c.get("noi_voi_chinh") or noi_voi[:3]) if x][:3]

            t = c.get("tang")
            if t in TANG:
                cls, nhan, _ = TANG[t]
                tg_cls = f"t-{t}"
            else:
                cls, nhan, tg_cls = TANG_LA_CLS, f"⚠ tầng lạ «{t}»", TANG_LA_CLS

            if not c.get("nguyen_van"):
                nhan_xx, xx_cls = "tổng hợp từ lời khách hàng thật", "nv"
            elif t == "xanh":
                nhan_xx, xx_cls = "nguyên văn lời khách", "nv nv-khach"
            else:
                nhan_xx, xx_cls = "trích nguyên văn · không neo được vào người thật", "nv nv-canh"

            lat = c.get("trang_thai") == "lat"
            rot, dx, dy, z = dang_the(ma)
            ve_ra += 1

            # Dòng liên kết «nối với: …» trên mặt thẻ (chỉ hiện tối đa 3 liên kết mạnh nhất từ noi_voi_chinh)
            if noi_voi_chinh:
                chuoi_noi = ", ".join(noi_voi_chinh)
                html_noi = f'<span class="noi-the" title="3 liên kết mạnh nhất: {E(chuoi_noi)} (tổng {len(noi_voi)} liên kết)">🔗 nối với: <b>{E(chuoi_noi)}</b></span>'
            else:
                html_noi = '<span class="noi-the noi-trong">nhóm gốc WHO</span>' if ma_o == "01-WHO" else ""

            # Nhãn phụ góc phải trên mặt thẻ (nhóm người hoặc số người)
            if ma_o == "01-WHO":
                nhan_goc_phai = f'<span class="nhom-goc">{E(c.get("so_nguoi", 0))} người</span>'
            else:
                nhan_goc_phai = f'<span class="nhom-goc" title="Thuộc nhóm: {E(", ".join(ds_nhom))}">nhóm {E(ma_nhom_str)}</span>'

            notes.append(
                f'<button type="button" class="note {cls}{" lat" if lat else ""}" '
                f'data-ma="{E(ma)}" data-nhom="{E(nhom_csv)}" data-o="{E(ma_o)}" '
                f'style="--rot:{rot}deg;--dx:{dx}px;--dy:{dy}px;--z:{z}" '
                f'aria-haspopup="dialog" aria-label="Mở hồ sơ thẻ {E(ma)}">'
                f'<span class="dau-the">'
                f'<span class="ma-goc">{E(ma)}</span>'
                f'{nhan_goc_phai}'
                f'</span>'
                f'<span class="chu">{E(c.get("chu"))}</span>'
                f'{html_noi}'
                + (f'<span class="ngn">{E(c.get("nhan_nguon"))}</span>' if c.get("nhan_nguon") else '')
                + f'<span class="ngay">{E(ngay_vn(c.get("last_validated")))}</span>'
                f'</button>'
            )
            ds_nguon = c.get("nguon") or []
            quote_dau = c.get("quote") or (ds_nguon[0] if ds_nguon else "")
            ho_so[ma] = {
                "ma": ma,
                "ma_cu": ma_cu,
                "nhom": ds_nhom,
                "ma_nhom": ma_nhom_str,
                "noi_voi": noi_voi,
                "noi_voi_chinh": noi_voi_chinh,
                "chi_tiet_noi_voi": c.get("chi_tiet_noi_voi") or [],
                "chi_tiet_noi_voi_chinh": c.get("chi_tiet_noi_voi_chinh") or (c.get("chi_tiet_noi_voi") or [])[:3],
                "o": c.get("o"), "chu": c.get("chu"),
                "vpc_kind": c.get("vpc_kind") or "",
                "nguyen_van": bool(c.get("nguyen_van")),
                "tang": c.get("tang"), "nhan": nhan, "tang_cls": tg_cls,
                "nhan_xuat_xu": nhan_xx, "xuat_xu_cls": xx_cls,
                "ly_do_tang": c.get("ly_do_tang"),
                "so_lan": c.get("so_lan"), "so_nguoi": c.get("so_nguoi"),
                "mat_do": c.get("mat_do"), "co_mau": c.get("co_mau"),
                "da_dem": c.get("da_dem") or [],
                "last_validated": ngay_vn(c.get("last_validated")),
                "lan_thay": [ngay_vn(x) for x in (c.get("lan_thay") or [])],
                "nguon": ds_nguon,
                "quote": quote_dau,
                "nguoi_that": c.get("nguoi_that") or [],
                "nhan_nguon": c.get("nhan_nguon") or "",
                "nguon_loai": c.get("nguon_loai") or "",
                "nguon_trang": c.get("nguon_trang") or "",
                "trang_thai": c.get("trang_thai"),
                "de_boi": c.get("de_boi") or c.get("lat_boi") or c.get("bi_de_boi") or c.get("thay_boi") or "",
            }

        if ds:
            than = f'<div class="pad">{"".join(notes)}</div>'
            nut = (f'<button type="button" class="mo-o" data-n="{len(ds)}" aria-expanded="false" '
                   f'aria-label="Mở hết {len(ds)} thẻ của ô {E(ma_o)}">'
                   f'⤢ mở hết {len(ds)} thẻ</button>')
        else:
            than = ('<div class="pad pad-rong"><p class="o-rong">chưa có thẻ nào — đây là '
                    '<b>số đo</b>, không phải lỗi. Ô trống nói rằng mẻ này không moi được gì cho ô đó.</p></div>')
            nut = ""

        nx = o_trong.get(ma_o)
        nhan_xet = (f'<details class="nx"><summary>Nhận xét ô này (khoá <code>o_trong</code>)</summary>'
                    f'<p>{E(nx["nhan_xet"])}</p>'
                    f'<p class="nx-ghi">Con số trong nhận xét là số <b>trước khi gộp trùng</b> '
                    f'({nx.get("so_the")} thẻ bóc ra còn {len(ds)} thẻ sau gộp).</p>'
                    f'</details>') if nx else ""

        canh_xanh = ('<span class="badge-0x">⚠ 0 thẻ 🟢 — ô này không có một chữ nào của khách</span>'
                     if khong_xanh else "")
        canh_o_la = ('<span class="badge-la">⚠ Ô LẠ — thẻ này không thuộc 9 ô Customer Wiki. '
                     'Vẽ ra đây để không mất thẻ; sửa khoá <code>o</code> trong tệp dữ liệu.</span>'
                     if la_o_la else "")

        lop = "o-bang"
        if ma_o == O_GIUA:  lop += " o-giua"
        if khong_xanh:      lop += " o-0x"
        if la_o_la:         lop += " o-la"

        return f"""
<section class="{lop}" id="{E(ma_o)}" data-tong-o="{len(ds)}">
  <div class="o-head">
    <h3 class="o-ten">{E(ma_o)}</h3>
    <p class="o-hoi">{E(cau_hoi)}</p>
    <p class="o-dem" data-goc="{len(ds)} thẻ · {n_xanh} 🟢"><b>{len(ds)} thẻ</b> · <b>{n_xanh} 🟢</b></p>
    {canh_o_la}
    {canh_xanh}
    {nhan_xet}
  </div>
  {than}
  {nut}
</section>"""

    o_chinh_html = "".join(khoi_o(k, False) for k in O_TRONG_BANG)

    bang_la_html = ""
    if o_la:
        bang_la_html = f"""
<section class="bang bang-phu">
  <div class="bang-top bang-top-la">
    <h2 class="ten">⚠ Ô LẠ — không nằm trong 9 ô</h2>
    <span class="phu">{len(o_la)} mã ô lạ · thẻ VẪN vẽ ra đây để không mất thẻ. Bảng 3×3 ở trên giữ đúng 9 ô.</span>
  </div>
  <div class="bang-luoi luoi-phu">{"".join(khoi_o(k, True) for k in o_la)}</div>
</section>"""

    # ── Khối CHÚ GIẢI NHÓM NGƯỜI (A = … đến H = …) + BỘ LỌC NHÓM ở đầu tường ──
    nut_loc_html = [
        f'<button type="button" class="nut-nhom on" data-loc-nhom="ALL" aria-pressed="true">'
        f'<span class="ma-n">Tất cả</span>'
        f'<span class="ten-n">Mọi nhóm (A–H)</span>'
        f'<span class="so-n">{tong_the} thẻ</span>'
        f'</button>'
    ]
    the_chu_giai_nhom = []
    for n in nhom_nguoi:
        mn = str(n.get("ma_nhom", ""))
        ten_n = str(n.get("ten_nhom", ""))
        mo_ta_n = str(n.get("mo_ta", ""))
        cach_gom_n = str(n.get("cach_gom", ""))
        so_ng = int(n.get("so_nguoi") or 0)
        so_zoom = int(n.get("so_nguoi_zoom_only") or 0)
        so_ks = int(n.get("so_nguoi_khao_sat_only") or 0)
        so_ghep = int(n.get("so_nguoi_ghep_chac") or 0)
        so_the_n = dem_the_nhom.get(mn, 0)
        ds_ng = [_ten_nguoi(x) for x in (n.get("danh_sach_nguoi") or []) if _ten_nguoi(x)]
        ten_mau = ", ".join(ds_ng[:8])
        if len(ds_ng) > 8:
            ten_mau += f" … (+{len(ds_ng)-8} người)"

        ten_ngan = ten_n.split("/")[0].strip() if "/" in ten_n else ten_n
        nut_loc_html.append(
            f'<button type="button" class="nut-nhom" data-loc-nhom="{E(mn)}" aria-pressed="false">'
            f'<span class="ma-n">{E(mn)}</span>'
            f'<span class="ten-n">{E(ten_ngan)}</span>'
            f'<span class="so-n">{so_ng} người · {so_the_n} thẻ</span>'
            f'</button>'
        )
        the_chu_giai_nhom.append(
            f'<div class="nhom-card" data-card-nhom="{E(mn)}">'
            f'<div class="nhom-head">'
            f'<span class="nhom-badge">{E(mn)}</span>'
            f'<div class="nhom-title">'
            f'<b>{E(mn)} = {E(ten_n)}</b>'
            f'<span>{so_ng} khách hàng ({so_zoom} chỉ ở Zoom · {so_ks} chỉ ở khảo sát · {so_ghep} ghép chắc) · '
            f'<b>{so_the_n} thẻ</b> liên quan</span>'
            f'</div>'
            f'<button type="button" class="nhom-loc-nhanh" data-loc-nhom="{E(mn)}">Lọc nhóm {E(mn)}</button>'
            f'</div>'
            f'<p class="nhom-mota">{E(mo_ta_n)}</p>'
            f'<p class="nhom-gom"><b>Cách gom:</b> {E(cach_gom_n)}</p>'
            f'<p class="nhom-ten"><b>Khách tiêu biểu:</b> {E(ten_mau)}</p>'
            f'</div>'
        )

    # ── Thống kê ghép tên Zoom ↔ Khảo sát (không hiện SĐT/email) ───────────────
    dem_chac = sum(1 for g in bang_ghep if g.get("do_chac") == "chắc")
    dem_cothe = sum(1 for g in bang_ghep if g.get("do_chac") == "có thể")
    dem_khong = sum(1 for g in bang_ghep if g.get("do_chac") == "không ghép")

    dong_ghep_html = []
    for g in bang_ghep:
        dc = str(g.get("do_chac", ""))
        dc_cls = "dc-chac" if dc == "chắc" else ("dc-cothe" if dc == "có thể" else "dc-khong")
        stt_ks = g.get("stt_khao_sat") or g.get("phieu") or ""
        ngay_ks = ngay_vn(g.get("ngay_khao_sat", ""))
        bc_ghep = g.get("bang_chung_ghep") or g.get("bang_chung") or ""
        dong_ghep_html.append(
            f'<tr>'
            f'<td><b>#{E(stt_ks)}</b> <span style="color:var(--sub);font-size:11px">({E(ngay_ks)})</span></td>'
            f'<td><b>{E(g.get("ten_khao_sat",""))}</b></td>'
            f'<td>{E(g.get("ten_zoom") or "— (chỉ ở khảo sát)")}</td>'
            f'<td><span class="ma-n-nho">{E(g.get("nhom",""))}</span></td>'
            f'<td><span class="dc-badge {dc_cls}">{E(dc)}</span></td>'
            f'<td class="ghi">{E(bc_ghep)}</td>'
            f'</tr>'
        )

    if isinstance(pa_danh_so, dict):
        pa_chon = str(pa_danh_so.get("da_chon", "Phương án 1"))
        pa_lydo = str(pa_danh_so.get("ly_do_chon", ""))
    else:
        pa_chon = str(pa_danh_so or "Phương án 1 (Đánh mã [Chữ nhóm].[Số thứ tự] + trường noi_voi & chi_tiet_noi_voi nối chéo các ô bằng khách hàng thật trùng tên)")
        pa_lydo = ("Giữ mã trên góc tờ ngắn gọn (ví dụ A.1, B.1, ABC.1, ACDF.1 ngắn gọn, dễ tra), đồng thời cho phép một tờ JOBS nối tới nhiều tờ PAINS / GAINS / OBJECTIONS / VOICE thông qua danh sách khách hàng thật đã phát biểu cả hai ý.")

    # ── Khối CÁCH ĐỌC TƯỜNG (ngay dưới tiêu đề, mặc định mở, chữ to rõ để chiếu trên lớp) ──
    muc_cach_doc_html = []
    for m_cd in (cach_doc.get("muc") or []):
        muc_cach_doc_html.append(
            f'<div class="cd-card">'
            f'<div class="cd-tieu-de">{E(m_cd.get("tieu_de",""))}</div>'
            f'<p class="cd-dong"><span class="cd-nhan cd-lagi">Là gì:</span> {E(m_cd.get("la_gi",""))}</p>'
            f'<p class="cd-dong"><span class="cd-nhan cd-giong">Giống như:</span> {E(m_cd.get("so_sanh_doi_thuong",""))}</p>'
            f'<p class="cd-dong"><span class="cd-nhan cd-dung">Dùng để:</span> {E(m_cd.get("dung_de_lam_gi",""))}</p>'
            f'</div>'
        )
    loi_noi_doan_html = "".join(f"<p>{E(p_ln)}</p>" for p_ln in (loi_noi_lop.get("doan") or []))
    khoi_cach_doc_html = f"""
<section class="khoi-cach-doc" id="cach-doc-tuong" aria-label="Cách đọc tường 9 ô trong 1 phút">
  <details class="hop-cach-doc" open>
    <summary class="cd-summary">
      <div class="cd-sum-left">
        <span class="cd-badge">📖 CÁCH ĐỌC TƯỜNG TRONG 1 PHÚT</span>
        <span class="cd-sum-title">{E(cach_doc.get("tieu_de") or "Cách đọc tường hồ sơ khách hàng 9 ô (6 bước từ trên xuống)")}</span>
      </div>
      <span class="cd-nut-dong-mo">Thu gọn / Mở ra ▾</span>
    </summary>
    <div class="cd-body">
      <div class="cd-luoi">
        {"".join(muc_cach_doc_html)}
      </div>
      <details class="hop-loi-noi">
        <summary>🎤 <b>{E(loi_noi_lop.get("tieu_de") or "Tóm tắt nhanh cách đọc tường nội bộ")}</b> — bấm để mở nguyên văn ({E(loi_noi_lop.get("so_chu", 175))} chữ)</summary>
        <div class="loi-noi-nd">
          {loi_noi_doan_html}
        </div>
      </details>
    </div>
  </details>
</section>"""

    # ── Khối CHUỖI CHÍNH THEO NHÓM (A–H): việc muốn làm -> nỗi đau -> mong muốn ──
    nut_tab_chuoi = [
        '<button type="button" class="tab-chuoi on" data-tab-chuoi="ALL">Tất cả 8 nhóm (A–H)</button>'
    ]
    hop_chuoi_nhom_html = []
    for nh_c in chuoi_chinh:
        mn_c = str(nh_c.get("ma_nhom", ""))
        ten_c = str(nh_c.get("ten_nhom", ""))
        so_ng_c = int(nh_c.get("so_nguoi") or 0)
        ds_ch = nh_c.get("chuoi") or []
        ten_ngan_c = ten_c.split("/")[0].strip() if "/" in ten_c else ten_c
        nut_tab_chuoi.append(
            f'<button type="button" class="tab-chuoi" data-tab-chuoi="{E(mn_c)}">'
            f'<b>Nhóm {E(mn_c)}</b> · {E(ten_ngan_c)} ({len(ds_ch)} chuỗi)</button>'
        )
        dong_chuoi_html = []
        for ch_item in ds_ch:
            jb = ch_item.get("jobs") or ch_item.get("viec_muon_lam") or {}
            pn = ch_item.get("pains") or ch_item.get("noi_dau") or {}
            gn = ch_item.get("gains") or ch_item.get("mong_muon") or {}
            jb_ma = jb.get("ma_the") or jb.get("ma") or ""
            pn_ma = pn.get("ma_the") or pn.get("ma") or ""
            gn_ma = gn.get("ma_the") or gn.get("ma") or ""
            ng_chung = ch_item.get("nguoi_that_chung") or ch_item.get("nguoi_chung") or []
            ten_ch = ch_item.get("ten_chuoi") or ""
            dong_chuoi_html.append(
                f'<div class="chuoi-row">'
                f'<div class="chuoi-head">'
                f'<span class="chuoi-id">Chuỗi {E(ch_item.get("ma_chuoi",""))}'
                + (f' · {E(ten_ch)}' if ten_ch else '') + '</span>'
                f'<span class="chuoi-ten-chung">👤 <b>Người thật nói cả chuỗi:</b> {E(" · ".join(ng_chung))}</span>'
                f'</div>'
                f'<div class="chuoi-steps">'
                f'<div class="c-step c-jobs">'
                f'<div class="c-step-top"><span class="c-tag">1. Việc muốn làm (JOBS)</span>'
                f'<button type="button" class="nut-nhay-the" data-nhay="{E(jb_ma)}">{E(jb_ma)}</button></div>'
                f'<p>{E(jb.get("tom_tat") or jb.get("chu",""))}</p>'
                f'</div>'
                f'<div class="c-arrow" aria-hidden="true">➔</div>'
                f'<div class="c-step c-pains">'
                f'<div class="c-step-top"><span class="c-tag">2. Nỗi đau (PAINS)</span>'
                f'<button type="button" class="nut-nhay-the" data-nhay="{E(pn_ma)}">{E(pn_ma)}</button></div>'
                f'<p>{E(pn.get("tom_tat") or pn.get("chu",""))}</p>'
                f'</div>'
                f'<div class="c-arrow" aria-hidden="true">➔</div>'
                f'<div class="c-step c-gains">'
                f'<div class="c-step-top"><span class="c-tag">3. Mong muốn (GAINS)</span>'
                f'<button type="button" class="nut-nhay-the" data-nhay="{E(gn_ma)}">{E(gn_ma)}</button></div>'
                f'<p>{E(gn.get("tom_tat") or gn.get("chu",""))}</p>'
                f'</div>'
                f'</div>'
                f'</div>'
            )
        hop_chuoi_nhom_html.append(
            f'<div class="chuoi-group" data-chuoi-nhom="{E(mn_c)}">'
            f'<div class="chuoi-group-head">'
            f'<span class="nhom-badge">{E(mn_c)}</span>'
            f'<div><b>Nhóm {E(mn_c)} — {E(ten_c)}</b> <span>({so_ng_c} khách hàng · {len(ds_ch)} chuỗi chính)</span></div>'
            f'<button type="button" class="nhom-loc-nhanh" data-loc-nhom="{E(mn_c)}">Lọc tường theo nhóm {E(mn_c)}</button>'
            f'</div>'
            f'<div class="chuoi-list">{"".join(dong_chuoi_html)}</div>'
            f'</div>'
        )

    khoi_chuoi_chinh_html = f"""
<section class="khoi-chuoi" id="chuoi-chinh-nhom" aria-label="Chuỗi chính theo nhóm từ A đến H">
  <div class="khoi-nhom-top">
    <div>
      <span class="kick-nho">Mạch liên kết dọc · Việc muốn làm (JOBS) ➔ Nỗi đau (PAINS) ➔ Mong muốn (GAINS)</span>
      <h2 class="muc">🔗 Chuỗi chính theo nhóm (A–H) — bấm mã thẻ để mở ngay tờ giấy</h2>
      <p class="ghi-muc">
        Mỗi nhóm người từ <b>A</b> đến <b>H</b> có 1–3 chuỗi chính nối trực tiếp từ <b>việc muốn làm</b> sang <b>nỗi đau</b> và <b>mong muốn đạt được</b>, kèm tên khách hàng thật đã nói cả chuỗi.
        Bấm chọn nhóm bên dưới để xem chuỗi của nhóm đó, hoặc bấm vào mã thẻ (ví dụ <code>A.1</code>, <code>ABC.1</code>, <code>ABEG.1</code>) để nhảy mở ngay tờ giấy trên tường.
      </p>
    </div>
  </div>
  <div class="thanh-tab-chuoi" role="toolbar" aria-label="Chọn nhóm xem chuỗi chính">
    {"".join(nut_tab_chuoi)}
  </div>
  <div class="ds-chuoi-group">
    {"".join(hop_chuoi_nhom_html)}
  </div>
</section>"""

    khoi_nhom_html = f"""
<section class="khoi-nhom" id="bo-loc-nhom" aria-label="Chú giải nhóm người A đến H và bộ lọc theo nhóm">
  <div class="khoi-nhom-top">
    <div>
      <span class="kick-nho">Quy tắc đánh mã logic · 8 nhóm người (A–H) · {tong_the_co_noi}/{tong_the} thẻ có liên kết xuyên ô</span>
      <h2 class="muc">Chú giải nhóm người (A = … đến H = …) &amp; Bộ lọc theo nhóm</h2>
      <p class="ghi-muc">
        Mỗi tờ ở ô <b>⭐ 01-WHO</b> mang một chữ cái nhóm người (<b>A</b> đến <b>H</b>, tổng <b>{E(co_mau_who or 177)} người</b> xác định rõ ngành nghề trong dữ liệu hội thoại và khảo sát).
        Mỗi tờ ở 8 ô còn lại mang mã <b>[Chữ nhóm].[Số]</b> to rõ ở góc trên bên trái (ví dụ <code>A.1</code>, <code>B.1</code>, hoặc ghép nhiều nhóm như <code>ABC.1</code>, <code>ACDF.1</code> dựa trên chính những khách hàng thật đã nói câu đó).
        <b>Bấm vào một nhóm dưới đây</b> để lọc toàn bộ tờ của nhóm đó trên cả 9 ô (bao gồm các tờ ghép nhiều nhóm).
      </p>
    </div>
  </div>

  <div class="thanh-loc" role="toolbar" aria-label="Lọc thẻ theo nhóm người">
    {"".join(nut_loc_html)}
  </div>

  <div id="trang-thai-loc" class="trang-thai-loc" hidden>
    <span id="chu-trang-thai-loc"></span>
    <button type="button" id="nut-bo-loc" class="nut-bo-loc">✕ Bỏ lọc · hiện lại cả {tong_the} thẻ</button>
  </div>

  <div class="luoi-nhom-card">
    {"".join(the_chu_giai_nhom)}
  </div>

  <details class="hop-phuong-an">
    <summary>📐 Quy tắc đánh số liên kết đã chọn &amp; Bảng ghép tên Zoom ↔ Khảo sát ({len(bang_ghep)} phiếu: {dem_chac} chắc · {dem_cothe} có thể · {dem_khong} chỉ ở khảo sát)</summary>
    <div class="pa-noi-dung">
      <p><b>Cách đánh số đã chọn:</b> {E(pa_chon)}</p>
      <p><b>Lý do chọn:</b> {E(pa_lydo)}</p>
      <ul>
        <li><b>Phương án 1 (ĐÃ CHỌN) — Mã <code>[Chữ nhóm].[Số]</code> + trường <code>noi_voi</code> &amp; <code>chi_tiet_noi_voi</code>:</b> Mạnh: Mã ngắn gọn ngắn gọn, logic (<code>A.1</code>, <code>B.1</code>, <code>ABC.1</code>), nhìn vào biết ngay thuộc những nhóm người nào; đồng thời thể hiện trọn vẹn liên kết nhiều–nhiều xuyên 8 ô kèm tên thật khách hàng nói cả hai ý.</li>
        <li><b>Phương án 2 (bị loại) — Cùng số chuỗi cứng xuyên ô (<code>A.1</code> ở JOBS = <code>A.1</code> ở PAINS = <code>A.1</code> ở GAINS):</b> Yếu: Thực tế một việc cần làm (<code>A.1</code>) nối tới nhiều rào cản khác nhau (cả kỹ thuật, chi phí lẫn bảo mật), ép trùng 1 số duy nhất sẽ làm đứt các liên kết chéo có bằng chứng.</li>
        <li><b>Phương án 3 (bị loại) — Thêm hậu tố ký hiệu ô vào mã (<code>A.1-J</code>, <code>ABC.1-P</code>):</b> Yếu: Bản thân thẻ đã nằm trong ô có tiêu đề rõ ràng trên tường 3×3, thêm hậu tố làm mã dài và rối góc tờ giấy.</li>
      </ul>
      <p style="margin-top:12px"><b>Bảng ghép tên khách hàng giữa Zoom và phiếu khảo sát <code>nguồn khảo sát</code></b> (ẩn hoàn toàn số điện thoại và email trên web, chỉ giữ tên thật và bằng chứng khớp):</p>
      <div class="bang-cuon">
        <table class="bang-ghep">
          <thead><tr><th>Phiếu</th><th>Tên khảo sát</th><th>Tên trên Zoom</th><th>Nhóm</th><th>Độ chắc</th><th>Bằng chứng khớp (đã ẩn SĐT/email)</th></tr></thead>
          <tbody>{"".join(dong_ghep_html)}</tbody>
        </table>
      </div>
    </div>
  </details>
</section>"""

    dong_dem = (f'lần chạy thứ <b>{E(lan_chay)}</b> · <b>+{the_moi}</b> sticky note MỚI · '
                f'<b>{boi_so}</b> thẻ được BỒI SỐ · tổng <b>{tong_the}</b> thẻ · '
                f'<b>8 nhóm A–H</b> · <b>{tong_the_co_noi}</b> thẻ có liên kết «nối với»')

    viec_html = "".join(f"<li>{E(v)}</li>" for v in viec)

    legend_html = ""
    for k, sw, ten_tang, mo_ta in CHU_GIAI:
        n = dem_tang.get(k, 0)
        cau = ("Mẻ này không có thẻ nào ở tầng này."
               if n == 0 else f"Mẻ này có <b>{n}</b> thẻ ở tầng này.")
        legend_html += (f'<div class="lg"><span class="sw {sw}"></span><span>'
                        f'<b>{ten_tang}</b><span>{mo_ta}</span>'
                        f'<span class="lg-dem">{cau}</span></span></div>')

    if tang_la:
        n_la = sum(len(v) for v in tang_la.values())
        ten_la = ", ".join(sorted(tang_la))
        legend_html += (f'<div class="lg"><span class="sw s-bui sw-la"></span><span>'
                        f'<b>⚠ tầng lạ — không phải bụi</b>'
                        f'<span>Nền xám + <b>viền đứt đỏ</b>. Tầng ghi trong dữ liệu không nằm trong '
                        f'4 tầng trên ({E(ten_la)}) nên máy không dám gán nghĩa cho nó.</span>'
                        f'<span class="lg-dem">Mẻ này có <b>{n_la}</b> thẻ như vậy — '
                        f'không được tính 🟢, không được gọi là «bụi». Sửa khoá <code>tang</code> '
                        f'trong tệp dữ liệu.</span></span></div>')

    lech_html = ""
    if canh_bao_lech:
        lech_html = ('<div class="lech"><b>⚠ Lệch số giữa JSON tự khai và thẻ đếm được:</b><ul>'
                     + "".join(f"<li>{E(x)}</li>" for x in canh_bao_lech) + "</ul></div>")

    nhom_map = {
        str(n.get("ma_nhom", "")): {
            "ma_nhom": str(n.get("ma_nhom", "")),
            "ten_nhom": str(n.get("ten_nhom", "")),
            "so_nguoi": int(n.get("so_nguoi") or 0),
            "so_the": dem_the_nhom.get(str(n.get("ma_nhom", "")), 0),
            "danh_sach_nguoi": [_ten_nguoi(x) for x in (n.get("danh_sach_nguoi") or []) if _ten_nguoi(x)],
        }
        for n in nhom_nguoi if n.get("ma_nhom")
    }

    ho_so_json = json.dumps(ho_so, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    nhom_json  = json.dumps(nhom_map, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    DAI_DAU = MOC_DAI_DAU
    phu_nguoi = f" · <b>{E(so_ng_the)} khách hàng</b> xuất hiện trực tiếp trong thẻ" if so_ng_the else ""
    doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>Bảng CUSTOMER WIKI 3×3 — {E(doi_tuong)} ({E(tong_the)} thẻ · mã nhóm A–H) | {E(ten_site)} (nội bộ)</title>
<meta name="description" content="Tệp trên máy của chủ doanh nghiệp: {E(tong_the)} sticky note hiểu biết {E(doi_tuong)} trên bảng 3×3 Customer Wiki, đánh mã nhóm người A–H kèm chuỗi liên kết xuyên ô, giữ nguyên tên thật khách hàng.">
<style>
:root{{
  --navy:#183a63; --navy2:#21548c; --cream:#faf7f1; --paper:#fff; --ink:#26251f; --sub:#6c675e;
  --line:#e6ded0; --gold:#b3833f; --green:#2f8f5b; --green-bg:#e9f5ee; --red:#b5462f; --red-bg:#fbeee9;
  --blue-bg:#eaf1f9; --amber-bg:#fbf2df; --grey-bg:#eef1f5;
  --shadow:0 1px 3px rgba(30,26,20,.06),0 6px 20px rgba(30,26,20,.04);
  --the:124px;      /* cạnh một sticky note trên bảng */
  --dong:4;         /* số dòng chữ thấy được trên mặt thẻ (chừa chỗ cho hàng mã góc trên + nối với + nguồn + ngày) */
  --cao-pad:460px;  /* chiều cao vùng dán trong một ô khi chưa mở hết */
}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--cream);color:var(--ink);font-family:-apple-system,system-ui,"Segoe UI","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased;line-height:1.6;}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px;}}
.wrap-bang{{max-width:1480px;margin:0 auto;padding:0 16px;}}

/* ── ② DẢI DẤU BẢN (log phiên bản) — hàng ĐẦU trang ── */
#dau-ban{{border-bottom:1px solid var(--line);background:rgba(250,247,241,.75);}}
#dau-ban .wrap{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;
  padding:5px 20px;font-size:11.5px;line-height:1.5;color:var(--sub);opacity:.78;}}
#dau-ban .wrap:hover{{opacity:1;}}
#dau-ban .v{{font:11px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--navy2);
  background:var(--grey-bg);border-radius:5px;padding:1px 7px;}}
#dau-ban .cach{{opacity:.45;}}
#dau-ban .vai{{font:11px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--sub);
  white-space:nowrap;}}
#dau-ban .vai b{{color:var(--navy2);font-weight:700;}}
#dau-ban .vai.chua i{{font-style:normal;font-weight:700;color:#b4632f;
  border-bottom:1px dashed #b4632f;}}
#dau-ban .stamp-log{{display:inline-block;}}
#dau-ban .stamp-log summary{{cursor:pointer;font:11px/1.5 ui-monospace,Menlo,monospace;
  color:var(--navy2);border:1px solid var(--line);border-radius:5px;padding:1px 7px;
  list-style:none;}}
#dau-ban .stamp-log summary::-webkit-details-marker{{display:none;}}
#dau-ban .stamp-log summary:hover{{border-color:var(--navy2);}}
#dau-ban .stamp-log pre{{margin:6px 0 0;padding:8px 10px;background:rgba(250,247,241,.95);
  border:1px solid var(--line);border-radius:6px;white-space:pre-wrap;
  font:10.5px/1.65 ui-monospace,Menlo,Consolas,monospace;color:var(--sub);
  max-width:min(760px,92vw);}}
@media print{{ #dau-ban .stamp-log[open] pre{{display:block;}} }}
#nut-su{{font:inherit;color:var(--navy2);background:none;border:1px solid var(--line);
  border-radius:99px;padding:1px 9px;cursor:pointer;opacity:.85;}}
#nut-su:hover{{opacity:1;border-color:var(--navy2);}}
#su-ban{{border-top:1px dashed var(--line);background:rgba(250,247,241,.92);}}
#su-ban[hidden]{{display:none;}}
#su-ban .wrap{{padding:9px 20px 11px;font-size:11.5px;color:var(--sub);display:block;opacity:.9;}}
#su-ban table{{border-collapse:collapse;width:100%;max-width:920px;}}
#su-ban th,#su-ban td{{text-align:left;padding:3px 10px 3px 0;vertical-align:top;
  border-bottom:1px solid rgba(0,0,0,.05);white-space:nowrap;}}
#su-ban th{{color:var(--navy2);font-weight:700;}}
#su-ban td.ghi{{white-space:normal;}}
#su-ban code{{font:10.5px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--navy2);}}
#su-ban .nay td{{background:rgba(198,163,74,.10);}}
@media print{{ #nut-su{{display:none;}} #su-ban{{display:block!important;}} }}

/* ── hero ── */
header.hero{{padding:30px 0 4px;text-align:center;}}
.kick{{display:inline-block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:700;margin-bottom:10px;}}
.kick-nho{{display:inline-block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--gold);font-weight:700;margin-bottom:4px;}}
h1{{font-size:clamp(22px,4vw,34px);line-height:1.4;margin:0 0 12px;color:var(--navy);font-weight:800;}}
.lede{{font-size:clamp(14px,2vw,16px);color:var(--sub);max-width:900px;margin:0 auto;}}
.tag-int{{display:inline-block;margin-top:10px;font-size:12.5px;background:var(--grey-bg);color:var(--navy2);border:1px solid #ccdcef;border-radius:99px;padding:5px 14px;}}
.dem{{display:inline-block;margin-top:12px;font-size:13.5px;background:var(--blue-bg);color:var(--navy2);border:1px solid #ccdcef;border-radius:12px;padding:9px 16px;font-variant-numeric:tabular-nums;line-height:1.7;}}
.dem b{{color:var(--navy);}}

section{{padding:18px 0;}}

/* ── banner cảnh báo vòng tự tham chiếu ── */
.canhbao{{background:var(--red-bg);border:2px solid #e9b39f;border-left:6px solid var(--red);border-radius:14px;padding:15px 18px;margin:16px 0 0;font-size:13.5px;line-height:1.7;color:#5d2416;box-shadow:var(--shadow);}}
.canhbao .t{{display:block;font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#8a2e1a;margin-bottom:6px;}}
.tyle{{background:#fbfaf7;border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:0 12px 12px 0;padding:12px 16px;margin-top:10px;font-size:13px;line-height:1.7;color:var(--sub);}}
.tyle b{{color:var(--ink);}}
.lech{{background:var(--amber-bg);border:1.5px solid #ecd9a8;border-radius:12px;padding:12px 16px;margin-top:12px;font-size:13px;}}
.lech ul{{margin:6px 0 0;padding-left:18px;}}

/* ── chú giải 4 màu ── */
.legend{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:9px;margin-top:12px;}}
.lg{{display:flex;align-items:flex-start;gap:9px;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:#fbfaf7;font-size:13px;line-height:1.5;}}
.sw{{width:16px;height:16px;border-radius:5px;flex:none;margin-top:2px;border:1px solid rgba(0,0,0,.12);}}
.sw.s-xanh{{background:var(--green-bg);border-color:#8ecdaa;}} .sw.s-vang{{background:var(--amber-bg);border-color:#e3c374;}}
.sw.s-do{{background:var(--red-bg);border-color:#e9b39f;}}   .sw.s-bui{{background:var(--grey-bg);border-color:#c6cdd6;}}
.sw.sw-la{{border:2px dashed var(--red);}}
.lg b{{display:block;font-size:12.5px;}} .lg span{{color:var(--sub);font-size:12.5px;}}
.lg-dem{{display:block;margin-top:5px;font-size:12.5px;color:var(--navy2);font-variant-numeric:tabular-nums;}}

/* ══ KHỐI CÁCH ĐỌC TƯỜNG TRONG 1 PHÚT (CHỮ TO RÕ ĐỂ CHIẾU TRÊN LỚP) ══════════ */
.khoi-cach-doc{{margin:14px 0 6px;padding:0;}}
.hop-cach-doc{{background:linear-gradient(180deg,#fffdf8 0%,#f9f3e6 100%);border:2.5px solid var(--navy);border-radius:18px;box-shadow:0 6px 24px rgba(24,58,99,.10);overflow:hidden;}}
.cd-summary{{cursor:pointer;list-style:none;background:var(--navy);color:#fff;padding:14px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;}}
.cd-summary::-webkit-details-marker{{display:none;}}
.cd-sum-left{{display:flex;align-items:center;gap:12px;flex-wrap:wrap;}}
.cd-badge{{display:inline-block;background:var(--gold);color:#fff;font-weight:800;font-size:12.5px;letter-spacing:.05em;padding:4px 11px;border-radius:8px;white-space:nowrap;}}
.cd-sum-title{{font-size:clamp(16px,2.2vw,20px);font-weight:800;color:#fff;line-height:1.35;}}
.cd-nut-dong-mo{{font-size:13px;font-weight:700;color:#fff;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.4);border-radius:8px;padding:5px 12px;white-space:nowrap;}}
.cd-body{{padding:18px 20px 20px;}}
.cd-luoi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;}}
.cd-card{{background:#fff;border:1.5px solid #dfd5c3;border-radius:14px;padding:14px 16px;box-shadow:0 2px 6px rgba(30,26,20,.05);}}
.cd-tieu-de{{font-size:16.5px;font-weight:800;color:var(--navy);margin-bottom:8px;line-height:1.35;border-bottom:1.5px solid #f0e8d8;padding-bottom:6px;}}
.cd-dong{{margin:6px 0;font-size:15px;line-height:1.6;color:var(--ink);}}
.cd-nhan{{display:inline-block;font-weight:800;font-size:13px;padding:1px 7px;border-radius:5px;margin-right:4px;}}
.cd-lagi{{background:var(--blue-bg);color:var(--navy);}}
.cd-giong{{background:var(--amber-bg);color:#7a5410;}}
.cd-dung{{background:var(--green-bg);color:#1f6b42;}}
.hop-loi-noi{{margin-top:16px;background:#fff;border:2px dashed var(--gold);border-radius:14px;padding:12px 16px;}}
.hop-loi-noi summary{{cursor:pointer;font-size:15px;color:var(--navy);line-height:1.5;}}
.loi-noi-nd{{margin-top:10px;padding-top:10px;border-top:1px solid var(--line);font-size:16px;line-height:1.75;color:var(--ink);}}
.loi-noi-nd p{{margin:8px 0;}}

/* ══ KHỐI CHUỖI CHÍNH THEO NHÓM (A–H) ═══════════════════════════════════════ */
.khoi-chuoi{{background:var(--paper);border:2px solid #c9bba0;border-radius:18px;padding:18px 20px;margin:14px 0 8px;box-shadow:var(--shadow);}}
.thanh-tab-chuoi{{display:flex;flex-wrap:wrap;gap:7px;margin:12px 0 14px;padding:9px;background:#f6f2e9;border:1px solid var(--line);border-radius:12px;}}
.tab-chuoi{{font:inherit;font-size:12.5px;padding:6px 12px;border-radius:9px;border:1.5px solid #cbd6e2;background:#fff;color:var(--ink);cursor:pointer;transition:all .12s ease;}}
.tab-chuoi:hover{{border-color:var(--navy);background:var(--blue-bg);}}
.tab-chuoi.on{{background:var(--navy);color:#fff;border-color:var(--navy);font-weight:700;}}
.ds-chuoi-group{{display:flex;flex-direction:column;gap:14px;}}
.chuoi-group{{border:1.5px solid var(--line);border-radius:14px;padding:14px 16px;background:#fbfaf7;}}
.chuoi-group[hidden]{{display:none;}}
.chuoi-group-head{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid var(--line);font-size:14.5px;color:var(--navy);}}
.chuoi-group-head span{{color:var(--sub);font-size:13px;font-weight:400;}}
.chuoi-group-head .nhom-loc-nhanh{{margin-left:auto;}}
.chuoi-list{{display:flex;flex-direction:column;gap:10px;}}
.chuoi-row{{background:#fff;border:1px solid #dfd5c3;border-radius:12px;padding:11px 14px;}}
.chuoi-head{{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px;font-size:12.5px;}}
.chuoi-id{{font:800 12px/1.4 ui-monospace,Menlo,Consolas,monospace;background:var(--amber-bg);color:#7a5410;border:1px solid #e3c374;border-radius:6px;padding:2px 8px;}}
.chuoi-ten-chung{{color:var(--navy2);font-size:12.5px;}}
.chuoi-steps{{display:grid;grid-template-columns:1fr auto 1fr auto 1fr;gap:8px;align-items:stretch;}}
.c-step{{border:1px solid var(--line);border-radius:10px;padding:9px 11px;font-size:13px;line-height:1.5;display:flex;flex-direction:column;gap:5px;}}
.c-jobs{{background:#f3f8fd;border-color:#c5d9ef;}}
.c-pains{{background:#fdf4f1;border-color:#ecc6ba;}}
.c-gains{{background:#eff8f2;border-color:#b8dfc7;}}
.c-step-top{{display:flex;align-items:center;justify-content:space-between;gap:6px;}}
.c-tag{{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:var(--sub);}}
.c-step p{{margin:0;color:var(--ink);font-weight:600;}}
.c-arrow{{display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:800;color:var(--gold);padding:0 2px;}}
@media(max-width:900px){{
  .chuoi-steps{{grid-template-columns:1fr;}}
  .c-arrow{{transform:rotate(90deg);padding:2px 0;}}
}}

/* ══ KHỐI CHÚ GIẢI NHÓM NGƯỜI (A–H) & BỘ LỌC ════════════════════════════════ */
.khoi-nhom{{background:var(--paper);border:2px solid var(--navy);border-radius:18px;padding:18px 20px;margin:18px 0 8px;box-shadow:var(--shadow);}}
.thanh-loc{{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 12px;padding:10px;background:#f6f2e9;border:1px solid var(--line);border-radius:12px;}}
.nut-nhom{{display:inline-flex;align-items:center;gap:7px;padding:7px 12px;border-radius:10px;border:1.5px solid #cbd6e2;background:#fff;color:var(--ink);cursor:pointer;font:inherit;font-size:12.5px;transition:all .12s ease;text-align:left;}}
.nut-nhom:hover{{border-color:var(--navy);background:var(--blue-bg);}}
.nut-nhom.on{{background:var(--navy);color:#fff;border-color:var(--navy);box-shadow:0 2px 8px rgba(24,58,99,.22);}}
.nut-nhom .ma-n{{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:22px;padding:0 6px;border-radius:6px;background:var(--navy);color:#fff;font-weight:800;font-size:12px;font-family:ui-monospace,Menlo,Consolas,monospace;}}
.nut-nhom.on .ma-n{{background:var(--gold);color:#fff;}}
.nut-nhom .ten-n{{font-weight:700;}}
.nut-nhom .so-n{{font-size:11.5px;opacity:.82;font-variant-numeric:tabular-nums;}}

.trang-thai-loc{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;background:var(--blue-bg);border:1.5px solid var(--navy2);border-radius:11px;padding:10px 14px;margin:0 0 14px;font-size:13px;color:var(--navy);}}
.trang-thai-loc[hidden]{{display:none;}}
.nut-bo-loc{{font:inherit;font-size:12px;font-weight:700;background:var(--navy);color:#fff;border:0;border-radius:8px;padding:6px 12px;cursor:pointer;white-space:nowrap;}}
.nut-bo-loc:hover{{background:var(--navy2);}}

.luoi-nhom-card{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:8px;}}
.nhom-card{{border:1px solid var(--line);border-radius:12px;padding:11px 13px;background:#fbfaf7;display:flex;flex-direction:column;gap:5px;transition:border-color .12s ease,background .12s ease;}}
.nhom-card.dang-loc{{border:2px solid var(--navy);background:var(--blue-bg);}}
.nhom-head{{display:flex;align-items:flex-start;gap:9px;}}
.nhom-badge{{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:8px;background:var(--navy);color:#fff;font-weight:800;font-size:15px;font-family:ui-monospace,Menlo,Consolas,monospace;flex:none;}}
.nhom-title{{flex:1;min-width:0;}}
.nhom-title b{{display:block;font-size:13px;color:var(--navy);line-height:1.35;}}
.nhom-title span{{display:block;font-size:11.5px;color:var(--sub);margin-top:2px;}}
.nhom-loc-nhanh{{font:inherit;font-size:11px;font-weight:700;color:var(--navy2);background:#fff;border:1px solid #ccdcef;border-radius:7px;padding:4px 8px;cursor:pointer;white-space:nowrap;flex:none;}}
.nhom-loc-nhanh:hover{{background:var(--navy);color:#fff;border-color:var(--navy);}}
.nhom-mota{{margin:2px 0 0;font-size:12px;color:var(--ink);line-height:1.5;}}
.nhom-gom,.nhom-ten{{margin:0;font-size:11.5px;color:var(--sub);line-height:1.5;}}

.hop-phuong-an{{margin-top:12px;border:1px solid var(--line);border-radius:11px;background:#fbfaf7;padding:9px 13px;font-size:12.5px;}}
.hop-phuong-an summary{{cursor:pointer;font-weight:700;color:var(--navy);font-size:13px;}}
.pa-noi-dung{{margin-top:10px;color:var(--ink);line-height:1.65;}}
.pa-noi-dung p{{margin:5px 0;}}
.pa-noi-dung ul{{margin:6px 0;padding-left:18px;}}
.bang-cuon{{overflow-x:auto;margin-top:8px;border:1px solid var(--line);border-radius:9px;background:#fff;}}
.bang-ghep{{border-collapse:collapse;width:100%;font-size:12px;}}
.bang-ghep th,.bang-ghep td{{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top;}}
.bang-ghep th{{background:#f3eee3;color:var(--navy);font-weight:700;white-space:nowrap;}}
.ma-n-nho{{display:inline-block;padding:1px 6px;border-radius:5px;background:var(--navy);color:#fff;font-weight:800;font-size:11px;font-family:ui-monospace,Menlo,Consolas,monospace;}}
.dc-badge{{display:inline-block;padding:1px 7px;border-radius:99px;font-size:11px;font-weight:700;white-space:nowrap;}}
.dc-chac{{background:var(--green-bg);color:#1f6b42;border:1px solid #8ecdaa;}}
.dc-cothe{{background:var(--amber-bg);color:#8a6414;border:1px solid #e3c374;}}
.dc-khong{{background:var(--grey-bg);color:var(--sub);border:1px solid #c6cdd6;}}

/* ══ TẤM BẢNG GIẤY DÁN 3×3 ══════════════════════════════════════════════════ */
.bang{{background:linear-gradient(#fffdf7,#fbf6ea);border:2.5px solid var(--navy);border-radius:22px;
  box-shadow:0 2px 0 #ece0c8,0 20px 48px rgba(24,26,20,.13);overflow:hidden;margin:10px 0 0;}}
.bang-top{{background:var(--navy);color:#fff;padding:15px 22px;display:flex;align-items:baseline;gap:8px 16px;flex-wrap:wrap;}}
.bang-top .ten{{margin:0;font-size:clamp(19px,3.2vw,30px);font-weight:800;letter-spacing:.17em;text-transform:uppercase;color:#fff;line-height:1.25;}}
.bang-top .phu{{font-size:12.5px;color:#cfdcec;line-height:1.6;}}
.bang-top .mo-tat{{margin-left:auto;font:inherit;font-size:12.5px;font-weight:700;border:1px solid rgba(255,255,255,.55);
  background:transparent;color:#fff;border-radius:9px;padding:6px 13px;cursor:pointer;white-space:nowrap;}}
.bang-top .mo-tat:hover{{background:rgba(255,255,255,.15);}}
.bang-top .mo-tat:focus-visible{{outline:2.5px solid var(--gold);outline-offset:2px;}}
.bang-top-la{{background:#7a5410;}}

.bang-luoi{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));}}
.luoi-phu{{grid-template-columns:repeat(auto-fit,minmax(300px,1fr));}}
.o-bang{{display:flex;flex-direction:column;min-width:0;padding:13px 12px 12px;
  border-right:1px solid #ded2bc;border-bottom:1px solid #ded2bc;scroll-margin-top:80px;}}
#bang-chinh>.o-bang:nth-child(3n){{border-right:0;}}
#bang-chinh>.o-bang:nth-last-child(-n+3){{border-bottom:0;}}
/* ⭐ ô GIỮA — thay chỗ khuôn mặt người ở tâm hình gốc */
.o-giua{{background:radial-gradient(120% 90% at 50% 0%,#fdf2d9 0%,#fbf6ea 72%);box-shadow:inset 0 0 0 2.5px var(--gold);}}
.o-giua .o-ten::before{{content:"⭐ ";}}
.o-giua .o-ten{{color:#7a5410;}}
.o-0x .o-head{{border-left:3px solid var(--red);padding-left:9px;}}
.o-la .o-head{{border-left:3px solid var(--gold);padding-left:9px;}}

.o-ten{{margin:0;font-size:13.5px;font-weight:800;letter-spacing:.04em;color:var(--navy);line-height:1.35;}}
.o-hoi{{margin:2px 0 0;font-size:12px;color:var(--sub);line-height:1.5;}}
.o-dem{{margin:5px 0 0;font-size:12.5px;color:var(--navy2);font-variant-numeric:tabular-nums;}}
.badge-0x{{display:inline-block;margin-top:7px;font-size:11.5px;font-weight:700;background:var(--red-bg);color:#8a2e1a;border:1.5px solid #e9b39f;border-radius:99px;padding:4px 11px;line-height:1.5;}}
.badge-la{{display:inline-block;margin-top:7px;font-size:11.5px;font-weight:700;background:var(--amber-bg);color:#7a5410;border:1.5px solid #e3c374;border-radius:10px;padding:5px 11px;line-height:1.55;}}
.nx{{margin:7px 0 0;font-size:12px;background:#fbfaf7;border:1px solid var(--line);border-radius:9px;padding:7px 10px;}}
.nx summary{{cursor:pointer;font-weight:700;color:var(--navy2);font-size:11.5px;}}
.nx p{{margin:7px 0 0;line-height:1.7;color:var(--sub);}}
.nx-ghi{{font-size:11px;font-style:italic;}}

/* ── vùng dán trong một ô: cuộn được, mở bung được ── */
.pad{{margin-top:9px;flex:1 1 auto;max-height:var(--cao-pad);overflow-y:auto;overflow-x:hidden;
  padding:10px 8px 14px;background:#fbf7ee;border:1px dashed #e2d7c2;border-radius:10px;
  display:flex;flex-wrap:wrap;gap:6px;align-content:flex-start;justify-content:center;
  overscroll-behavior:contain;scrollbar-width:thin;}}
.o-bang.mo .pad{{max-height:none;}}
.o-bang.mo{{--the:170px; --dong:6;}}
.o-bang.mo .note{{font-size:11px;}}
.pad-rong{{display:block;background:none;border:0;padding:0;}}
.o-rong{{margin:0;padding:20px 14px;border:2px dashed var(--line);border-radius:12px;background:#fbfaf7;color:var(--sub);font-size:12.5px;text-align:center;line-height:1.65;}}

.mo-o{{margin-top:9px;align-self:flex-start;font:inherit;font-size:12px;font-weight:700;color:var(--navy2);
  background:#fff;border:1px solid #ccdcef;border-radius:9px;padding:6px 12px;cursor:pointer;}}
.mo-o:hover{{background:var(--blue-bg);}}
.mo-o:focus-visible{{outline:2.5px solid var(--navy);outline-offset:2px;}}

/* ── sticky note: đều cỡ nhau, vuông như giấy thật, có MÃ TO ở góc + NỐI VỚI ── */
.note{{position:relative;width:var(--the);height:var(--the);flex:0 0 var(--the);
  border:1px solid rgba(0,0,0,.11);border-radius:3px;padding:6px 7px 36px;text-align:left;
  font-family:inherit;font-size:9.8px;line-height:1.3;color:var(--ink);cursor:pointer;
  box-shadow:0 1px 2px rgba(30,26,20,.13),0 5px 12px rgba(30,26,20,.07);
  transform:translate(var(--dx,0),var(--dy,0)) rotate(var(--rot,0deg));
  transition:transform .12s ease,box-shadow .12s ease,opacity .15s ease;display:block;overflow:hidden;
  z-index:var(--z,1);margin:0;}}
.note:hover,.note:focus-visible{{transform:translate(var(--dx,0),var(--dy,0)) rotate(var(--rot,0deg)) translateY(-3px) scale(1.06);
  z-index:60;box-shadow:0 3px 8px rgba(30,26,20,.16),0 16px 34px rgba(30,26,20,.16);outline:none;}}
.note:focus-visible{{outline:2.5px solid var(--navy);outline-offset:2px;}}

/* Hàng đầu mặt thẻ: MÃ TO ở góc trái + nhãn nhóm ở góc phải */
.note .dau-the{{display:flex;align-items:center;justify-content:space-between;gap:3px;margin-bottom:3px;height:16px;}}
.note .ma-goc{{display:inline-block;padding:1px 5px;border-radius:4px;background:var(--navy);color:#fff;
  font:800 10.5px/1.25 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.01em;box-shadow:0 1px 2px rgba(0,0,0,.15);flex:none;}}
.o-giua .note .ma-goc{{background:#8a5a10;font-size:11.5px;padding:1px 6px;}}
.note .nhom-goc{{font-size:8px;font-weight:700;color:var(--navy2);background:rgba(255,255,255,.72);
  border:1px solid rgba(24,58,99,.18);border-radius:4px;padding:0 4px;line-height:1.35;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:64px;}}

/* Lưới chắn cứng: chừa hàng đầu (19px) + 3 dòng đáy (nối với + nguồn + ngày = 36px) */
.note .chu{{display:-webkit-box;-webkit-line-clamp:var(--dong);-webkit-box-orient:vertical;overflow:hidden;
  max-height:calc(var(--the) - 62px);}}
.note .noi-the{{position:absolute;bottom:25px;left:7px;right:7px;font-size:8px;line-height:1.25;
  color:var(--navy);background:rgba(255,255,255,.65);border-radius:3px;padding:1px 4px;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}}
.note .noi-the b{{font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:800;color:#8a2e1a;}}
.note .noi-the.noi-trong{{color:#7a5410;font-weight:700;background:rgba(253,242,217,.8);}}
.note .ngn{{position:absolute;bottom:14px;left:7px;right:7px;font-size:8px;line-height:1.2;opacity:.68;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}}
.note .ngay{{position:absolute;bottom:3px;left:7px;right:7px;font-size:8px;line-height:1.15;opacity:.48;letter-spacing:.02em;font-variant-numeric:tabular-nums;}}
.note.t-xanh{{background:var(--green-bg);}} .note.t-vang{{background:var(--amber-bg);}}
.note.t-do{{background:var(--red-bg);}}     .note.t-bui{{background:var(--grey-bg);}}
.note.lat{{opacity:.55;}} .note.lat .chu{{text-decoration:line-through;}}
.note.t-la{{outline:2px dashed var(--red);outline-offset:-4px;}}

/* Trạng thái lọc theo nhóm người */
.note.loc-an{{display:none!important;}}
.note.loc-trung{{box-shadow:0 0 0 2px var(--navy),0 6px 14px rgba(24,58,99,.18);}}

/* ── ô nổi (modal chi tiết thẻ) ── */
.man{{position:fixed;inset:0;z-index:1100;background:rgba(24,26,30,.42);backdrop-filter:blur(2px);
  display:flex;align-items:center;justify-content:center;padding:22px;}}
.man[hidden]{{display:none;}}
.onoi .ngn-onoi{{font-size:12px;opacity:.75;margin:0 0 8px;}}
.onoi .ai-noi{{margin:10px 0 8px;font-size:13px;line-height:1.7;}}
.onoi .ai-noi .ng1{{display:inline-block;background:rgba(20,18,14,.05);border-radius:6px;padding:2px 8px;margin:0 5px 5px 0;}}
.onoi .ai-noi .ng-nhom{{display:inline-block;background:var(--navy);color:#fff;border-radius:4px;padding:0 5px;font:700 10.5px/1.4 ui-monospace,Menlo,Consolas,monospace;margin-left:4px;}}
.onoi .ai-noi i{{opacity:.65;font-size:11px;font-style:normal;}}
.onoi .nvan{{margin:10px 0 14px;padding:10px 14px;border-left:3px solid var(--gold,#c6a34a);background:rgba(198,163,74,.08);border-radius:0 8px 8px 0;font-style:italic;white-space:pre-wrap;line-height:1.55;font-size:14px;}}
.onoi{{background:var(--paper);border:1px solid var(--line);border-radius:16px;box-shadow:0 24px 60px rgba(20,18,14,.28);
  max-width:700px;width:100%;max-height:88vh;overflow-y:auto;padding:24px 26px;}}
.onoi .top{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:12px;}}
.onoi .ma{{font:800 13px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--navy);color:#fff;border-radius:6px;padding:2px 10px;}}
.onoi .ma-cu{{font:11.5px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--grey-bg);color:var(--sub);border-radius:6px;padding:2px 8px;}}
.onoi .tg{{font-size:12px;font-weight:800;border-radius:99px;padding:3px 11px;border:1px solid rgba(0,0,0,.10);}}
.tg.t-xanh{{background:var(--green-bg);color:#1f6b42;}} .tg.t-vang{{background:var(--amber-bg);color:#8a6414;}}
.tg.t-do{{background:var(--red-bg);color:#8a2e1a;}}      .tg.t-bui{{background:var(--grey-bg);color:var(--navy2);}}
.onoi .nv{{font-size:12px;border-radius:99px;padding:3px 11px;background:var(--blue-bg);color:var(--navy2);border:1px solid #ccdcef;}}
.onoi .nv-khach{{background:var(--green-bg);color:#1f6b42;border-color:#8ecdaa;}}
.onoi .nv-canh{{background:var(--amber-bg);color:#8a6414;border-color:#e3c374;}}
.tg.t-la{{outline:2px dashed var(--red);outline-offset:1px;}}
.onoi .x{{margin-left:auto;border:1px solid var(--line);background:#fff;color:var(--sub);border-radius:8px;padding:4px 11px;font:inherit;font-size:12.5px;cursor:pointer;}}
.onoi h3{{margin:0 0 12px;font-size:17px;line-height:1.55;color:var(--ink);font-weight:700;}}
.onoi .ly{{background:#fbfaf7;border-left:3px solid var(--gold);border-radius:0 10px 10px 0;padding:10px 14px;font-size:13px;color:var(--sub);line-height:1.7;margin-bottom:14px;}}
.onoi .hop-noi-voi{{background:var(--blue-bg);border:1.5px solid #b8d0ec;border-radius:12px;padding:12px 14px;margin:12px 0 14px;font-size:13px;}}
.onoi .hop-noi-voi .t-nv{{font-weight:800;color:var(--navy);margin-bottom:6px;display:block;}}
.onoi .ds-noi-voi{{display:flex;flex-direction:column;gap:6px;margin-top:6px;}}
.onoi .dong-nv{{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;background:#fff;border:1px solid #d5e3f4;border-radius:8px;padding:6px 10px;font-size:12.5px;}}
.onoi .nut-nhay-the{{font:800 12px/1.4 ui-monospace,Menlo,Consolas,monospace;background:var(--navy);color:#fff;border:0;border-radius:5px;padding:2px 8px;cursor:pointer;}}
.onoi .nut-nhay-the:hover{{background:var(--gold);}}
.so{{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:9px;margin-bottom:14px;}}
.so div{{border:1px solid var(--line);border-radius:10px;padding:9px 12px;background:#fbfaf7;}}
.so k{{display:block;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--sub);font-weight:700;}}
.so v{{display:block;font-size:16px;font-weight:800;color:var(--navy);font-variant-numeric:tabular-nums;}}
.so small{{color:var(--sub);font-size:11.5px;font-weight:600;}}
.kh{{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--sub);font-weight:700;margin:14px 0 6px;}}
.onoi ul{{margin:0;padding-left:18px;}} .onoi li{{font-size:13px;line-height:1.65;margin:4px 0;color:var(--ink);}}
.onoi .ngayds{{display:flex;flex-wrap:wrap;gap:6px;}}
.onoi .ngayds span{{font-size:12px;background:var(--grey-bg);color:var(--navy2);border-radius:6px;padding:3px 9px;font-variant-numeric:tabular-nums;}}
.onoi .lat-canh{{background:var(--amber-bg);border:1px solid #ecd9a8;border-radius:10px;padding:10px 14px;font-size:13px;margin-bottom:12px;}}

/* ── việc đi kiểm ── */
h2.muc{{font-size:clamp(17px,2.4vw,21px);color:var(--navy);margin:0;font-weight:800;line-height:1.4;letter-spacing:.02em;}}
.ghi-muc{{margin:4px 0 0;color:var(--sub);font-size:13.5px;}}
.viec{{counter-reset:v;list-style:none;padding:0;margin:14px 0 0;}}
.viec li{{counter-increment:v;position:relative;background:var(--paper);border:1px solid var(--line);border-radius:14px;
  padding:16px 20px 16px 54px;margin-bottom:12px;font-size:13.5px;line-height:1.75;box-shadow:var(--shadow);}}
.viec li::before{{content:counter(v);position:absolute;left:16px;top:15px;width:26px;height:26px;border-radius:50%;
  background:var(--navy);color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;}}

footer{{padding:28px 0 60px;text-align:center;color:var(--sub);font-size:13px;line-height:1.8;border-top:1px solid var(--line);margin-top:26px;}}
code{{background:#f3eee3;border-radius:5px;padding:1px 6px;font:12.5px/1.5 ui-monospace,Menlo,Consolas,monospace;}}

/* ── màn hẹp: bảng 3×3 xếp lại thành MỘT CỘT, ô WHO lên đầu ─────────────── */
@media(max-width:900px){{
  :root{{--the:114px;--dong:3;--cao-pad:390px;}}
  #bang-chinh{{grid-template-columns:repeat(2,minmax(0,1fr));}}
  #bang-chinh>.o-bang:nth-child(3n){{border-right:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:nth-child(2n){{border-right:0;}}
  #bang-chinh>.o-bang:nth-last-child(-n+3){{border-bottom:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:last-child{{border-bottom:0;}}
}}
@media(max-width:640px){{
  .wrap{{padding:0 14px;}} .wrap-bang{{padding:0 10px;}}
  #dau-ban .vai{{white-space:normal;}}
  header.hero{{padding:22px 0 4px;}}
  :root{{--the:104px;--dong:2;--cao-pad:350px;}}
  .bang{{border-radius:16px;}}
  #bang-chinh{{grid-template-columns:minmax(0,1fr);}}
  #bang-chinh>.o-bang{{border-right:0;border-bottom:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:last-child{{border-bottom:0;}}
  #bang-chinh>.o-giua{{order:-1;border-top:0;}}
  .bang-top{{padding:13px 15px;}} .bang-top .mo-tat{{margin-left:0;}}
  .o-bang.mo{{--the:154px;--dong:5;}}
  .onoi{{padding:18px 16px;}}
}}
@media(prefers-reduced-motion:reduce){{ .note{{transition:none;}} }}
@media print{{ .pad{{max-height:none!important;overflow:visible!important;}} .mo-o,.mo-tat{{display:none;}} }}
</style>
</head>
<body>

{DAI_DAU}

<header class="hero"><div class="wrap">
  <span class="kick">Customer Wiki · bảng giấy dán 3×3 · mẻ {E(ngay_vn(ngay_chay))} · đánh mã nhóm A–H</span>
  <h1>Tường khách hàng — {E(tong_the)} mẩu hiểu biết {E(doi_tuong)}</h1>
  <p class="lede">Phân khúc: <b>{E(phan_khuc)}</b> (<code>{E(ma_phan_khuc)}</code>). Mỗi tờ có <b>mã nhóm người to ở góc trái trên</b> (<code>A</code>–<code>H</code> ở ô WHO; <code>[Chữ nhóm].[Số]</code> ở 8 ô quanh), dòng <b>🔗 nối với</b> để truy chuỗi liên kết xuyên ô, và bộ lọc nhóm người ở ngay đầu tường. Toàn bộ hồ sơ bằng chứng (lời nguyên văn · <b>tên thật khách hàng</b> · buổi học · mốc giờ · người chung giữa các thẻ) nằm sau <b>một cú bấm</b> vào tờ giấy.</p>
  <p class="dem">{dong_dem}</p><br>
  <span class="tag-int">Tệp này nằm trên máy bạn, có tên thật của khách · không đưa lên mạng · không ghi số điện thoại, Email</span>
</div></header>

<div class="wrap">
  {khoi_cach_doc_html}
  <div class="canhbao">
    <span class="t">⚠ Kiểm soát vòng tự tham chiếu &amp; xuất xứ bằng chứng — đọc trước khi dùng tường này</span>
    {E(canh_bao)}
  </div>
  <div class="tyle"><b>Tỉ lệ đến từ nội dung của chính mình:</b> {E(ty_le)}</div>
  {lech_html}

  <div class="legend">{legend_html}</div>

  <p class="lede" style="margin-top:14px;font-size:13px;text-align:left">
    Cỡ mẫu người thật của mẻ này: <b>{E(co_mau_ng)} khách hàng duy nhất</b> ({E(co_mau_who or 177)} người xác định rõ ngành nghề chia vào 8 nhóm A–H){phu_nguoi} · thẻ 🟢 trên toàn tường: <b>{tong_xanh}/{tong_the}</b>.
    Thẻ bị lật (<code>trang_thai=lat</code>) không bị xoá — nó nằm lại, gạch ngang chữ, mờ đi.
  </p>

  {khoi_nhom_html}
  {khoi_chuoi_chinh_html}
</div>

<div class="wrap-bang">
<section class="bang">
  <div class="bang-top">
    <h2 class="ten">CUSTOMER WIKI</h2>
    <span class="phu">Chín vùng dán · ⭐ ô GIỮA là <b>01-WHO</b> (8 nhóm người <b>A–H</b>) — người ở giữa, mọi hiểu biết vây quanh.<br>
      Mỗi tờ mang mã <b>[Chữ nhóm].[Số]</b> và dòng <b>🔗 nối với</b>. Bấm vào nhóm ở trên để lọc, hoặc bấm vào tờ để xem chuỗi liên kết.</span>
    <button type="button" class="mo-tat" id="mo-tat" aria-expanded="false">⤢ mở hết cả 9 ô ({tong_the} thẻ)</button>
  </div>
  <div class="bang-luoi" id="bang-chinh">{o_chinh_html}</div>
</section>
{bang_la_html}
</div>

<div class="wrap">
  <section>
    <h2 class="muc">Ba việc đi kiểm — thứ tự theo giá phải trả</h2>
    <p class="ghi-muc">Các hướng kiểm chứng thực tế tiếp theo trên dữ liệu {E(doi_tuong)}.</p>
    <ol class="viec">{viec_html}</ol>
  </section>
</div>

<div class="man" id="man" hidden>
  <div class="onoi" id="onoi" role="dialog" aria-modal="true" aria-labelledby="onoi-chu" tabindex="-1"></div>
</div>

<footer><div class="wrap">
  Trang sinh bằng máy từ <code>{E(duong_json.name)}</code> — không gõ tay HTML từng thẻ.
  Muốn cập nhật tường, quay lại phiên Claude đang làm bài và nói: «Cập nhật tường từ dữ liệu mới giúp tôi».<br>
  Không bao giờ xoá thẻ — sai thì lật, không xoá. Mẻ sau chỉ dán thêm và bồi số.
</div></footer>

<script id="ho-so" type="application/json">{ho_so_json}</script>
<script id="nhom-data" type="application/json">{nhom_json}</script>
<script>
(function(){{
  "use strict";
  var _elHoSo = document.getElementById("ho-so");
  var _rawHoSo = (_elHoSo && _elHoSo.textContent && _elHoSo.textContent.trim()) ? _elHoSo.textContent : "";
  var HS = _rawHoSo ? JSON.parse(_rawHoSo) : {ho_so_json};

  var _elNhom = document.getElementById("nhom-data");
  var _rawNhom = (_elNhom && _elNhom.textContent && _elNhom.textContent.trim()) ? _elNhom.textContent : "";
  var NHOM = _rawNhom ? JSON.parse(_rawNhom) : {nhom_json};

  var man = document.getElementById("man"), onoi = document.getElementById("onoi"), truoc = null;
  var nhomDangLoc = "ALL";

  function esc(s){{ var t=document.createElement("span"); t.textContent = (s==null?"":String(s)); return t.innerHTML; }}
  function ds(arr, rong){{
    if(!arr || !arr.length) return '<p style="color:#6c675e;font-size:13px;margin:0">'+rong+'</p>';
    return "<ul>"+arr.map(function(x){{return "<li>"+esc(x)+"</li>";}}).join("")+"</ul>";
  }}

  function locTheoNhom(maNhom){{
    nhomDangLoc = maNhom || "ALL";
    var nutLocs = document.querySelectorAll(".thanh-loc .nut-nhom");
    for(var i=0;i<nutLocs.length;i++){{
      var b = nutLocs[i];
      var on = (b.getAttribute("data-loc-nhom") === nhomDangLoc);
      b.classList.toggle("on", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    }}
    var cards = document.querySelectorAll(".nhom-card");
    for(var j=0;j<cards.length;j++){{
      cards[j].classList.toggle("dang-loc", cards[j].getAttribute("data-card-nhom") === nhomDangLoc);
    }}

    var notes = document.querySelectorAll(".note");
    var demHien = 0;
    for(var k=0;k<notes.length;k++){{
      var el = notes[k];
      var dsN = (el.getAttribute("data-nhom") || "").split(",").filter(Boolean);
      var khop = (nhomDangLoc === "ALL") || (dsN.indexOf(nhomDangLoc) !== -1);
      el.classList.toggle("loc-an", !khop);
      el.classList.toggle("loc-trung", nhomDangLoc !== "ALL" && khop);
      if(khop) demHien++;
    }}

    var os = document.querySelectorAll("#bang-chinh > .o-bang");
    var oCoThe = 0;
    for(var m=0;m<os.length;m++){{
      var o = os[m];
      var demEl = o.querySelector(".o-dem");
      if(!demEl) continue;
      if(nhomDangLoc === "ALL"){{
        var goc = o.getAttribute("data-tong-o") || "0";
        demEl.innerHTML = "<b>"+esc(goc)+" thẻ</b> · <b>"+esc(goc)+" 🟢</b>";
      }} else {{
        var nTrongO = o.querySelectorAll(".note:not(.loc-an)").length;
        var tongO = o.getAttribute("data-tong-o") || "0";
        if(nTrongO > 0) oCoThe++;
        demEl.innerHTML = "<b>"+nTrongO+"/" + esc(tongO) + " thẻ</b> thuộc nhóm <b>"+esc(nhomDangLoc)+"</b>";
      }}
    }}

    var hopTT = document.getElementById("trang-thai-loc");
    var chuTT = document.getElementById("chu-trang-thai-loc");
    if(hopTT && chuTT){{
      if(nhomDangLoc === "ALL"){{
        hopTT.hidden = true;
      }} else {{
        var info = NHOM[nhomDangLoc] || {{}};
        var dsTen = (info.danh_sach_nguoi || []).join(", ");
        chuTT.innerHTML = "Đang lọc <b>Nhóm "+esc(nhomDangLoc)+" — "+esc(info.ten_nhom || "")+"</b>: hiện <b>"+demHien+" thẻ</b> trên <b>"+oCoThe+"/9 ô</b> (bao gồm cả các thẻ ghép nhiều nhóm có chứa "+esc(nhomDangLoc)+").<br>"
          + "<span style='font-size:12px;color:#21548c'><b>Danh sách "+(info.so_nguoi || 0)+" khách hàng thuộc nhóm "+esc(nhomDangLoc)+":</b> "+esc(dsTen)+"</span>";
        hopTT.hidden = false;
      }}
    }}
    locChuoiTheoNhom(nhomDangLoc);
    window.__NHOM_DANG_LOC__ = nhomDangLoc;
    window.__SO_THE_DANG_HIEN__ = demHien;
  }}

  function locChuoiTheoNhom(maNhom){{
    var m = maNhom || "ALL";
    var tabs = document.querySelectorAll(".tab-chuoi");
    for(var i=0;i<tabs.length;i++){{
      tabs[i].classList.toggle("on", tabs[i].getAttribute("data-tab-chuoi") === m);
    }}
    var grps = document.querySelectorAll(".chuoi-group");
    for(var j=0;j<grps.length;j++){{
      var gn = grps[j].getAttribute("data-chuoi-nhom");
      grps[j].hidden = (m !== "ALL" && gn !== m);
    }}
  }}

  function mo(ma){{
    var c = HS[ma]; if(!c) return;
    var md = (c.mat_do===null||c.mat_do===undefined) ? "—" : c.mat_do;
    var lat = c.trang_thai === "lat";
    var dsNhom = (c.nhom && c.nhom.length) ? c.nhom.map(function(n){{
      var inf = NHOM[n];
      return '<span class="nv" style="font-weight:700">Nhóm '+esc(n)+(inf ? ': '+esc(inf.ten_nhom.split('/')[0].trim()) : '')+'</span>';
    }}).join(" ") : "";

    var htmlNoiVoi = "";
    var dsChinh = (c.chi_tiet_noi_voi_chinh && c.chi_tiet_noi_voi_chinh.length) ? c.chi_tiet_noi_voi_chinh : (c.chi_tiet_noi_voi || []).slice(0, 3);
    var dsTatCa = c.chi_tiet_noi_voi || [];
    function veDongNV(lk){{
      var theKia = HS[lk.ma_the] || {{}};
      var nguoiChung = (lk.nguoi_chung || []).join(", ");
      return '<div class="dong-nv">'
        + '<button type="button" class="nut-nhay-the" data-nhay="'+esc(lk.ma_the)+'">'+esc(lk.ma_the)+'</button>'
        + '<span class="nv">'+esc(lk.o || theKia.o || "")+'</span>'
        + '<span style="flex:1;min-width:180px">«'+esc(theKia.chu || "")+'»</span>'
        + '<span style="font-size:11.5px;color:#21548c"><b>'+esc(lk.so_nguoi_chung || 0)+' người chung:</b> '+esc(nguoiChung)+'</span>'
        + '</div>';
    }}
    if(dsChinh.length){{
      var phanMoRong = "";
      if(dsTatCa.length > dsChinh.length){{
        phanMoRong = '<details style="margin-top:8px"><summary style="cursor:pointer;font-size:12px;font-weight:700;color:#21548c">Xem toàn bộ '+dsTatCa.length+' liên kết xuyên ô của thẻ này</summary>'
          + '<div class="ds-noi-voi" style="margin-top:6px">' + dsTatCa.map(veDongNV).join("") + '</div></details>';
      }}
      htmlNoiVoi = '<div class="hop-noi-voi">'
        + '<span class="t-nv">🔗 '+dsChinh.length+' liên kết mạnh nhất (cùng khách hàng thật phát biểu):</span>'
        + '<div class="ds-noi-voi">' + dsChinh.map(veDongNV).join("") + '</div>'
        + phanMoRong
        + '</div>';
    }} else if(c.noi_voi_chinh && c.noi_voi_chinh.length){{
      htmlNoiVoi = '<div class="hop-noi-voi"><span class="t-nv">🔗 Nối với: '+c.noi_voi_chinh.map(esc).join(", ")+'</span></div>';
    }}

    onoi.innerHTML =
      '<div class="top">'
      + '<span class="ma">Mã thẻ: '+esc(c.ma)+'</span>'
      + (c.ma_cu ? '<span class="ma-cu">mã gốc: '+esc(c.ma_cu)+'</span>' : '')
      + '<span class="tg '+esc(c.tang_cls)+'">'+esc(c.nhan)+'</span>'
      + '<span class="nv">'+esc(c.o)+'</span>'
      + dsNhom
      + '<span class="'+esc(c.xuat_xu_cls)+'">'+esc(c.nhan_xuat_xu)+'</span>'
      + '<button type="button" class="x" id="dong">Đóng · Esc</button>'
      + '</div>'
      + (lat ? '<div class="lat-canh"><b>Thẻ đã bị LẬT</b> — không xoá, nằm lại làm dấu.'
               + (c.de_boi ? ' Thẻ đang đè lên nó: <code>'+esc(c.de_boi)+'</code>' : ' (không ghi thẻ nào đè lên)') + '</div>' : '')
      + '<h3 id="onoi-chu">'+esc(c.chu)+'</h3>'
      + htmlNoiVoi
      + (c.quote ? '<blockquote class="nvan">'+esc(c.quote)+'</blockquote>' : '')
      + (c.nhan_nguon ? '<div class="ngn-onoi">'+esc(c.nhan_nguon)+'</div>' : '')
      + (c.nguoi_that && c.nguoi_that.length
          ? '<div class="ai-noi"><b>Ai nói ('+c.nguoi_that.length+'):</b> '
            + c.nguoi_that.map(function(n){{
                var nh = n.nhom ? '<span class="ng-nhom">'+esc(n.nhom)+'</span>' : '';
                return '<span class="ng1">'+esc(n.ten)+nh
                  +' <i>· '+esc(n.loai)+' · '+esc(n.trang)+'</i></span>';
              }}).join('')
            + '</div>'
          : '')
      + '<div class="ly"><b>Vì sao gắn tầng '+esc(c.nhan)+':</b> '+esc(c.ly_do_tang)+'</div>'
      + '<div class="so">'
      +   '<div><k>số lần</k><v>'+esc(c.so_lan)+'</v></div>'
      +   '<div><k>đầu người</k><v>'+esc(c.so_nguoi)+'</v></div>'
      +   '<div><k>mật độ</k><v>'+esc(md)+'</v><small>cỡ mẫu '+esc(c.co_mau)+' người</small></div>'
      + '</div>'
      + '<p class="kh">Các lần quét thấy</p>'
      + '<div class="ngayds">'+(c.lan_thay.length ? c.lan_thay.map(function(d){{return "<span>"+esc(d)+"</span>";}}).join("")
            : '<span>không ghi lần quét nào</span>')+'</div>'
      + '<p class="kh">Nguồn — mỗi dòng một chỗ (nguyên văn kèm tên thật + buổi + mốc)</p>'+ds(c.nguon, "không có nguồn nào ghi lại.")
      + '<p class="kh">Danh sách người thật đã đếm ('+(c.da_dem ? c.da_dem.length : 0)+' người — để đối chiếu và không đếm trùng ở mẻ sau)</p>'
      + ds(c.da_dem, "không có người nào.")
      + '<p class="kh">Xác nhận gần nhất</p><div class="ngayds"><span>'+esc(c.last_validated)+'</span></div>';
    truoc = document.activeElement;
    man.hidden = false;
    document.body.style.overflow = "hidden";
    onoi.scrollTop = 0;
    onoi.focus();
    document.getElementById("dong").addEventListener("click", dong);
  }}

  function dong(){{
    if(man.hidden) return;
    man.hidden = true;
    document.body.style.overflow = "";
    if(truoc && truoc.focus) truoc.focus();
  }}

  function dat(o, motra){{
    var b = o.querySelector(".mo-o"); if(!b) return;
    o.classList.toggle("mo", motra);
    b.setAttribute("aria-expanded", motra ? "true" : "false");
    b.textContent = (motra ? "⤡ thu ô lại — " : "⤢ mở hết ") + b.getAttribute("data-n") + " thẻ";
  }}

  var nutTat = document.getElementById("mo-tat");
  function motAt(motra){{
    var ds = document.querySelectorAll("#bang-chinh > .o-bang");
    for(var i=0;i<ds.length;i++) dat(ds[i], motra);
    if(nutTat){{
      nutTat.setAttribute("aria-expanded", motra ? "true" : "false");
      nutTat.textContent = (motra ? "⤡ thu cả 9 ô lại (" : "⤢ mở hết cả 9 ô (") + {tong_the} + " thẻ)";
    }}
  }}

  document.addEventListener("click", function(e){{
    if(!e.target.closest) return;
    var nutTabChuoi = e.target.closest("[data-tab-chuoi]");
    if(nutTabChuoi){{
      locChuoiTheoNhom(nutTabChuoi.getAttribute("data-tab-chuoi"));
      return;
    }}
    var nutLoc = e.target.closest("[data-loc-nhom]");
    if(nutLoc){{
      var mn = nutLoc.getAttribute("data-loc-nhom");
      if(nhomDangLoc === mn && mn !== "ALL") locTheoNhom("ALL");
      else locTheoNhom(mn);
      return;
    }}
    if(e.target.closest("#nut-bo-loc")){{
      locTheoNhom("ALL");
      return;
    }}
    var nutNhay = e.target.closest("[data-nhay]");
    if(nutNhay){{
      mo(nutNhay.getAttribute("data-nhay"));
      return;
    }}
    var b = e.target.closest(".mo-o");
    if(b){{ var o = b.closest(".o-bang"); if(o) dat(o, !o.classList.contains("mo")); return; }}
    if(nutTat && e.target.closest("#mo-tat")){{ motAt(nutTat.getAttribute("aria-expanded") !== "true"); return; }}
    var n = e.target.closest(".note");
    if(n){{ mo(n.getAttribute("data-ma")); return; }}
    if(e.target === man) dong();
  }});
  document.addEventListener("keydown", function(e){{
    if(e.key === "Escape") dong();
  }});

  var nutSu = document.getElementById("nut-su");
  var oSu   = document.getElementById("su-ban");
  if(nutSu && oSu){{
    nutSu.addEventListener("click", function(){{
      var dang = nutSu.getAttribute("aria-expanded") === "true";
      nutSu.setAttribute("aria-expanded", dang ? "false" : "true");
      oSu.hidden = dang;
      nutSu.textContent = (dang ? "▸ " : "▾ ") + nutSu.getAttribute("data-nhan");
    }});
  }}
  window.__DAU_BAN__ = (function(){{
    var e = document.getElementById("dau-ban");
    return e ? (e.getAttribute("data-ban") || "") : "";
  }})();
  window.__SU_BAN__  = document.querySelectorAll("#su-ban tbody tr").length;

  window.__TUONG_OK__  = Object.keys(HS).length;
  window.__THE_DOM__   = document.querySelectorAll(".note").length;
  window.__O_BANG__    = document.querySelectorAll("#bang-chinh > .o-bang").length;
  window.__O_GIUA__    = (function(){{
    var ds = document.querySelectorAll("#bang-chinh > .o-bang");
    return (ds.length === 9 && ds[4]) ? ds[4].id : "";
  }})();
  window.__SO_NHOM__   = Object.keys(NHOM).length;
  window.__LOC_NHOM__  = locTheoNhom;
}})();
</script>
</body></html>
"""

    than_md5 = hashlib.md5(doc.encode("utf-8")).hexdigest()
    muc, ds_ban, ban_moi = ghi_dau_ban(than_md5, duong_json.name, ve_ra)
    assert doc.count(MOC_DAI_DAU) == 1, (
        f"MỐC DẢI DẤU xuất hiện {doc.count(MOC_DAI_DAU)} lần — phải ĐÚNG 1")
    doc = doc.replace(MOC_DAI_DAU, ve_dai_dau(muc, ds_ban, ten_site))

    duong_html.write_text(doc, encoding="utf-8")
    return {
        "tong_the": tong_the, "dem_the": len(the), "boi_so": boi_so, "the_moi": the_moi,
        "dem_o": dem_o, "tong_xanh": tong_xanh, "lech": canh_bao_lech, "ve_ra": ve_ra,
        "o_la": o_la, "bytes": len(doc.encode("utf-8")),
        "than_md5": than_md5, "ban": muc["ban"], "ban_moi": ban_moi, "so_ban": len(ds_ban),
    }


if __name__ == "__main__":
    if "--vai" in sys.argv:
        k = sys.argv.index("--vai")
        try:
            khoa, ten = sys.argv[k + 1].split("=", 1)
        except (IndexError, ValueError):
            raise SystemExit('dùng: --vai <soan|duyet|deploy|kiem>=<agent-id> [--ghi "..."]')
        ghi = ""
        if "--ghi" in sys.argv:
            ghi = sys.argv[sys.argv.index("--ghi") + 1]
        m = dong_dau_vai(khoa, ten, ghi)
        print(f"✅ đóng dấu {khoa} = {ten} vào bản {m.get('ban')} — dựng lại trang…")
        sys.argv = [a for i, a in enumerate(sys.argv)
                    if i not in {k, k + 1} and a != "--ghi" and a != ghi]

    j = pathlib.Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else JSON_MAC_DINH
    h = pathlib.Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else HTML_MAC_DINH
    kq = sinh(j, h)
    print(f"✅ SINH XONG -> {h}")
    print(f"   🏷  bản {kq['ban']} · {'ĐẺ MỤC MỚI (thân trang đã đổi)' if kq['ban_moi'] else 'thân trang không đổi -> không thêm mục vào sổ'}"
          f" · sổ có {kq['so_ban']} bản · md5 thân {kq['than_md5'][:12]}…")
    print(f"   thẻ VẼ RA TRÊN BẢNG: {kq['ve_ra']} · mảng «the» có: {kq['dem_the']} · "
          f"tong_the JSON khai: {kq['tong_the']} · mới {kq['the_moi']} · bồi số {kq['boi_so']} · "
          f"🟢 {kq['tong_xanh']} · {kq['bytes']} byte")
    if kq["ve_ra"] != kq["dem_the"]:
        print(f"🔴 MẤT THẺ: vẽ ra {kq['ve_ra']} nhưng dữ liệu có {kq['dem_the']} — không được phép xảy ra.")
    print("   ── bảng 3×3, thứ tự vẽ trái sang phải, trên xuống dưới ──")
    for i, k in enumerate(O_TRONG_BANG):
        dau = "⭐ GIỮA" if k == O_GIUA else "      "
        print(f"   {dau} [{i+1}] {k:24s} {kq['dem_o'].get(k, 0):3d} thẻ")
    for k in kq["o_la"]:
        print(f"   ⚠ Ô LẠ {k:18s} {kq['dem_o'][k]:3d} thẻ  (vẽ riêng ở bảng phụ dưới bảng chính)")
    if kq["lech"]:
        print("⚠ LỆCH:", "; ".join(kq["lech"]))
