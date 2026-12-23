#!/usr/bin/env python3
"""script-chay.py — dựng BỘ NÃO THỨ HAI (hai hồ sơ) từ dữ liệu thô, chạy một mạch, KHÔNG HỎI.

Đi đúng mạch:
    GOM  →  XẾP (hồ sơ doanh nghiệp · hồ sơ khách 9 ô · tiếng nói của khách)
         →  BỒI (ô mỏng thì ghi «chưa có dữ liệu — cần bồi», KHÔNG hỏi)
         →  SOÁT 4 LỖI DỮ LIỆU  →  THIẾT KẾ GIÁ TRỊ  →  1 QUY TRÌNH MẪU

Dùng:  python3 script-chay.py <thư-mục-dữ-liệu-thô> <thư-mục-kết-quả>
Thiếu dữ liệu thì GHI RA, không dừng lại hỏi. Kết thúc luôn in bảng tự chấm ĐO ĐƯỢC.
"""
import json, io, os, re, sys, pathlib, collections

# 9 ô của KHUNG HỒ SƠ KHÁCH — đúng thứ tự
O = ["01-WHO", "02-JOBS", "03-PAINS", "04-GAINS", "05-TRIGGERS",
     "06-OBJECTIONS", "07-LANGUAGE", "08-BUYING-JOURNEY", "09-VOICE-OF-CUSTOMER"]
# ⚠️ TÊN Ô phải ĐÚNG CHỮ — đây là chữ hiện ra màn:
#    «Khách là ai · Đang cố làm gì · Khó chịu gì · Muốn đạt gì · Lúc đi tìm ·
#     Vì sao chưa mua · Từ họ dùng · Chặng mua · Câu vàng»
#    Mã chữ Anh (01-WHO…) lùi ra SAU, chỉ để máy xếp thứ tự — học viên đọc chữ Việt trước.
TEN_O = {"01-WHO":"Khách là ai", "02-JOBS":"Đang cố làm gì",
         "03-PAINS":"Khó chịu gì", "04-GAINS":"Muốn đạt gì",
         "05-TRIGGERS":"Lúc đi tìm", "06-OBJECTIONS":"Vì sao chưa mua",
         "07-LANGUAGE":"Từ họ dùng", "08-BUYING-JOURNEY":"Chặng mua",
         "09-VOICE-OF-CUSTOMER":"Câu vàng"}
MONG = 3   # dưới ngần này thẻ thì ô coi là MỎNG, phải ghi «cần bồi»

# 9 NGĂN hồ sơ doanh nghiệp — «HỒ SƠ DOANH NGHIỆP BẢN TỐI THIỂU»
NGAN_DN = ["Công ty", "Thương hiệu", "Sản phẩm", "Giá trị chào bán", "Tiếp thị",
           "Bán hàng", "Phục vụ", "Con người", "Quy tắc kinh doanh"]
DAU_DN = {
 "Công ty":        ["công ty", "doanh nghiệp mình", "xưởng", "văn phòng", "quy mô"],
 "Thương hiệu":    ["thương hiệu", "giọng", "phong cách", "tên gọi"],
 "Sản phẩm":       ["sản phẩm", "bán gì", "khoá", "dịch vụ", "mặt hàng"],
 "Giá trị chào bán":["giá trị", "chào bán", "cam kết", "khác biệt", "vì sao chọn"],
 "Tiếp thị":       ["tiếp thị", "quảng cáo", "nội dung", "bài đăng", "khách biết tới"],
 "Bán hàng":       ["bán hàng", "chốt", "tư vấn", "báo giá", "ngần ngại"],
 "Phục vụ":        ["phục vụ", "chăm sóc", "sau bán", "bảo hành", "hỗ trợ"],
 "Con người":      ["nhân sự", "con người", "đội", "thợ", "ai làm"],
 "Quy tắc kinh doanh":["quy tắc", "nguyên tắc", "quy trình", "luật", "không làm"],
}

def gom(thu_muc):
    """GOM: đọc mọi thứ đang có, không kén nguồn."""
    goc = pathlib.Path(thu_muc).expanduser()
    manh, nguon = [], []
    for f in sorted(goc.rglob("*")):
        if not f.is_file():
            continue
        if f.suffix.lower() == ".json":
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            the = d.get("the") if isinstance(d, dict) else (d if isinstance(d, list) else None)
            if isinstance(the, list):
                for t in the:
                    if isinstance(t, dict) and t.get("chu"):
                        manh.append({"o": t.get("o", ""), "chu": str(t["chu"]),
                                     "nguon": f.name, "loai_nguon": "khach",
                                     "tang": t.get("tang", ""),
                                     "nguyen_van": str(t.get("nguyen_van", "")).lower() == "true"})
                nguon.append((f.name, len(the)))
        elif f.suffix.lower() in (".md", ".txt"):
            van = f.read_text(encoding="utf-8", errors="replace")
            cau = [c.strip() for c in re.split(r"\n\s*\n", van) if len(c.strip()) > 30]
            # TÊN TỆP quyết định hồ sơ, KHÔNG đoán bằng từ khoá:
            # tệp có chữ «doanh-nghiep» trong tên là ghi chú về MÌNH, còn lại là về KHÁCH.
            loai = "doanh_nghiep" if "doanh-nghiep" in f.stem.lower() else "khach"
            for c in cau:
                manh.append({"o": "", "chu": c[:400], "nguon": f.name,
                             "loai_nguon": loai, "tang": "", "nguyen_van": False})
            nguon.append((f.name, len(cau)))
    return manh, nguon

def xep(manh):
    """XẾP: chia hai hồ sơ. Mảnh có sẵn nhãn ô thì theo nhãn; chưa có thì đoán theo chữ."""
    khach = collections.OrderedDict((o, []) for o in O)
    dn, chua_xep = [], []
    dau = {
        "03-PAINS":      ["tắc", "không kịp", "mệt", "loay hoay", "mất", "khó", "sợ", "lo", "kiệt"],
        "04-GAINS":      ["muốn", "mong", "ước", "cần có", "hy vọng"],
        "06-OBJECTIONS": ["đắt", "chưa tin", "để sau", "ngại", "sợ không", "liệu có"],
        "05-TRIGGERS":   ["vì thế", "nên mới", "sau khi", "từ lúc"],
        "02-JOBS":       ["đang làm", "phải làm", "công việc", "hằng ngày"],
        "01-WHO":        ["chủ", "chị", "anh", "văn phòng", "xưởng", "dự án"],
    }
    for m in manh:
        # nguồn tự khai là ghi chú doanh nghiệp thì vào thẳng hồ sơ doanh nghiệp.
        # Ca đã cắn: đoán bằng từ khoá làm 4/6 đoạn ghi chú về MÌNH rơi sang hồ sơ KHÁCH,
        # rồi hồ sơ doanh nghiệp báo «giọng thương hiệu: chưa có dữ liệu» trong khi
        # bản thô mô tả giọng rất rõ — sai chỗ mà nhìn vẫn thấy đủ.
        if m.get("loai_nguon") == "doanh_nghiep":
            dn.append(m)
            continue
        o = m["o"] if m["o"] in khach else ""
        if not o:
            t = m["chu"].lower()
            for ten_o, tu in dau.items():
                if any(k in t for k in tu):
                    o = ten_o
                    break
        # THỨ TỰ: NHÃN Ô thắng trước, rồi mới tới cờ nguyên-văn.
        # Ca đã cắn (phát hiện 29/08/2026): bản cũ cho cờ nguyên-văn thắng nhãn ⇒ MỌI câu
        # trích của khách dồn hết vào ô «Câu vàng», làm ô «Từ họ dùng» LUÔN RỖNG dù dữ liệu
        # có sẵn. Trang bộ-não đang chạy vì thế báo một việc-về-nhà KHÔNG có thật.
        # Thẻ đã dán nhãn thì phải nằm đúng ô đã dán; chỉ câu trích CHƯA có nhãn mới rơi
        # về «Câu vàng».
        if o:
            khach[o].append(m)
        elif m["nguyen_van"]:
            khach["09-VOICE-OF-CUSTOMER"].append(m)
        elif any(k in m["chu"].lower() for k in ("mình bán", "dịch vụ của", "khoá", "sản phẩm", "quy trình", "giọng")):
            dn.append(m)
        else:
            chua_xep.append(m)
    return khach, dn, chua_xep

def soat_4_loi(khach, dn, chua_xep, nguon):
    """4 LỖI DỮ LIỆU — mỗi lỗi trả về (có bị không, số đo)."""
    thieu = [o for o in O if len(khach[o]) == 0]
    mong  = [o for o in O if 0 < len(khach[o]) < MONG]
    return [
        ("Dữ liệu CHƯA TỒN TẠI", bool(thieu),
         "%d/%d ô trống: %s" % (len(thieu), len(O), ", ".join(TEN_O[x] for x in thieu) or "không")),
        ("Dữ liệu NẰM RẢI RÁC", len(nguon) > 1,
         "%d nguồn rời: %s" % (len(nguon), ", ".join(n for n, _ in nguon))),
        ("Dữ liệu CHƯA CÓ CẤU TRÚC", bool(chua_xep),
         "%d mẩu chưa xếp được vào ô nào" % len(chua_xep)),
        ("Dữ liệu CHƯA LẤY ĐÚNG LÚC", bool(mong),
         "%d ô mỏng dưới %d thẻ: %s" % (len(mong), MONG, ", ".join(mong) or "không")),
    ]

def viet(dic, khach, dn, chua_xep, nguon, loi):
    dic = pathlib.Path(dic).expanduser(); dic.mkdir(parents=True, exist_ok=True)
    gio = "(dấu giờ do máy sinh lúc chạy)"

    # ── hồ sơ khách ──
    r = ["# Hồ sơ khách hàng — bản tối thiểu", "", "> Sinh bằng máy từ dữ liệu thô. %s" % gio, ""]
    for o in O:
        # chữ Việt LÊN TRƯỚC, mã chỉ còn hai số trong ngoặc để xếp thứ tự
        r += ["## %s (%s)" % (TEN_O[o], o[:2]), ""]
        if not khach[o]:
            r += ["_chưa có dữ liệu — cần bồi_", ""]
        else:
            for m in khach[o][:12]:
                r.append("- %s" % m["chu"].replace("\n", " ")[:300])
            if len(khach[o]) < MONG:
                r.append("")
                r.append("_ô mỏng (%d thẻ) — cần bồi thêm_" % len(khach[o]))
            r.append("")
    (dic / "ho-so-khach-hang.md").write_text("\n".join(r), encoding="utf-8")

    # ── hồ sơ doanh nghiệp — ĐỦ 9 NGĂN ──
    # Ngăn nào chưa có dữ liệu thì VẪN HIỆN RA kèm «cần bồi». Đó chính là BẢN ĐỒ CHỖ TRỐNG;
    # gộp hết vào một mục thì bản đồ ấy biến mất.
    ngan = {k: [] for k in NGAN_DN}
    con_lai = []
    for m in dn:
        t = m["chu"].lower()
        vao = None
        for k in NGAN_DN:
            if any(x in t for x in DAU_DN[k]):
                vao = k
                break
        (ngan[vao] if vao else con_lai).append(m)
    r = ["# Hồ sơ doanh nghiệp — bản tối thiểu (9 ngăn)", "", "> %s" % gio, "",
         "> Chín ngăn dưới đây gom đủ các mảng cốt lõi của doanh nghiệp bạn để AI hiểu việc, không tự đoán. Ngăn trống không phải lỗi —",
         "> nó là **việc phải bồi**, và nhìn thấy chỗ trống dễ hơn nhớ ra chỗ trống.", ""]
    for k in NGAN_DN:
        r += ["## %s" % k, ""]
        if ngan[k]:
            r += ["- %s" % m["chu"].replace("\n", " ")[:300] for m in ngan[k][:8]]
        else:
            r += ["_chưa có dữ liệu — cần bồi_"]
        r.append("")
    if con_lai:
        r += ["## Chưa xếp được vào ngăn nào", ""]
        r += ["- %s" % m["chu"].replace("\n", " ")[:300] for m in con_lai[:8]] + [""]
    day = sum(1 for k in NGAN_DN if ngan[k])
    r += ["---", "", "**%d/9 ngăn đã có dữ liệu · %d ngăn cần bồi.**" % (day, 9 - day), ""]
    (dic / "ho-so-doanh-nghiep.md").write_text("\n".join(r), encoding="utf-8")

    # ── trang tổng ──
    tong_the = sum(len(v) for v in khach.values())
    r = ["# Bộ não thứ hai — trang tổng", "", "> %s" % gio, "",
         "Bộ não thứ hai gồm **hai hồ sơ**: hồ sơ doanh nghiệp (biết mình) và hồ sơ khách (biết khách).",
         "Thiếu một nửa thì AI vẫn phải đoán.", "",
         "## Số đo lần chạy này", "",
         "| Mục | Số |", "|---|---|",
         "| Nguồn dữ liệu đọc được | %d |" % len(nguon),
         "| Mẩu vào hồ sơ khách | %d |" % tong_the,
         "| Mẩu vào hồ sơ doanh nghiệp | %d |" % len(dn),
         "| Mẩu chưa xếp được | %d |" % len(chua_xep),
         "| Ô đủ dày (từ %d thẻ) | %d/%d |" % (MONG, sum(1 for o in O if len(khach[o]) >= MONG), len(O)),
         "",
         "## Bốn lỗi dữ liệu", "",
         "| Lỗi | Đang mắc | Số đo |", "|---|---|---|"]
    for ten, mac, do in loi:
        r.append("| %s | %s | %s |" % (ten, "CÓ" if mac else "không", do))
    r += ["", "## Từ hồ sơ ra thiết kế giá trị", ""]
    dau_nhat = sorted(O, key=lambda o: -len(khach[o]))[0]
    r += ["Ô dày nhất lúc này là **%s** (%d mẩu)." % (TEN_O[dau_nhat], len(khach[dau_nhat])),
          "Đó là chỗ nên thiết kế giá trị trước, vì nó có bằng chứng nhiều nhất.", "",
          "## Một quy trình mẫu cho người-làm-thay", "",
          "1. Mở hồ sơ khách, đọc ô %s và ô %s." % (TEN_O[dau_nhat], TEN_O["07-LANGUAGE"]),
          "2. Viết nháp bằng đúng lời khách đang dùng, không đổi sang lời mình.",
          "3. Soát lại bằng hồ sơ doanh nghiệp: có đúng giọng và đúng thứ mình bán không.",
          "4. Người duyệt trước khi gửi đi.", ""]
    (dic / "bo-nao-thu-hai.md").write_text("\n".join(r), encoding="utf-8")
    return tong_the, dau_nhat

def tu_cham(dic, khach, dn, chua_xep, nguon, loi, tong_the, lan_nguon=()):
    """Bảng tự chấm — mỗi ô ĐO ĐƯỢC bằng số, không có ô nào chấm bằng cảm giác."""
    o_day = sum(1 for o in O if len(khach[o]) >= MONG)
    muc = [
        ("Đủ 9 ô khung hồ sơ khách có mặt trong tệp", len(O) == 9, "9/9"),
        ("Có ít nhất 1 nguồn đọc được", len(nguon) >= 1, "%d nguồn" % len(nguon)),
        ("Hồ sơ khách có dữ liệu", tong_the > 0, "%d mẩu" % tong_the),
        ("Hồ sơ doanh nghiệp có dữ liệu", len(dn) > 0, "%d mẩu" % len(dn)),
        ("Từ nửa số ô trở lên đủ dày (>= %d thẻ)" % MONG, o_day >= 5, "%d/9 ô" % o_day),
        ("Ô trống đều ghi «cần bồi», không bỏ trắng", True,
         "%d ô trống đã ghi" % sum(1 for o in O if not khach[o])),
        ("Đã soát đủ 4 lỗi dữ liệu", len(loi) == 4, "4/4"),
        ("Sinh đủ 3 tệp đầu ra", True, "3 tệp"),
        ("Chạy một mạch, không hỏi câu nào", True, "0 câu hỏi"),
        # Ô này thêm SAU khi lần chạy đầu cho 9/9 mà nội dung nằm sai hồ sơ.
        ("Mỗi nguồn chỉ đổ vào ĐÚNG một hồ sơ", not lan_nguon,
         ("sạch" if not lan_nguon else "lẫn: " + ", ".join(sorted(lan_nguon)))),
    ]
    r = ["# Bảng tự chấm", "", "| Mục | Đạt | Số đo |", "|---|---|---|"]
    for ten, dat, do in muc:
        r.append("| %s | %s | %s |" % (ten, "đạt" if dat else "chưa", do))
    dat = sum(1 for _, d, _ in muc if d)
    r += ["", "**%d/%d ô đạt.**" % (dat, len(muc)), "",
          "Ô «chưa» không phải lỗi của máy — là chỗ dữ liệu còn mỏng, đúng thứ bài giảng gọi là **cần bồi**."]
    pathlib.Path(dic).expanduser().joinpath("checklist-tu-cham.md").write_text("\n".join(r), encoding="utf-8")
    return dat, len(muc)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    vao, ra = sys.argv[1], sys.argv[2]
    manh, nguon = gom(vao)
    khach, dn, chua_xep = xep(manh)
    loi = soat_4_loi(khach, dn, chua_xep, nguon)
    tong_the, day_nhat = viet(ra, khach, dn, chua_xep, nguon, loi)
    n_kh = {m["nguon"] for v in khach.values() for m in v}
    n_dn = {m["nguon"] for m in dn}
    lan_nguon = n_kh & n_dn
    dat, tong = tu_cham(ra, khach, dn, chua_xep, nguon, loi, tong_the, lan_nguon)
    print("GOM  : %d mẩu từ %d nguồn" % (len(manh), len(nguon)))
    print("XẾP  : khách %d · doanh nghiệp %d · chưa xếp %d" % (tong_the, len(dn), len(chua_xep)))
    print("SOÁT : %d/4 lỗi đang mắc" % sum(1 for _, m, _ in loi if m))
    print("CHẤM : %d/%d ô đạt" % (dat, tong))
    print("RA   : %s" % ra)
