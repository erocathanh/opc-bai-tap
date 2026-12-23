#!/usr/bin/env python3
"""script-chay.py — dựng BỘ NÃO THỨ HAI (hai hồ sơ) từ dữ liệu thô, chạy một mạch, KHÔNG HỎI.

Đi đúng mạch:
    GOM  →  XẾP (hồ sơ doanh nghiệp · hồ sơ khách 9 ô · tiếng nói của khách)
         →  BỒI (ô mỏng thì ghi «chưa có dữ liệu — cần bồi», KHÔNG hỏi)
         →  SOÁT 4 LỖI DỮ LIỆU  →  THIẾT KẾ GIÁ TRỊ  →  1 QUY TRÌNH MẪU

Dùng:  python3 script-chay.py <thư-mục-dữ-liệu-thô> <thư-mục-kết-quả>
       python3 script-chay.py --tu-thu        tự thử cách xếp ngăn trước khi tin kết quả
Thư mục kết quả đã có hồ sơ thì máy DỪNG, không ghi đè: bản cũ có thể đã sửa tay hay đã che tên khách.
Thiếu dữ liệu thì GHI RA, không dừng lại hỏi. Kết thúc luôn in bảng tự chấm ĐO ĐƯỢC.
"""
import json, os, re, sys, pathlib, collections, tempfile, unicodedata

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

MARKS = r"^(?:[\s#>*_•+\-]+|\d+[.)]\s+)+"          # Markdown marks and list numbers in front of a line
OUT_FILES = ("ho-so-doanh-nghiep.md", "ho-so-khach-hang.md", "bo-nao-thu-hai.md", "checklist-tu-cham.md")
EMPTY = "_chưa có dữ liệu — cần bồi_"


def named_compartment(line):
    """(compartment, text after its name) when a line opens with the name of one of the nine, else (None, line)."""
    s = re.sub(MARKS, "", line).strip()
    for k in sorted(NGAN_DN, key=len, reverse=True):
        m = re.match(re.escape(k) + r"(?!\w)[*_]*", s, flags=re.IGNORECASE)
        if m:
            return k, s[m.end():]
    return None, s


def business_passages(text):
    """Split notes about the business into (passage, compartment or None).
    A compartment named at the start of a passage, or in the heading above it, wins over any keyword further on:
    «Con người gồm chủ xưởng…» holds the word «xưởng» and still belongs to «Con người».
    Short passages are kept: «Con người: hai người» is a full answer."""
    out, section = [], None
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.split("\n") if l.strip() and not re.fullmatch(r"\s*([-*_])\1{2,}\s*", l)]
        rule = next((i for i, l in enumerate(lines) if re.fullmatch(r"\s*\|?[\s:|-]*-{3,}[\s:|-]*", l)), None)
        if rule:                                                # a Markdown table: one passage per row, heading row left out
            lines = [": ".join(c.strip() for c in l.strip().strip("|").split("|") if c.strip()) for l in lines[:rule - 1] + lines[rule + 1:]]
        parts = []                                              # [lines, compartment] of this block
        for line in lines:
            name, rest = named_compartment(line)
            heading = re.match(r"\s*#{1,6}\s", line)
            if heading:                                         # covers what follows, up to the next heading
                section = name
            if (heading or name) and not (name and rest.strip(" :—–-*_")):
                parts.append([[], name])                        # a name alone on its line: what follows belongs to it
            elif rule or heading:
                parts.append([[line], name])
            elif name and (not parts or not parts[-1][0] or re.match(r"\s*(?:[:—–-]|$)", rest)):
                parts.append([[line], name])                    # opens a passage, or a new «Name: …» line inside a block
            elif re.match(r"\s*(?:[-*+•]|\d+[.)])\s+", line) or not parts:
                parts.append([[line], parts[-1][1] if parts and parts[-1][1] else section])
            else:
                parts[-1][0].append(line)
        for ls, name in parts:
            chu = " ".join(re.sub(MARKS, "", l).strip() for l in ls).strip()
            if chu:
                out.append((chu, name))
    return out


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
            van = unicodedata.normalize("NFC", f.read_text(encoding="utf-8", errors="replace"))
            # TÊN TỆP quyết định hồ sơ, KHÔNG đoán bằng từ khoá:
            # tệp có chữ «doanh-nghiep» trong tên là ghi chú về MÌNH, còn lại là về KHÁCH.
            if "doanh-nghiep" in unicodedata.normalize("NFC", f.stem).lower():
                cau = business_passages(van)
                loai = "doanh_nghiep"
            else:
                cau = [(c.strip(), None) for c in re.split(r"\n\s*\n", van) if len(c.strip()) > 30]
                loai = "khach"
            for c, ngan in cau:
                manh.append({"o": "", "chu": c, "nguon": f.name, "ngan": ngan,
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
            r += [EMPTY, ""]
        else:
            for m in khach[o]:                                  # every card: a dropped one is a customer sentence lost
                r.append("- %s" % m["chu"].replace("\n", " "))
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
        vao = m.get("ngan")                                     # the compartment the owner wrote down wins
        if not vao:
            t = m["chu"].lower()
            vao = next((k for k in NGAN_DN if any(x in t for x in DAU_DN[k])), None)
        (ngan[vao] if vao else con_lai).append(m)
    r = ["# Hồ sơ doanh nghiệp — bản tối thiểu (9 ngăn)", "", "> %s" % gio, "",
         "> Chín ngăn dưới đây gom đủ các mảng cốt lõi của doanh nghiệp bạn để AI hiểu việc, không tự đoán. Ngăn trống không phải lỗi —",
         "> nó là **việc phải bồi**, và nhìn thấy chỗ trống dễ hơn nhớ ra chỗ trống.", ""]
    for k in NGAN_DN:
        r += ["## %s" % k, ""]
        if ngan[k]:
            r += ["- %s" % m["chu"].replace("\n", " ") for m in ngan[k]]
        else:
            r += [EMPTY]
        r.append("")
    if con_lai:
        r += ["## Chưa xếp được vào ngăn nào", ""]
        r += ["- %s" % m["chu"].replace("\n", " ") for m in con_lai] + [""]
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

def sections(path):
    """{heading: [lines under it]} of a written profile."""
    out, cur = {}, None
    for l in path.read_text(encoding="utf-8").split("\n"):
        if l.startswith("## "):
            cur = l[3:].strip(); out[cur] = []
        elif cur is not None and l.strip():
            out[cur].append(l.strip())
    return out


def tu_cham(dic, khach, dn, chua_xep, nguon, loi, tong_the, lan_nguon=()):
    """Bảng tự chấm — mỗi ô ĐO ĐƯỢC bằng số, đọc lại từ chính các tệp vừa ghi."""
    goc = pathlib.Path(dic).expanduser()
    biz, cus = sections(goc / "ho-so-doanh-nghiep.md"), sections(goc / "ho-so-khach-hang.md")
    du_o = sum(1 for o in O if "%s (%s)" % (TEN_O[o], o[:2]) in cus)
    du_ngan = sum(1 for k in NGAN_DN if k in biz)
    trong = [k for k in NGAN_DN if not any(l.startswith("- ") for l in biz.get(k, []))] + \
            [TEN_O[o] for o in O if not khach[o]]
    ghi = sum(1 for k in NGAN_DN if EMPTY in biz.get(k, [])) + \
          sum(1 for o in O if EMPTY in cus.get("%s (%s)" % (TEN_O[o], o[:2]), []))
    co_ten = [m for m in dn if m.get("ngan")]
    dung = sum(1 for m in co_ten if "- %s" % m["chu"].replace("\n", " ") in biz.get(m["ngan"], []))
    ra = sum(l.startswith("- ") for v in list(biz.values()) + list(cus.values()) for l in v)
    tep = [n for n in OUT_FILES[:3] if (goc / n).is_file() and (goc / n).stat().st_size > 0]
    o_day = sum(1 for o in O if len(khach[o]) >= MONG)
    muc = [
        ("Đủ 9 ô khung hồ sơ khách có mặt trong tệp", du_o == 9, "%d/9" % du_o),
        ("Đủ 9 ngăn hồ sơ doanh nghiệp có mặt trong tệp", du_ngan == 9, "%d/9" % du_ngan),
        ("Có ít nhất 1 nguồn đọc được", len(nguon) >= 1, "%d nguồn" % len(nguon)),
        ("Hồ sơ khách có dữ liệu", tong_the > 0, "%d mẩu" % tong_the),
        ("Hồ sơ doanh nghiệp có dữ liệu", len(dn) > 0, "%d mẩu" % len(dn)),
        ("Từ nửa số ô khách trở lên đủ dày (>= %d thẻ)" % MONG, o_day >= 5, "%d/9 ô" % o_day),
        ("Ô và ngăn trống đều ghi «cần bồi», không bỏ trắng", ghi == len(trong), "%d/%d" % (ghi, len(trong))),
        ("Đoạn ghi tên ngăn nằm đúng ngăn đó", dung == len(co_ten), "%d/%d đoạn" % (dung, len(co_ten))),
        ("Mẩu đã xếp đều có trong hồ sơ, không rơi mất", ra == tong_the + len(dn) and len(tep) == 3,
         "%d/%d mẩu · %d/3 tệp" % (ra, tong_the + len(dn), len(tep))),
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

def next_free(folder):
    """lan-2 is taken -> lan-3, and so on; a name with no number gets -2."""
    p = pathlib.Path(folder).expanduser(); m = re.fullmatch(r"(.*?)(\d+)", p.name)
    base, n = (m.group(1), int(m.group(2))) if m else (p.name + "-", 1)
    while True:
        n += 1
        if not (p.parent / ("%s%d" % (base, n))).exists():
            return p.parent / ("%s%d" % (base, n))


CASES = [  # (note, compartment that must hold the marked word, the word)
    ("Con người gồm chủ xưởng, tư vấn, chốt thiết kế và báo giá mỗi ngày MOT.", "Con người", "MOT"),
    ("Quy tắc kinh doanh: không báo giá khi chưa xem mặt bằng HAI.", "Quy tắc kinh doanh", "HAI"),
    ("Con người: BA người", "Con người", "BA"),
    ("## Con người\n\nChủ xưởng và hai thợ BON.", "Con người", "BON"),
    ("## Phục vụ\n- Bảo hành NAM tháng\n- Báo giá lại SAU", "Phục vụ", "SAU"),
    ("Công ty: xưởng nhỏ\nBán hàng: qua Zalo BAY\nCon người: TAM người", "Con người", "TAM"),
    ("**Thương hiệu:** giọng thẳng, bán hàng không ép CHIN.", "Thương hiệu", "CHIN"),
    ("4. Giá trị chào bán — bảng dự toán của công ty MUOI.", "Giá trị chào bán", "MUOI"),
    ("Khách biết tới qua bài đăng trên Trang MUOIMOT.", "Tiếp thị", "MUOIMOT"),
    ("Sản phẩm: " + "gói thi công trọn gói, " * 30 + "hết ở MUOIHAI.", "Sản phẩm", "MUOIHAI"),
    ("Con người:\n- chủ xưởng lo báo giá\n- hai thợ MUOIBA", "Con người", "MUOIBA"),
    ("| Ngăn | Nội dung |\n|---|---|\n| Bán hàng | qua Zalo |\n| Con người | thợ của xưởng MUOIBON |", "Con người", "MUOIBON"),
]


def self_test():
    ok = 0
    for i, (note, want, word) in enumerate(CASES, 1):
        with tempfile.TemporaryDirectory() as d:
            v, r = pathlib.Path(d) / "vao", pathlib.Path(d) / "ra"; v.mkdir()
            (v / "ghi-chu-doanh-nghiep.md").write_text("# Ghi chú của tôi\n\n" + note + "\n", encoding="utf-8")
            manh, nguon = gom(v); khach, dn, cx = xep(manh)
            viet(r, khach, dn, cx, nguon, soat_4_loi(khach, dn, cx, nguon))
            got = [k for k, ls in sections(r / "ho-so-doanh-nghiep.md").items() if any(re.search(r"\b%s\b" % word, l) for l in ls)]
        good = got == [want]; ok += good
        print("   %s  %2d. phải vào «%s»%s" % ("đúng" if good else "SAI ", i, want, "" if good else ", đang ở %s" % (got or "không ngăn nào")))
    print("⇒ XẾP NGĂN %d/%d" % (ok, len(CASES)))
    return ok == len(CASES)


if __name__ == "__main__":
    if sys.argv[1:] == ["--tu-thu"]:
        sys.exit(0 if self_test() else 1)
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    vao, ra = sys.argv[1], sys.argv[2]
    if not pathlib.Path(vao).expanduser().is_dir():
        print("Không thấy thư mục dữ liệu: %s" % vao); sys.exit(2)
    if any((pathlib.Path(ra).expanduser() / n).exists() for n in OUT_FILES):
        print("DỪNG: %s đã có hồ sơ, máy không ghi đè. Chạy ra thư mục mới: %s" % (ra, next_free(ra))); sys.exit(3)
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
