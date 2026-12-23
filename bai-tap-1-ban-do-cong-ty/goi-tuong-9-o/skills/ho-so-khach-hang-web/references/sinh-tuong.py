#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sinh-tuong.py — SINH trang «BẢNG CUSTOMER WIKI 3×3» (tường sticky notes) TỪ JSON.

Bản dùng chung với lớp CLAUDE MASTER · dựa trên sinh-tuong.py v2.1 (30/11/2026)
📖 Luật gốc: skills/ho-so-khach-hang-web/SKILL.md mục «Luật hình hài tường 3×3»
📄 Dùng cho bộ bài tập CLAUDE MASTER (dữ liệu nằm trong thư mục dự án của học viên)

KHÔNG KHÔNG gõ tay HTML từng thẻ. Mẻ sau chỉ cần đổi đường JSON rồi chạy lại tệp này.
KHÔNG KHÔNG xoá thẻ — trang dựng từ dữ liệu, thẻ nào có trong JSON là có trên tường.

━━ v2.0 · BỐ CỤC BẢNG 3×3 (ô giữa là 01-WHO) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tham chiếu bố cục bảng giấy dán Value Proposition Canvas (bảng giấy dán) và chốt:
  · KHÔNG vẽ thành hình TRÒN  ·  KHÔNG cần nửa trái «Value proposition»
  · CHỈ dựng nửa phải «Customer profile», nhãn ghi «CUSTOMER WIKI»
  · MỘT tấm bảng chữ nhật bo góc chia 3×3, ô GIỮA là 01-WHO (thay khuôn mặt người ở tâm)
⇒ v1.0 xếp 9 DẢI dọc, thẻ 200×200 thẳng hàng như bảng tính. v2.0 dựng BẢNG.

CÁCH GIẢI BÀI 285 THẺ / 9 Ô (≈32 thẻ/ô) — chọn hướng (a), KHÔNG (b), KHÔNG (c). Lý do ở
mục «GIẢI BÀI 285 THẺ» trong hàm sinh().

━━ v2.1 · TRANG CHẠY ĐỘC LẬP + DẤU BẢN ━━━━━━━━━━━━━━━━━━━━━━
① KHÔNG còn thanh menu: gỡ khối <div id="bar"> và hai lời gọi /menu-data.js · /menu.js.
   CHỈ gỡ LỜI GỌI ở trang này — hai tệp .js là của CHUNG site, KHÔNG ĐỘNG VÀO.
   Khuôn CSS #bar/.mini vẫn để lại, và z-index 1100 của lớp mờ GIỮ NGUYÊN: lỗi
   «menu đè lớp mờ» nay KHÔNG xảy ra được nữa (KHÔNG còn menu), nhưng rào phải còn đó
   cho ngày có người nhúng menu lại.
② Dải dấu bản ở HÀNG ĐẦU trang + sổ lich-su-ban.json CHỈ THÊM.

⚖️ MÂU THUẪN MD5 — giải thế nào (số đo 25/8):
   Luật cũ: chạy lại phải ra trang y hệt. Dấu giờ thì mỗi lần một khác ⇒ nghe như
   phải bỏ một trong hai. KHÔNG phải bỏ — tách hai lớp:
     THÂN    = cả trang lúc dải dấu còn là MOC_DAI_DAU ⇒ KHÔNG chứa giờ ⇒ băm ổn định.
     DẢI DẤU = đọc lại từ SỔ, KHÔNG đọc đồng hồ.
   Giờ chỉ ĐÚC MỚI khi md5 THÂN đổi ⇒ chạy lại mà dữ liệu KHÔNG đổi thì dải dấu ra
   chuỗi y hệt ⇒ md5 CẢ TỆP y hệt. Luật cũ giữ nguyên 100%, KHÔNG phải nới.
   Đo: 4 lần chạy liền → f1d2fbdb272d878d8bd974e544662beb ×4, sổ đứng ở 1 mục.
   Hộp cát: bỏ 1 thẻ khỏi dữ liệu → đẻ bản 2, md5 đổi; chạy thêm 2 lần → vẫn 2 mục.

Chạy:  python3 sinh-tuong.py [duong-dan-json] [duong-dan-html-ra]
"""

import html
import json
import pathlib
import sys
import hashlib

HERE = pathlib.Path(__file__).resolve().parent
HOME = pathlib.Path.home()

JSON_MAC_DINH = HERE / "du-lieu-mau.json"
HTML_MAC_DINH = HERE / "index.html"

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

# THỨ TỰ VẼ TRÊN BẢNG = thứ tự đọc trái→phải, trên→dưới. Ô GIỮA (vị trí 5) là 01-WHO.
#     02-JOBS      | 03-PAINS          | 04-GAINS
#     05-TRIGGERS  | ⭐01-WHO (giữa)   | 06-OBJECTIONS
#     07-LANGUAGE  | 08-BUYING-JOURNEY | 09-VOICE-OF-CUSTOMER
# ⚠️ DOM đi theo đúng thứ tự này ⇒ thứ tự Tab của bàn phím = thứ tự mắt đọc.
#    Trên màn hẹp bảng xếp lại thành MỘT CỘT và ô WHO nhảy lên đầu bằng «order:-1».
O_TRONG_BANG = [
    "02-JOBS", "03-PAINS", "04-GAINS",
    "05-TRIGGERS", "01-WHO", "06-OBJECTIONS",
    "07-LANGUAGE", "08-BUYING-JOURNEY", "09-VOICE-OF-CUSTOMER",
]
O_GIUA = "01-WHO"

# 9 ô hợp lệ (KHÔNG dùng O_TRONG_BANG để kiểm — nó là thứ tự VẼ, KHÔNG phải danh sách hợp lệ)
CHIN_O = [(k, CAU_HOI[k]) for k in sorted(CAU_HOI)]

# tang → (lớp css, nhãn, chấm màu)  — 4 màu, KHÔNG chế màu mới
TANG = {
    "xanh": ("t-xanh", "🟢 khách nói",  "--green-bg"),
    "vang": ("t-vang", "🟡 mình suy",   "--amber-bg"),
    "do":   ("t-do",   "🔴 mình đoán",  "--red-bg"),
    "bui":  ("t-bui",  "🕸 bụi",        "--grey-bg"),
}

# Tầng KHÔNG nằm trong 4 tầng trên: KHÔNG sơn xám im lặng thành «bụi». Nền vẫn xám trung tính
# nhưng thêm viền đứt đỏ + nhãn «⚠ tầng lạ» — đây là DẤU LỖI DỮ LIỆU, KHÔNG phải màu tầng thứ 5.
TANG_LA_CLS = "t-bui t-la"
O_KHONG_GHI = "(KHÔNG GHI Ô)"

# chú giải 4 màu — câu mô tả ở đây, còn CON SỐ thì ĐẾM rồi mới in (KHÔNG đóng cứng)
CHU_GIAI = [
    ("xanh", "s-xanh", "🟢 xanh — khách nói", "Có người thật nói ra, truy ngược được về băng gỡ / bình luận / tin nhắn."),
    ("vang", "s-vang", "🟡 vàng — mình suy",  "Suy ra từ nội dung, hồ sơ hoặc trang bán — KHÔNG khách nào nói câu đó."),
    ("do",   "s-do",   "🔴 đỏ — mình đoán",   "Giả định trần, KHÔNG có nguồn nào đỡ. Ưu tiên đem đi kiểm trước."),
    ("bui",  "s-bui",  "🕸 xám — bụi",        "Thẻ cũ lâu KHÔNG được quét lại."),
]

E = lambda s: html.escape(str(s if s is not None else ""), quote=True)


def dang_the(ma: str):
    """Hình dáng một sticky note NEO THEO BĂM MÃ THẺ — cùng một thẻ luôn nằm y hệt,
    KHÔNG ngẫu nhiên lúc chạy (kẻo tường nhảy múa mỗi lần tải lại).

    Trả về (góc nghiêng, lệch ngang, lệch dọc, tầng đè).
    · góc ±4,5° — v1.0 để ±1,5° nên nhìn xa vẫn ra BẢNG TÍNH thẳng hàng răm rắp.
      bản 3×3: «nhìn xa phải ra một BỨC TƯỜNG GIẤY DÁN».
    · lệch ±4px + khe 4px ⇒ MÉP CHỒNG NHAU chút đỉnh, KHÔNG đủ để nuốt chữ
      (thẻ có đệm trong 8px nên phần chồng chỉ ăn vào lề trắng).
    · tầng đè 1–8 để chỗ chồng nhau trông như giấy xếp lớp thật, KHÔNG như lưới ô.
    """
    h = hashlib.md5(ma.encode("utf-8")).hexdigest()
    rot = round(-4.5 + (int(h[0:4], 16) % 901) * 0.01, 2)   # [-4.50 … +4.50]
    dx  = round(-4.0 + (int(h[4:8], 16) % 81) * 0.1, 1)     # [-4.0 … +4.0]
    dy  = round(-3.5 + (int(h[8:12], 16) % 71) * 0.1, 1)    # [-3.5 … +3.5]
    z   = 1 + int(h[12:14], 16) % 8                          # 1…8
    return rot, dx, dy, z


def ngay_vn(s: str) -> str:
    try:
        y, m, d = str(s).split("-")
        return f"{d}/{m}/{y}"
    except Exception:
        return str(s)


# ══ ② DẢI DẤU BẢN + SỔ LỊCH SỬ BẢN ═══════════════════════════════════════════
# NGƯỜI DỰNG: đóng cứng ở đây vì tệp này do một vai giữ. Bàn giao thì SỬA DÒNG NÀY.
NGUOI_DUNG = "hoc-vien"

# ── BỐN VAI (chuẩn web nội bộ §J1-v2, bản học viên) ──────────────────────
# Ô nào CHƯA có người làm thật thì để None ⇒ trang in «CHƯA», KHÔNG mượn tên ai.
# 🕳 Vì sao phải nói rõ: khuôn bốn ô tạo SỨC ÉP điền cho đủ, mà đường dễ nhất để
#    điền đủ lại là mượn dấu người khác. Khuôn thưởng cho việc nói dối thì phải
#    có sẵn một ô «CHƯA» hợp lệ để nói thật cũng dễ như nói dối.
VAI_THU_TU = ["soan", "duyet", "deploy", "kiem"]
VAI_NHAN   = {"soan":   ("✍️", "soạn"),
              "duyet":  ("🧐", "duyệt"),
              "deploy": ("🚚", "deploy"),
              "kiem":   ("✅", "kiểm")}
# Trạng thái THẬT của trang tường thẻ lúc dựng — sửa ở ĐÂY, KHÔNG gõ tay vào HTML.
VAI_MAC_DINH = {
    "soan":   {"ai": NGUOI_DUNG, "ghi": "dựng từ tệp JSON bằng bộ sinh này"},
    # vai này chưa có người duyệt ⇒ vai này CHƯA CÓ NGƯỜI. Điền tên = bịa dấu.
    "duyet":  {"ai": None, "ghi": "chờ chủ doanh nghiệp xem và duyệt"},
    # ⚠️ Câu trong "ghi" HIỆN LÊN MẶT TRANG cho người xem đọc ⇒ viết bằng tiếng người,
    #    KHÔNG dán lệnh dòng-lệnh vào đây (bản đầu 26/08 lỡ dán, người xem nhìn ra chữ
    #    «--vai deploy=<tên>» giữa dải dấu). Cách đóng dấu ghi ở __main__ phía dưới.
    "deploy": {"ai": None, "ghi": "bản này chưa được đẩy lên web"},
    "kiem":   {"ai": None, "ghi": "chưa ai đo trên bản web"},
}


def gio_may() -> str:
    """Giờ sinh từ máy tính học viên, dạng DD/MM/YYYY HH:MM.
    Lấy trực tiếp từ đồng hồ máy."""
    import datetime, os
    truoc = os.environ.get("TZ")
    # giữ múi giờ máy của học viên
    try:
        import time; time.tzset()
        return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    finally:
        if truoc is None: os.environ.pop("TZ", None)
        else: os.environ["TZ"] = truoc
        import time; time.tzset()

SO_BAN     = HERE / "lich-su-ban.json"

# Mốc thay chỗ cho dải dấu trong thân trang. Thân được BĂM khi mốc còn nguyên
# ⇒ dải dấu (thứ duy nhất mang giờ) NẰM NGOÀI phép băm. Xem «GIẢI MÂU THUẪN MD5».
MOC_DAI_DAU = "<!--◆DAI-DAU◆-->"


def doc_so_ban() -> dict:
    """Đọc sổ. Sổ hỏng/thiếu ⇒ trả sổ rỗng, KHÔNG ném — nhưng KÊU RA, KHÔNG nuốt im."""
    if not SO_BAN.exists():
        return {"ban": []}
    try:
        d = json.loads(SO_BAN.read_text(encoding="utf-8"))
    except Exception as e:                       # sổ rách
        print(f"⚠ SỔ BẢN đọc KHÔNG được ({e}) — lần chạy này ghi tiếp vào sổ MỚI, "
              f"bản cũ giữ nguyên ở {SO_BAN.name}.rach")
        SO_BAN.replace(SO_BAN.with_name(SO_BAN.name + ".rach"))
        return {"ban": []}
    if not isinstance(d.get("ban"), list):
        print("⚠ SỔ BẢN KHÔNG có mảng «ban» — coi như sổ rỗng.")
        d = {"ban": []}
    return d


def ghi_dau_ban(than_md5: str, nguon: str, so_the: int):
    """Quyết định lần chạy này có ĐẺ một bản mới hay KHÔNG.

    LUẬT: chỉ thêm mục khi md5 THÂN trang khác md5 THÂN của bản gần nhất.
    Chạy lại mà dữ liệu KHÔNG đổi ⇒ KHÔNG thêm mục (KHÔNG đẻ rác), và dải dấu lấy lại
    ĐÚNG mục cũ ⇒ trang ra md5 y hệt. KHÔNG ghi đè, KHÔNG xoá mục nào.
    """
    import datetime
    so = doc_so_ban()
    ds = so["ban"]
    cuoi = ds[-1] if ds else None

    if cuoi and cuoi.get("md5_than") == than_md5:
        return cuoi, ds, False                    # KHÔNG đổi gì ⇒ dùng lại bản cũ

    luc = datetime.datetime.now().astimezone()
    muc = {
        "ban":        (cuoi["ban"] + 1) if cuoi else 1,
        "luc":        luc.isoformat(timespec="seconds"),   # GIỜ LẤY TỪ MÁY lúc chạy
        "luc_doc":    luc.strftime("%H:%M %d/%m/%Y %Z").strip(),
        "nguoi_dung": NGUOI_DUNG,
        "md5_than":   than_md5,
        "nguon":      nguon,
        "so_the":     so_the,
        # §J1-v2: bốn vai đi theo TỪNG BẢN. Vai nào chưa có người thật thì ai=None.
        "vai": {
            "soan":   {"ai": NGUOI_DUNG, "luc": gio_may(),
                       "ghi": "dựng từ dữ liệu thẻ bằng bộ sinh này"},
            "duyet":  dict(VAI_MAC_DINH["duyet"]),
            "deploy": dict(VAI_MAC_DINH["deploy"]),
            "kiem":   dict(VAI_MAC_DINH["kiem"]),
        },
        "log": [f'{gio_may()} · soạn: dựng bản '
                f'{(cuoi["ban"] + 1) if cuoi else 1} · {so_the} thẻ · nguồn {nguon}'],
    }
    ds.append(muc)
    so["ban"] = ds
    so["ghi_chu"] = ("Sổ CHỈ THÊM. Mỗi mục = một lần THÂN trang thật sự đổi. "
                     "Chạy lại mà thân KHÔNG đổi thì KHÔNG thêm mục. KHÔNG sửa tay, KHÔNG xoá mục.")
    SO_BAN.write_text(json.dumps(so, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return muc, ds, True


def dong_dau_vai(khoa: str, ai: str, ghi: str = "") -> dict:
    """Đóng dấu MỘT bước (deploy / kiểm / duyệt) vào BẢN MỚI NHẤT.

    KHÔNG đẻ bản mới: ruột trang KHÔNG đổi, chỉ có thêm một người đi qua nó.
    Đẻ bản mới ở đây sẽ làm sổ lịch sử nói dối là trang đã đổi nội dung.
    Log CHỈ THÊM — KHÔNG hàm nào ở đây xoá được dòng cũ.
    """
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
    """Một ô vai. KHÔNG người thật ⇒ in «CHƯA» + lý do, KHÔNG bỏ ô, KHÔNG mượn tên."""
    icon, ten = VAI_NHAN[khoa]
    ai, luc = v.get("ai"), v.get("luc")
    # 🪤 Ô TRỐNG: lý do lấy theo HIỆN TRẠNG (VAI_MAC_DINH), KHÔNG lấy câu đã đóng
    #    băng trong sổ. Ca thật 26/08: sửa lời trong mã xong, mặt trang VẪN chữ cũ
    #    vì sổ giữ bản chép lúc tạo bản — mã đúng mà trang sai, và mọi phép đọc mã
    #    đều bảo đã sửa. «Vì sao ô này trống» là trạng thái ĐANG DIỄN RA, không phải
    #    một sự kiện lịch sử ⇒ không được đông cứng nó vào sổ.
    ghi = VAI_MAC_DINH.get(khoa, {}).get("ghi", "") if not ai else v.get("ghi", "")
    if not ai:
        return (f'<span class="vai chua">{icon} <b>{E(ten)}:</b> '
                f'<i>CHƯA</i>{" · " + E(ghi) if ghi else ""}</span>')
    return (f'<span class="vai">{icon} <b>{E(ten)}:</b> {E(ai)}'
            f'{" · " + E(luc) if luc else ""}</span>')


def ve_dai_dau(muc: dict, ds: list) -> str:
    """Dải dấu §J1-v2: BỐN VAI + giờ từng bước + nút «log ▾» mở nhật ký tại chỗ.

    Giữ nguyên bảng lịch sử bản (đã có từ v2) — nó trả lời câu KHÁC với log:
      · log các bước  = lần dựng NÀY đi qua tay ai, lúc nào
      · lịch sử bản   = trang đã đổi RUỘT bao nhiêu lần từ trước tới giờ
    Gộp hai thứ này làm một là mất một trong hai câu trả lời.
    """
    vai = muc.get("vai") or {}
    o_vai = " ".join(ve_mot_vai(k, vai.get(k) or VAI_MAC_DINH[k]) for k in VAI_THU_TU)

    # ── nhật ký các bước: máy ghi, người chỉ được THÊM ────────────────────────
    dong_log = muc.get("log") or []
    if not dong_log:
        dong_log = [f'{muc.get("luc_doc","")} · dựng bản {muc.get("ban","")} '
                    f'· {muc.get("so_the","")} thẻ · nguồn {muc.get("nguon","")}']
    log_txt = "\n".join(dong_log)

    # ── bảng lịch sử bản (giữ nguyên) ─────────────────────────────────────────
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
        # ← LỐI VỀ — nút quay về đầu trang.
        # Đặt ở DẢI DẤU chứ không trong thân trang: thân là thứ đem chiếu, dải dấu là thứ
        # người trong đội nhìn. Lý do đặt nút quay đầu trang: trang CÓ trong thực đơn chung,
        # nhưng khi đã đứng TRONG tường thì không có đường ra.
        # ⚠️ CỐ Ý đặt ở bản RIÊNG này, không ở khuôn chung dau_4vai.py — khuôn chung đang được
        #    3 bộ sinh của bộ sinh khác dùng, trong đó có BỘ CHIẾU. Gắn liên kết điều hướng vào
        #    khuôn chung là đẩy nó lên cả slide chiếu trước lớp. (Tôi đã sửa nhầm vào đó
        #    lúc 02:0x rồi hoàn nguyên — ghi lại để người sau không lặp.)
        f'<a href="#dau-ban" style="color:var(--navy2);text-decoration:none;'
        f'border-bottom:1px dotted var(--line);font-size:11px">↑ đầu trang</a>'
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
        f'mục mới chỉ sinh khi <b>thân trang</b> thật sự đổi; chạy lại mà KHÔNG đổi thì KHÔNG thêm mục.</p>'
        f'</div></div>')

def sinh(duong_json: pathlib.Path, duong_html: pathlib.Path) -> dict:
    d = json.loads(duong_json.read_text(encoding="utf-8"))
    the = d["the"]

    lan_chay   = d.get("lan_chay")
    ngay_chay  = d.get("ngay_chay", "")
    tong_the   = d.get("tong_the", len(the))
    the_moi    = d.get("the_moi_lan_nay", 0)
    canh_bao   = d.get("canh_bao", "")
    ty_le      = d.get("ty_le_tu_noi_dung_minh", "")
    viec       = d.get("viec_di_kiem", []) or []
    o_trong    = {x["o"]: x for x in (d.get("o_trong") or [])}
    phan_khuc  = d.get("phan_khuc", "")
    co_mau_ng  = d.get("co_mau_nguoi")

    # ── B = thẻ được BỒI SỐ: thẻ đã có từ mẻ trước mà mẻ này quét thấy lại ──────
    boi_so = sum(1 for c in the
                 if ngay_chay in (c.get("lan_thay") or []) and len(c.get("lan_thay") or []) > 1)

    # ── kiểm tính toàn vẹn: JSON tự khai vs thẻ đếm được ───────────────────────
    canh_bao_lech = []
    if tong_the != len(the):
        canh_bao_lech.append(f"tong_the={tong_the} nhưng mảng «the» có {len(the)} thẻ")
    # thẻ thiếu hẳn khoá «o»: KHÔNG để nó nổ KeyError, cũng KHÔNG để nó bốc hơi — dồn vào một ô lạ CÓ TÊN
    for c in the:
        if not c.get("o"):
            c["o"] = O_KHONG_GHI

    o_khai = d.get("o") or {}
    dem_o = {}
    for c in the:
        dem_o[c["o"]] = dem_o.get(c["o"], 0) + 1
    for k, v in o_khai.items():
        if v.get("so_the") != dem_o.get(k, 0):
            canh_bao_lech.append(f"{k}: JSON khai {v.get('so_the')} ≠ đếm được {dem_o.get(k,0)}")

    # 【3 · Ô LẠ】 thẻ mang mã ô KHÔNG nằm trong 9 ô: KHÔNG được rơi ra ngoài, KHÔNG được nuốt im.
    # Bảng 3×3 giữ ĐÚNG 9 ô (KHÔNG ô thứ 10 nhét vào bảng — vỡ hình 3×3), nên ô lạ được vẽ
    # thành BẢNG PHỤ ngay dưới bảng chính, có nhãn ⚠, và vẫn giữ dòng cảnh báo.
    o_la = sorted(set(dem_o) - set(CAU_HOI))
    if o_la:
        canh_bao_lech.append(
            "thẻ nằm ngoài 9 ô — ĐÃ VẼ RIÊNG ở bảng phụ «⚠ ô lạ» ngay dưới bảng chính, KHÔNG bị bỏ: "
            + ", ".join(f"{k} ({dem_o[k]} thẻ)" for k in o_la))

    # 【4 · TẦNG LẠ】 TANG.get(..., TANG["bui"]) sẽ sơn xám IM LẶNG. «bụi» KHÔNG trung tính —
    # nó là một LỜI KHẲNG ĐỊNH («thẻ cũ lâu KHÔNG được quét lại»). Dán nhãn đó cho thẻ chỉ thừa
    # MỘT DẤU CÁCH là nói sai về bằng chứng; lại kéo tụt số 🟢 và bật oan badge
    # «ô này KHÔNG có một chữ nào của khách». ⇒ tầng lạ phải KHAI RA, KHÔNG nuốt im.
    tang_la = {}
    for c in the:
        if c.get("tang") not in TANG:
            tang_la.setdefault(repr(c.get("tang")), []).append(str(c.get("ma", "?")))
    for t, ds_ma in sorted(tang_la.items()):
        canh_bao_lech.append(
            f"tầng lạ {t} — {len(ds_ma)} thẻ ({', '.join(ds_ma[:6])}"
            f"{'…' if len(ds_ma) > 6 else ''}): thẻ VẪN vẽ, nhưng KHÔNG được tính 🟢 "
            f"và KHÔNG được gọi là «bụi»")

    # đếm thẻ theo tầng — để chú giải 4 màu NÓI THEO SỐ ĐO 【5】
    dem_tang = {k: 0 for k in TANG}
    for c in the:
        if c.get("tang") in dem_tang:
            dem_tang[c["tang"]] += 1

    # ── xếp thẻ vào ô: theo MẬT ĐỘ (KHÔNG theo so_lan), thẻ «lat» xuống dưới ───────
    theo_o = {k: [] for k in CAU_HOI}
    for c in the:
        theo_o.setdefault(c["o"], []).append(c)
    for k in theo_o:
        theo_o[k].sort(key=lambda c: (
            1 if c.get("trang_thai") == "lat" else 0,
            -float(c.get("mat_do") or 0),
            -int(c.get("so_nguoi") or 0),
            -int(c.get("so_lan") or 0),
            c.get("ma", ""),
        ))

    ho_so = {}       # ma → hồ sơ đầy đủ cho ô nổi
    tong_xanh = 0
    ve_ra = 0        # SỐ THẺ THẬT SỰ VẼ RA — để đối chiếu với dòng đếm ở đầu trang

    def khoi_o(ma_o: str, la_o_la: bool) -> str:
        """Dựng MỘT ô của bảng. Dùng chung cho 9 ô chính và cho bảng phụ ô lạ —
        KHÔNG hai khuôn riêng, kẻo ô lạ lệch dần khỏi ô chính qua vài lần sửa."""
        nonlocal tong_xanh, ve_ra
        cau_hoi = CAU_HOI.get(ma_o, "⚠ ô này KHÔNG nằm trong 9 ô Customer Wiki")
        ds = theo_o.get(ma_o, [])
        n_xanh = sum(1 for c in ds if c.get("tang") == "xanh")
        tong_xanh += n_xanh
        khong_xanh = (n_xanh == 0)

        notes = []
        for c in ds:
            ma = c["ma"]
            t = c.get("tang")
            # 【4】 tầng lạ KHÔNG được lặng lẽ hoá thành «bụi» — nó mang nhãn LẠ và viền đứt đỏ
            if t in TANG:
                cls, nhan, _ = TANG[t]
                tg_cls = f"t-{t}"
            else:
                cls, nhan, tg_cls = TANG_LA_CLS, f"⚠ tầng lạ «{t}»", TANG_LA_CLS

            # 【6】 khoá dữ liệu tên là «nguyen_van» = TRÍCH NGUYÊN VĂN, KHÔNG có nghĩa «lời KHÁCH».
            # Chữ «lời khách» là một khẳng định về XUẤT XỨ mà chỉ TẦNG XANH mới đỡ nổi.
            # Đo trên mẻ 22/8: 132/285 thẻ (46%) đeo nhãn cũ trong khi tầng KHÔNG phải xanh
            # (131 vàng + 1 đỏ) — có thẻ đeo «nguyên văn lời khách» ngay cạnh badge «🟡 mình suy»,
            # lại có thẻ tầng ĐỎ mà lý do ghi rõ câu ấy do một agent VIẾT RA rồi gán cho người thật.
            # ⇒ Nhãn chỉ nói đúng thứ dữ liệu bảo đảm; «lời khách» CHỈ khi tầng là xanh.
            if not c.get("nguyen_van"):
                nhan_xx, xx_cls = "diễn giải lại", "nv"
            elif t == "xanh":
                nhan_xx, xx_cls = "nguyên văn lời khách", "nv nv-khach"
            else:
                nhan_xx, xx_cls = "trích nguyên văn · KHÔNG neo được vào người thật", "nv nv-canh"

            lat = c.get("trang_thai") == "lat"
            rot, dx, dy, z = dang_the(ma)
            ve_ra += 1
            notes.append(
                f'<button type="button" class="note {cls}{" lat" if lat else ""}" '
                f'data-ma="{E(ma)}" '
                f'style="--rot:{rot}deg;--dx:{dx}px;--dy:{dy}px;--z:{z}" '
                f'aria-haspopup="dialog" aria-label="Mở hồ sơ thẻ {E(ma)}">'
                f'<span class="chu">{E(c.get("chu"))}</span>'
                f'<span class="ngay">{E(ngay_vn(c.get("last_validated")))}</span>'
                f'</button>'
            )
            ho_so[ma] = {
                "ma": ma, "o": c.get("o"), "chu": c.get("chu"),
                "nguyen_van": bool(c.get("nguyen_van")),
                "tang": c.get("tang"), "nhan": nhan, "tang_cls": tg_cls,
                "nhan_xuat_xu": nhan_xx, "xuat_xu_cls": xx_cls,
                "ly_do_tang": c.get("ly_do_tang"),
                "so_lan": c.get("so_lan"), "so_nguoi": c.get("so_nguoi"),
                "mat_do": c.get("mat_do"), "co_mau": c.get("co_mau"),
                "da_dem": c.get("da_dem") or [],
                "last_validated": ngay_vn(c.get("last_validated")),
                "lan_thay": [ngay_vn(x) for x in (c.get("lan_thay") or [])],
                "nguon": c.get("nguon") or [],
                "trang_thai": c.get("trang_thai"),
                # thẻ nào đang đè lên nó (mẻ sau mới có; khoá nào có thì lấy khoá đó)
                "de_boi": c.get("de_boi") or c.get("lat_boi") or c.get("bi_de_boi") or c.get("thay_boi") or "",
            }

        if ds:
            than = f'<div class="pad">{"".join(notes)}</div>'
            # 【GIẢI BÀI 285 THẺ · đường thứ 2】 nút mở ô. KHÔNG ghi «còn N thẻ nữa» — số thẻ
            # thấy được phụ thuộc BỀ NGANG màn hình, máy sinh KHÔNG biết trước, nói ra là bịa.
            nut = (f'<button type="button" class="mo-o" data-n="{len(ds)}" aria-expanded="false" '
                   f'aria-label="Mở hết {len(ds)} thẻ của ô {E(ma_o)}">'
                   f'⤢ mở hết {len(ds)} thẻ</button>')
        else:
            than = ('<div class="pad pad-rong"><p class="o-rong">chưa có thẻ nào — đây là '
                    '<b>số đo</b>, KHÔNG phải lỗi. Ô trống nói rằng mẻ này KHÔNG moi được gì cho ô đó.</p></div>')
            nut = ""

        nx = o_trong.get(ma_o)
        nhan_xet = (f'<details class="nx"><summary>Nhận xét ô này (khoá <code>o_trong</code>)</summary>'
                    f'<p>{E(nx["nhan_xet"])}</p>'
                    f'<p class="nx-ghi">Con số trong nhận xét là số <b>trước khi gộp trùng</b> '
                    f'({nx.get("so_the")} thẻ bóc ra → {len(ds)} thẻ còn lại sau gộp).</p>'
                    f'</details>') if nx else ""

        canh_xanh = ('<span class="badge-0x">⚠ 0 thẻ 🟢 — ô này KHÔNG có một chữ nào của khách</span>'
                     if khong_xanh else "")
        canh_o_la = ('<span class="badge-la">⚠ Ô LẠ — thẻ này KHÔNG thuộc 9 ô Customer Wiki. '
                     'Vẽ ra đây để KHÔNG mất thẻ; sửa khoá <code>o</code> trong tệp dữ liệu.</span>'
                     if la_o_la else "")

        lop = "o-bang"
        if ma_o == O_GIUA:  lop += " o-giua"
        if khong_xanh:      lop += " o-0x"
        if la_o_la:         lop += " o-la"

        return f"""
<section class="{lop}" id="{E(ma_o)}">
  <div class="o-head">
    <h3 class="o-ten">{E(ma_o)}</h3>
    <p class="o-hoi">{E(cau_hoi)}</p>
    <p class="o-dem"><b>{len(ds)} thẻ</b> · <b>{n_xanh} 🟢</b></p>
    {canh_o_la}
    {canh_xanh}
    {nhan_xet}
  </div>
  {than}
  {nut}
</section>"""

    # ── BẢNG CHÍNH 3×3 — thứ tự vẽ = thứ tự đọc, ô giữa là 01-WHO ──────────────
    o_chinh_html = "".join(khoi_o(k, False) for k in O_TRONG_BANG)

    # ── BẢNG PHỤ cho ô lạ (thường rỗng) ───────────────────────────────────────
    bang_la_html = ""
    if o_la:
        bang_la_html = f"""
<section class="bang bang-phu">
  <div class="bang-top bang-top-la">
    <h2 class="ten">⚠ Ô LẠ — KHÔNG nằm trong 9 ô</h2>
    <span class="phu">{len(o_la)} mã ô lạ · thẻ VẪN vẽ ra đây để KHÔNG mất thẻ. Bảng 3×3 ở trên giữ đúng 9 ô.</span>
  </div>
  <div class="bang-luoi luoi-phu">{"".join(khoi_o(k, True) for k in o_la)}</div>
</section>"""

    # ── mảnh HTML rời ────────────────────────────────────────────────────────────
    dong_dem = (f'lần chạy thứ <b>{E(lan_chay)}</b> · <b>+{the_moi}</b> sticky note MỚI · '
                f'<b>{boi_so}</b> thẻ được BỒI SỐ · tổng <b>{tong_the}</b>')

    viec_html = "".join(f"<li>{E(v)}</li>" for v in viec)

    # 【5】 Dòng chú giải màu thứ 4 TRƯỚC ĐÂY đóng cứng câu «Mẻ này KHÔNG có thẻ nào ở tầng này».
    # Đó là câu DUY NHẤT trên trang KHÔNG suy từ dữ liệu — mẻ nào có thẻ bụi là nó nói dối về
    # chính bức tường đang đứng dưới nó. NAY: đếm rồi mới in, cho CẢ 4 tầng.
    legend_html = ""
    for k, sw, ten_tang, mo_ta in CHU_GIAI:
        n = dem_tang.get(k, 0)
        cau = ("Mẻ này KHÔNG có thẻ nào ở tầng này."
               if n == 0 else f"Mẻ này có <b>{n}</b> thẻ ở tầng này.")
        legend_html += (f'<div class="lg"><span class="sw {sw}"></span><span>'
                        f'<b>{ten_tang}</b><span>{mo_ta}</span>'
                        f'<span class="lg-dem">{cau}</span></span></div>')

    # 【4】 Thẻ tầng lạ cũng nằm trên nền xám. KHÔNG có dòng chú giải thì người xem đọc nó thành
    # «bụi» — đúng cái hiểu sai mà mục 【4】 đi chữa. Có thẻ tầng lạ thì PHẢI có dòng của nó.
    if tang_la:
        n_la = sum(len(v) for v in tang_la.values())
        ten_la = ", ".join(sorted(tang_la))
        legend_html += (f'<div class="lg"><span class="sw s-bui sw-la"></span><span>'
                        f'<b>⚠ tầng lạ — KHÔNG phải bụi</b>'
                        f'<span>Nền xám + <b>viền đứt đỏ</b>. Tầng ghi trong dữ liệu KHÔNG nằm trong '
                        f'4 tầng trên ({E(ten_la)}) nên máy KHÔNG dám gán nghĩa cho nó.</span>'
                        f'<span class="lg-dem">Mẻ này có <b>{n_la}</b> thẻ như vậy — '
                        f'KHÔNG được tính 🟢, KHÔNG được gọi là «bụi». Sửa khoá <code>tang</code> '
                        f'trong tệp dữ liệu.</span></span></div>')

    lech_html = ""
    if canh_bao_lech:
        lech_html = ('<div class="lech"><b>⚠ Lệch số giữa JSON tự khai và thẻ đếm được:</b><ul>'
                     + "".join(f"<li>{E(x)}</li>" for x in canh_bao_lech) + "</ul></div>")

    # 【BẪY NGỦ】 json.dumps KHÔNG thoát dấu nhỏ-hơn. Một thẻ chứa chuỗi đóng-thẻ-script sẽ CẮT ĐÔI
    # thẻ <script> ⇒ JSON.parse ném ⇒ 0 hồ sơ đọc được ⇒ KHÔNG ô nổi nào mở — mà tường vẫn vẽ đủ
    # thẻ, đủ 4 màu, nên liếc mắt nói ĐẠT. Thay "<" bằng <: JSON.parse đọc y hệt,
    # còn bộ đọc HTML KHÔNG còn thấy dấu nhỏ-hơn nào để cắt. KHÔNG BỎ dòng replace này.
    ho_so_json = json.dumps(ho_so, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    DAI_DAU = MOC_DAI_DAU     # ② thay bằng dải dấu THẬT sau khi băm THÂN
    doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>Bảng CUSTOMER WIKI 3×3 — tường sticky notes khách hàng | Tường khách hàng nội bộ</title>
<meta name="description" content="Trang nội bộ: {E(tong_the)} sticky note hiểu biết khách hàng trên một tấm bảng 3×3 Customer Wiki, ô giữa là WHO, mỗi thẻ một tầng bằng chứng và một hồ sơ nguồn truy ngược được.">
<style>
:root{{
  --navy:#183a63; --navy2:#21548c; --cream:#faf7f1; --paper:#fff; --ink:#26251f; --sub:#6c675e;
  --line:#e6ded0; --gold:#b3833f; --green:#2f8f5b; --green-bg:#e9f5ee; --red:#b5462f; --red-bg:#fbeee9;
  --blue-bg:#eaf1f9; --amber-bg:#fbf2df; --grey-bg:#eef1f5;
  --shadow:0 1px 3px rgba(30,26,20,.06),0 6px 20px rgba(30,26,20,.04);
  --the:124px;      /* cạnh một sticky note trên bảng */
  --dong:7;         /* số dòng chữ thấy được trên mặt thẻ */
  --cao-pad:430px;  /* chiều cao vùng dán trong một ô khi CHƯA mở hết */
}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--cream);color:var(--ink);font-family:-apple-system,system-ui,"Segoe UI","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased;line-height:1.6;}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px;}}
/* bảng rộng hơn phần chữ — 3 cột mới đủ chỗ cho giấy dán */
.wrap-bang{{max-width:1480px;margin:0 auto;padding:0 16px;}}

/* ── ② DẢI DẤU BẢN (log phiên bản) — hàng ĐẦU trang, chữ nhỏ, màu mờ ──
   KHÔNG tranh chỗ với nội dung: 11.5px, một dòng, nền gần như trùng nền trang.
   Phần bung ra (lịch sử các bản) mặc định ĐÓNG nên KHÔNG đẩy nội dung xuống. */
#dau-ban{{border-bottom:1px solid var(--line);background:rgba(250,247,241,.75);}}
#dau-ban .wrap{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;
  padding:5px 20px;font-size:11.5px;line-height:1.5;color:var(--sub);opacity:.78;}}
#dau-ban .wrap:hover{{opacity:1;}}
#dau-ban .v{{font:11px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--navy2);
  background:var(--grey-bg);border-radius:5px;padding:1px 7px;}}
#dau-ban .cach{{opacity:.45;}}
/* §J1-v2 — bốn vai + log bấm-mở. Ô «CHƯA» CỐ Ý để đọc được rõ như ô có tên:
   nếu «chưa ai duyệt» mà mờ hơn tên người thì mắt lướt qua, và khuôn lại
   thưởng cho việc điền bừa cho đủ ô. */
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

/* ── nav (đồng bộ trang anh em /noi-dung/ban-do-noi-dau/) ── */
#bar{{position:sticky;top:0;z-index:40;background:rgba(250,247,241,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);}}
#bar .wrap{{display:flex;align-items:center;gap:9px;padding:10px 20px;flex-wrap:wrap;}}
#bar b{{color:var(--navy);font-size:13.5px;margin-right:4px;}}
.mini{{font-size:12.5px;padding:6px 12px;border-radius:9px;border:1px solid var(--navy);background:#fff;color:var(--navy);cursor:pointer;font-weight:600;text-decoration:none;white-space:nowrap;}}
.mini:hover{{background:var(--navy);color:#fff;}} .mini.on{{background:var(--navy);color:#fff;}}

/* ── hero ── */
header.hero{{padding:34px 0 4px;text-align:center;}}
.kick{{display:inline-block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:700;margin-bottom:12px;}}
h1{{font-size:clamp(22px,4vw,34px);line-height:1.45;margin:0 0 14px;color:var(--navy);font-weight:800;}}
.lede{{font-size:clamp(14px,2vw,16.5px);color:var(--sub);max-width:820px;margin:0 auto;}}
.tag-int{{display:inline-block;margin-top:12px;font-size:12.5px;background:var(--grey-bg);color:var(--navy2);border:1px solid #ccdcef;border-radius:99px;padding:5px 14px;}}
.dem{{display:inline-block;margin-top:12px;font-size:14px;background:var(--blue-bg);color:var(--navy2);border:1px solid #ccdcef;border-radius:12px;padding:9px 16px;font-variant-numeric:tabular-nums;line-height:1.7;}}
.dem b{{color:var(--navy);}}

section{{padding:20px 0;}}

/* ── banner cảnh báo vòng tự tham chiếu — NGAY ĐẦU, KHÔNG cắt chữ ── */
.canhbao{{background:var(--red-bg);border:2px solid #e9b39f;border-left:6px solid var(--red);border-radius:14px;padding:16px 20px;margin:18px 0 0;font-size:13.5px;line-height:1.75;color:#5d2416;box-shadow:var(--shadow);}}
.canhbao .t{{display:block;font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#8a2e1a;margin-bottom:7px;}}
.tyle{{background:#fbfaf7;border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:0 12px 12px 0;padding:13px 17px;margin-top:12px;font-size:13px;line-height:1.75;color:var(--sub);}}
.tyle b{{color:var(--ink);}}
.lech{{background:var(--amber-bg);border:1.5px solid #ecd9a8;border-radius:12px;padding:12px 16px;margin-top:12px;font-size:13px;}}
.lech ul{{margin:6px 0 0;padding-left:18px;}}

/* ── chú giải 4 màu ── */
.legend{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:9px;margin-top:14px;}}
.lg{{display:flex;align-items:flex-start;gap:9px;padding:10px 12px;border-radius:10px;border:1px solid var(--line);background:#fbfaf7;font-size:13px;line-height:1.5;}}
.sw{{width:16px;height:16px;border-radius:5px;flex:none;margin-top:2px;border:1px solid rgba(0,0,0,.12);}}
.sw.s-xanh{{background:var(--green-bg);border-color:#8ecdaa;}} .sw.s-vang{{background:var(--amber-bg);border-color:#e3c374;}}
.sw.s-do{{background:var(--red-bg);border-color:#e9b39f;}}   .sw.s-bui{{background:var(--grey-bg);border-color:#c6cdd6;}}
.sw.sw-la{{border:2px dashed var(--red);}}
.lg b{{display:block;font-size:12.5px;}} .lg span{{color:var(--sub);font-size:12.5px;}}
.lg-dem{{display:block;margin-top:5px;font-size:12.5px;color:var(--navy2);font-variant-numeric:tabular-nums;}}

/* ══ TẤM BẢNG GIẤY DÁN ══════════════════════════════════════════════════════
   Ảnh mẫu mẫu là bảng giấy Value Proposition Canvas. chốt: KHÔNG hình TRÒN
   (chín múi tròn thì múi nào cũng hẹp, chữ KHÔNG đọc nổi), KHÔNG nửa trái «Value proposition».
   ⇒ MỘT tấm chữ nhật bo góc, kẻ 3×3 bằng ĐƯỜNG VIỀN như canvas vẽ tay. */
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
  border-right:1px solid #ded2bc;border-bottom:1px solid #ded2bc;scroll-margin-top:124px;}}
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

/* ── vùng dán trong một ô: cuộn được, mở bung được ─────────────────────────
   overflow-x:hidden — thẻ nghiêng + lệch KHÔNG được đội ngang ra ngoài mép ô
   (kiểm ⑥: bề ngang trang KHÔNG được nở ra trên màn 390px). */
.pad{{margin-top:9px;flex:1 1 auto;max-height:var(--cao-pad);overflow-y:auto;overflow-x:hidden;
  padding:10px 8px 14px;background:#fbf7ee;border:1px dashed #e2d7c2;border-radius:10px;
  display:flex;flex-wrap:wrap;gap:4px;align-content:flex-start;justify-content:center;
  overscroll-behavior:contain;scrollbar-width:thin;}}
.o-bang.mo .pad{{max-height:none;}}
.o-bang.mo{{--the:170px; --dong:9;}}
.o-bang.mo .note{{font-size:11.5px;}}
.pad-rong{{display:block;background:none;border:0;padding:0;}}
.o-rong{{margin:0;padding:20px 14px;border:2px dashed var(--line);border-radius:12px;background:#fbfaf7;color:var(--sub);font-size:12.5px;text-align:center;line-height:1.65;}}

.mo-o{{margin-top:9px;align-self:flex-start;font:inherit;font-size:12px;font-weight:700;color:var(--navy2);
  background:#fff;border:1px solid #ccdcef;border-radius:9px;padding:6px 12px;cursor:pointer;}}
.mo-o:hover{{background:var(--blue-bg);}}
.mo-o:focus-visible{{outline:2.5px solid var(--navy);outline-offset:2px;}}

/* ── sticky note: đều cỡ nhau, vuông như giấy thật ── */
.note{{position:relative;width:var(--the);height:var(--the);flex:0 0 var(--the);
  border:1px solid rgba(0,0,0,.09);border-radius:2px;padding:8px 8px 15px;text-align:left;
  font-family:inherit;font-size:10px;line-height:1.34;color:var(--ink);cursor:pointer;
  box-shadow:0 1px 2px rgba(30,26,20,.13),0 5px 12px rgba(30,26,20,.07);
  transform:translate(var(--dx,0),var(--dy,0)) rotate(var(--rot,0deg));
  transition:transform .12s ease,box-shadow .12s ease;display:block;overflow:hidden;
  z-index:var(--z,1);margin:-1px;}}
.note:hover,.note:focus-visible{{transform:translate(var(--dx,0),var(--dy,0)) rotate(var(--rot,0deg)) translateY(-3px) scale(1.06);
  z-index:60;box-shadow:0 3px 8px rgba(30,26,20,.14),0 16px 34px rgba(30,26,20,.14);outline:none;}}
.note:focus-visible{{outline:2.5px solid var(--navy);outline-offset:2px;}}
/* max-height = lưới chắn CỨNG: 8px đệm trên + 15px dải ngày = 23px. Số dòng đặt sai cỡ nào
   thì chữ cũng KHÔNG bò được xuống chỗ ngày. Đã cắn thật 25/8 ở màn 390: --dong:7 trên thẻ 100px
   ⇒ 94px chữ nhét vào 77px ⇒ chữ ĐÈ LÊN ngày. Số đo bắt được KHÔNG phải phép kiểm, mà là MẮT. */
.note .chu{{display:-webkit-box;-webkit-line-clamp:var(--dong);-webkit-box-orient:vertical;overflow:hidden;
  max-height:calc(var(--the) - 23px);}}
/* ngày ở đáy: 9px, đục ~45%, cố ý khó đọc — ĐÚNG MỘT ngày (last_validated) */
.note .ngay{{position:absolute;bottom:4px;left:8px;right:8px;font-size:9px;opacity:.45;letter-spacing:.02em;font-variant-numeric:tabular-nums;}}
.note.t-xanh{{background:var(--green-bg);}} .note.t-vang{{background:var(--amber-bg);}}
.note.t-do{{background:var(--red-bg);}}     .note.t-bui{{background:var(--grey-bg);}}
.note.lat{{opacity:.55;}} .note.lat .chu{{text-decoration:line-through;}}
/* 【4】 dấu TẦNG LẠ — KHÔNG phải màu tầng thứ 5, chỉ là viền báo lỗi dữ liệu trên nền xám trung tính */
.note.t-la{{outline:2px dashed var(--red);outline-offset:-4px;}}

/* ── ô nổi ── */
/* z-index 1100: menu chung của site có .top-nav z-index:1000 và .round-sidebar z-index:900.
   Để 200 thì hai thứ đó nằm TRÊN lớp mờ và ăn trọn cú bấm — đo 1400×900: 24/64 điểm dò
   KHÔNG đóng được ô nổi, 17 điểm rơi trúng liên kết. KHÔNG HẠ số này xuống dưới 1000. */
.man{{position:fixed;inset:0;z-index:1100;background:rgba(24,26,30,.42);backdrop-filter:blur(2px);
  display:flex;align-items:center;justify-content:center;padding:22px;}}
.man[hidden]{{display:none;}}
.onoi{{background:var(--paper);border:1px solid var(--line);border-radius:16px;box-shadow:0 24px 60px rgba(20,18,14,.28);
  max-width:660px;width:100%;max-height:86vh;overflow-y:auto;padding:24px 26px;}}
.onoi .top{{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin-bottom:12px;}}
.onoi .ma{{font:11.5px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--grey-bg);color:var(--navy2);border-radius:6px;padding:2px 9px;}}
.onoi .tg{{font-size:12px;font-weight:800;border-radius:99px;padding:3px 11px;border:1px solid rgba(0,0,0,.10);}}
.tg.t-xanh{{background:var(--green-bg);color:#1f6b42;}} .tg.t-vang{{background:var(--amber-bg);color:#8a6414;}}
.tg.t-do{{background:var(--red-bg);color:#8a2e1a;}}      .tg.t-bui{{background:var(--grey-bg);color:var(--navy2);}}
.onoi .nv{{font-size:12px;border-radius:99px;padding:3px 11px;background:var(--blue-bg);color:var(--navy2);border:1px solid #ccdcef;}}
/* 【6】 «lời khách» CHỈ khi tầng xanh; trích nguyên văn mà KHÔNG neo được vào người thật thì báo vàng */
.onoi .nv-khach{{background:var(--green-bg);color:#1f6b42;border-color:#8ecdaa;}}
.onoi .nv-canh{{background:var(--amber-bg);color:#8a6414;border-color:#e3c374;}}
.tg.t-la{{outline:2px dashed var(--red);outline-offset:1px;}}
.onoi .x{{margin-left:auto;border:1px solid var(--line);background:#fff;color:var(--sub);border-radius:8px;padding:4px 11px;font:inherit;font-size:12.5px;cursor:pointer;}}
.onoi h3{{margin:0 0 14px;font-size:17px;line-height:1.6;color:var(--ink);font-weight:700;}}
.onoi .ly{{background:#fbfaf7;border-left:3px solid var(--gold);border-radius:0 10px 10px 0;padding:10px 14px;font-size:13px;color:var(--sub);line-height:1.7;margin-bottom:14px;}}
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
  :root{{--the:112px;--dong:6;--cao-pad:380px;}}
  #bang-chinh{{grid-template-columns:repeat(2,minmax(0,1fr));}}
  #bang-chinh>.o-bang:nth-child(3n){{border-right:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:nth-child(2n){{border-right:0;}}
  #bang-chinh>.o-bang:nth-last-child(-n+3){{border-bottom:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:last-child{{border-bottom:0;}}
}}
@media(max-width:640px){{
  .wrap{{padding:0 14px;}} .wrap-bang{{padding:0 10px;}}
  #bar .wrap{{gap:6px;padding:9px 14px;}} #bar b{{width:100%;margin-bottom:2px;}}
  header.hero{{padding:24px 0 4px;}}
  :root{{--the:100px;--dong:5;--cao-pad:340px;}}
  .bang{{border-radius:16px;}}
  #bang-chinh{{grid-template-columns:minmax(0,1fr);}}
  #bang-chinh>.o-bang{{border-right:0;border-bottom:1px solid #ded2bc;}}
  #bang-chinh>.o-bang:last-child{{border-bottom:0;}}
  /* ô WHO nhảy lên ĐẦU cột — người ở giữa vẫn là thứ đọc trước */
  #bang-chinh>.o-giua{{order:-1;border-top:0;}}
  .bang-top{{padding:13px 15px;}} .bang-top .mo-tat{{margin-left:0;}}
  .o-bang.mo{{--the:150px;--dong:8;}}
  .onoi{{padding:18px 16px;}}
}}
@media(prefers-reduced-motion:reduce){{ .note{{transition:none;}} }}
@media print{{ .pad{{max-height:none!important;overflow:visible!important;}} .mo-o,.mo-tat{{display:none;}} }}
</style>
</head>
<body>

<!-- Trang chạy độc lập, không nhúng thanh menu ngoài.
     Khuôn CSS #bar/.mini vẫn để nguyên phía trên — ai nhúng menu lại thì KHÔNG phải dựng lại. -->
{DAI_DAU}

<header class="hero"><div class="wrap">
  <span class="kick">Customer Wiki · bảng giấy dán 3×3 · mẻ {E(ngay_vn(ngay_chay))}</span>
  <h1>Tường khách hàng — {E(tong_the)} mẩu hiểu biết, mỗi mẩu một tầng bằng chứng</h1>
  <p class="lede">Phân khúc: <b>{E(phan_khuc)}</b>. Mặt thẻ chỉ mang câu chữ + màu tầng + ngày xác nhận gần nhất;
     toàn bộ hồ sơ (số lần · đầu người · mật độ · nguồn truy ngược · các lần quét) nằm sau <b>một cú bấm</b> vào thẻ.</p>
  <p class="dem">{dong_dem}</p><br>
  <span class="tag-int">Tệp này nằm trên máy bạn, có lời khách thật · không đưa lên mạng</span>
</div></header>

<div class="wrap">
  <div class="canhbao">
    <span class="t">⚠ Cảnh báo vòng tự tham chiếu — đọc trước khi dùng tường này</span>
    {E(canh_bao)}
  </div>
  <div class="tyle"><b>Tỉ lệ đến từ nội dung của chính mình:</b> {E(ty_le)}</div>
  {lech_html}

  <div class="legend">{legend_html}</div>

  <p class="lede" style="margin-top:14px;font-size:13px;text-align:left">
    Cỡ mẫu người thật của mẻ này: <b>{E(co_mau_ng)} người</b> · thẻ 🟢 trên toàn tường: <b>{tong_xanh}</b>.
    Thẻ bị lật (<code>trang_thai=lat</code>) KHÔNG bị xoá — nó nằm lại, gạch ngang chữ, mờ đi.
  </p>
</div>

<div class="wrap-bang">
<section class="bang">
  <div class="bang-top">
    <h2 class="ten">CUSTOMER WIKI</h2>
    <span class="phu">Chín vùng dán · ⭐ ô GIỮA là <b>01-WHO</b> — người ở giữa, mọi hiểu biết vây quanh.<br>
      Vùng dán nào dày quá thì <b>cuộn trong ô</b>, hoặc bấm <b>⤢ mở hết</b> để ô bung ra hết chiều cao.</span>
    <button type="button" class="mo-tat" id="mo-tat" aria-expanded="false">⤢ mở hết cả 9 ô ({tong_the} thẻ)</button>
  </div>
  <div class="bang-luoi" id="bang-chinh">{o_chinh_html}</div>
</section>
{bang_la_html}
</div>

<div class="wrap">
  <section>
    <h2 class="muc">Ba việc đi kiểm — thứ tự theo giá phải trả</h2>
    <p class="ghi-muc">Lấy nguyên khoá <code>viec_di_kiem</code> trong tệp dữ liệu.</p>
    <ol class="viec">{viec_html}</ol>
  </section>
</div>

<div class="man" id="man" hidden>
  <div class="onoi" id="onoi" role="dialog" aria-modal="true" aria-labelledby="onoi-chu" tabindex="-1"></div>
</div>

<footer><div class="wrap">
  Trang sinh bằng máy từ <code>{E(duong_json.name)}</code> — KHÔNG gõ tay HTML từng thẻ.
  Muốn cập nhật tường, quay lại phiên Claude đang làm bài và nói: «Cập nhật tường từ dữ liệu mới giúp tôi».<br>
  KHÔNG BAO GIỜ XOÁ THẺ — sai thì lật, KHÔNG xoá. Mẻ sau chỉ dán thêm và bồi số.
</div></footer>

<script id="ho-so" type="application/json">{ho_so_json}</script>
<script>
(function(){{
  "use strict";
  var HS = JSON.parse(document.getElementById("ho-so").textContent);
  var man = document.getElementById("man"), onoi = document.getElementById("onoi"), truoc = null;

  function esc(s){{ var t=document.createElement("span"); t.textContent = (s==null?"":String(s)); return t.innerHTML; }}
  function ds(arr, rong){{
    if(!arr || !arr.length) return '<p style="color:#6c675e;font-size:13px;margin:0">'+rong+'</p>';
    return "<ul>"+arr.map(function(x){{return "<li>"+esc(x)+"</li>";}}).join("")+"</ul>";
  }}

  function mo(ma){{
    var c = HS[ma]; if(!c) return;
    var md = (c.mat_do===null||c.mat_do===undefined) ? "—" : c.mat_do;
    var lat = c.trang_thai === "lat";
    onoi.innerHTML =
      '<div class="top">'
      + '<span class="ma">'+esc(c.ma)+'</span>'
      + '<span class="tg '+esc(c.tang_cls)+'">'+esc(c.nhan)+'</span>'
      + '<span class="nv">'+esc(c.o)+'</span>'
      + '<span class="'+esc(c.xuat_xu_cls)+'">'+esc(c.nhan_xuat_xu)+'</span>'
      + '<button type="button" class="x" id="dong">Đóng · Esc</button>'
      + '</div>'
      + (lat ? '<div class="lat-canh"><b>Thẻ đã bị LẬT</b> — KHÔNG xoá, nằm lại làm dấu.'
               + (c.de_boi ? ' Thẻ đang đè lên nó: <code>'+esc(c.de_boi)+'</code>' : ' (KHÔNG ghi thẻ nào đè lên)') + '</div>' : '')
      + '<h3 id="onoi-chu">'+esc(c.chu)+'</h3>'
      + '<div class="ly"><b>Vì sao gắn tầng '+esc(c.nhan)+':</b> '+esc(c.ly_do_tang)+'</div>'
      + '<div class="so">'
      +   '<div><k>số lần</k><v>'+esc(c.so_lan)+'</v></div>'
      +   '<div><k>đầu người</k><v>'+esc(c.so_nguoi)+'</v></div>'
      +   '<div><k>mật độ</k><v>'+esc(md)+'</v><small>cỡ mẫu '+esc(c.co_mau)+' người</small></div>'
      + '</div>'
      + '<p class="kh">Các lần quét thấy</p>'
      + '<div class="ngayds">'+(c.lan_thay.length ? c.lan_thay.map(function(d){{return "<span>"+esc(d)+"</span>";}}).join("")
            : '<span>KHÔNG ghi lần quét nào</span>')+'</div>'
      + '<p class="kh">Nguồn — mỗi dòng một chỗ</p>'+ds(c.nguon, "KHÔNG có nguồn nào ghi lại.")
      + '<p class="kh">Mã người đã đếm (KHÔNG tên — chỉ để KHÔNG đếm trùng ở mẻ sau)</p>'
      + ds(c.da_dem, "KHÔNG mã người nào — thẻ này KHÔNG đếm từ đầu người.")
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

  /* ── mở / thu một ô ─────────────────────────────────────────────────────
     Đường thứ hai để tới mọi thẻ trong ô (đường thứ nhất: cuộn trong ô;
     đường thứ ba: Tab bàn phím — thẻ nào cũng là <button> nên trình duyệt
     tự cuộn nó vào tầm mắt). KHÔNG có thẻ nào bị giấu đi. */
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
    var b = e.target.closest(".mo-o");
    if(b){{ var o = b.closest(".o-bang"); if(o) dat(o, !o.classList.contains("mo")); return; }}
    if(nutTat && e.target.closest("#mo-tat")){{ motAt(nutTat.getAttribute("aria-expanded") !== "true"); return; }}
    var n = e.target.closest(".note");
    if(n){{ mo(n.getAttribute("data-ma")); return; }}
    if(e.target === man) dong();            // bấm ra ngoài thì đóng
  }});
  document.addEventListener("keydown", function(e){{
    if(e.key === "Escape") dong();          // Esc thì đóng
  }});

  // ── ② nút bung LỊCH SỬ CÁC BẢN ở dải dấu đầu trang ──
  // KHÔNG dùng chung hàm dong() của ô nổi: Esc phải đóng Ô NỔI, KHÔNG đóng ké dải sử.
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

  // móc cho phép kiểm render — đếm trên DOM ĐÃ VẼ, KHÔNG đếm chuỗi trong tệp
  window.__TUONG_OK__  = Object.keys(HS).length;
  window.__THE_DOM__   = document.querySelectorAll(".note").length;
  window.__O_BANG__    = document.querySelectorAll("#bang-chinh > .o-bang").length;
  window.__O_GIUA__    = (function(){{
    var ds = document.querySelectorAll("#bang-chinh > .o-bang");
    return (ds.length === 9 && ds[4]) ? ds[4].id : "";
  }})();
}})();
</script>
<!-- KHÔNG /menu-data.js và /menu.js: trang ĐỘC LẬP ⇒ KHÔNG gọi.
     Hai tệp đó là của CHUNG site, trang khác đang dùng — chỉ gỡ LỜI GỌI ở đây, KHÔNG đụng tệp. -->
</body></html>
"""

    # ══ ② GIẢI MÂU THUẪN MD5 ═════════════════════════════════════════════════
    # Luật cũ của skill: chạy lại phải ra trang Y HỆT (KHÔNG để tường nhảy múa).
    # Dấu giờ thì mỗi lần chạy một khác ⇒ nghe như phải bỏ một trong hai.
    # KHÔNG phải bỏ. Tách làm hai lớp:
    #   THÂN  = toàn bộ trang lúc dải dấu còn là MỐC ⇒ KHÔNG chứa giờ nào ⇒ băm ỔN ĐỊNH.
    #   DẢI DẤU = lấy lại từ SỔ, KHÔNG lấy từ đồng hồ lúc chạy.
    # Giờ chỉ được ĐÚC MỚI khi md5 THÂN đổi. Thân KHÔNG đổi ⇒ dùng lại mục cũ trong sổ
    # ⇒ dải dấu ra chuỗi y hệt ⇒ md5 CẢ TỆP cũng y hệt.
    # ⇒ luật cũ GIỮ NGUYÊN 100%, KHÔNG phải nới. Đây là hướng (a), KHÔNG (b) KHÔNG (c):
    #   KHÔNG (b) lấy giờ tệp dữ liệu: nói dối «ai dựng lúc nào» — sửa khuôn trang mà
    #          KHÔNG đụng dữ liệu thì dấu giờ đứng im, đúng lúc cần nó động nhất.
    #   KHÔNG (c) nới luật cho dải dấu được khác: mất luôn phép kiểm rẻ nhất còn lại
    #          («chạy lại, md5 y hệt»), đổi một phép đo chắc lấy một dòng chữ.
    than_md5 = hashlib.md5(doc.encode("utf-8")).hexdigest()
    muc, ds_ban, ban_moi = ghi_dau_ban(than_md5, duong_json.name, ve_ra)
    assert doc.count(MOC_DAI_DAU) == 1, (
        f"KHÔNG MỐC DẢI DẤU xuất hiện {doc.count(MOC_DAI_DAU)} lần — phải ĐÚNG 1")
    doc = doc.replace(MOC_DAI_DAU, ve_dai_dau(muc, ds_ban))

    duong_html.write_text(doc, encoding="utf-8")
    return {
        "tong_the": tong_the, "dem_the": len(the), "boi_so": boi_so, "the_moi": the_moi,
        "dem_o": dem_o, "tong_xanh": tong_xanh, "lech": canh_bao_lech, "ve_ra": ve_ra,
        "o_la": o_la, "bytes": len(doc.encode("utf-8")),
        "than_md5": than_md5, "ban": muc["ban"], "ban_moi": ban_moi, "so_ban": len(ds_ban),
    }


if __name__ == "__main__":
    # Đóng dấu MỘT bước rồi dựng lại trang (ruột KHÔNG đổi ⇒ KHÔNG đẻ bản mới):
    #   python3 sinh-tuong.py --vai deploy=hoc-vien --ghi "lượt #212 · md5 khớp"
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
    print(f"✅ SINH XONG → {h}")
    print(f"   🏷  bản {kq['ban']} · {'ĐẺ MỤC MỚI (thân trang đã đổi)' if kq['ban_moi'] else 'thân trang KHÔNG đổi ⇒ KHÔNG thêm mục vào sổ'}"
          f" · sổ có {kq['so_ban']} bản · md5 thân {kq['than_md5'][:12]}…")
    print(f"   thẻ VẼ RA TRÊN BẢNG: {kq['ve_ra']} · mảng «the» có: {kq['dem_the']} · "
          f"tong_the JSON khai: {kq['tong_the']} · mới {kq['the_moi']} · bồi số {kq['boi_so']} · "
          f"🟢 {kq['tong_xanh']} · {kq['bytes']} byte")
    if kq["ve_ra"] != kq["dem_the"]:
        print(f"🔴 MẤT THẺ: vẽ ra {kq['ve_ra']} nhưng dữ liệu có {kq['dem_the']} — KHÔNG được phép xảy ra.")
    print("   ── bảng 3×3, thứ tự vẽ trái→phải trên→dưới ──")
    for i, k in enumerate(O_TRONG_BANG):
        dau = "⭐ GIỮA" if k == O_GIUA else "      "
        print(f"   {dau} [{i+1}] {k:24s} {kq['dem_o'].get(k, 0):3d} thẻ")
    for k in kq["o_la"]:
        print(f"   ⚠ Ô LẠ {k:18s} {kq['dem_o'][k]:3d} thẻ  ← vẽ riêng ở bảng phụ dưới bảng chính")
    if kq["lech"]:
        print("⚠ LỆCH:", "; ".join(kq["lech"]))
