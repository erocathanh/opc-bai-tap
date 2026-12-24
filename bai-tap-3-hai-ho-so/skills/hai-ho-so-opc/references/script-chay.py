#!/usr/bin/env python3
"""script-chay.py — dựng BỘ NÃO THỨ HAI (hai hồ sơ) từ dữ liệu thô, chạy một mạch, KHÔNG HỎI.

Đi đúng mạch:
    GOM  →  XẾP (hồ sơ doanh nghiệp · hồ sơ khách 9 ô · tiếng nói của khách)
         →  BỒI (ô mỏng thì ghi «chưa có dữ liệu — cần bồi», KHÔNG hỏi)
         →  SOÁT 4 LỖI DỮ LIỆU  →  THIẾT KẾ GIÁ TRỊ  →  1 QUY TRÌNH MẪU

Dùng:  python3 script-chay.py <thư-mục-dữ-liệu-thô> <thư-mục-kết-quả>
       python3 script-chay.py --tu-thu        tự thử cách đọc và xếp ngăn trước khi tin kết quả, phải ra «TỰ THỬ ĐẠT»
Thư mục kết quả đã có hồ sơ thì máy DỪNG, không ghi đè: bản cũ có thể đã sửa tay hay đã che tên khách.
Thiếu dữ liệu thì GHI RA, không dừng lại hỏi. Kết thúc luôn in bảng tự chấm ĐO ĐƯỢC.
"""
import json, os, re, sys, pathlib, collections, tempfile, unicodedata

# Windows consoles often use a legacy code page; without this, printing Vietnamese raises an error.
for _out in (sys.stdout, sys.stderr):
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")

LEFT_OUT = []   # (file, why) that gom() could not use: printed at the end and graded in the table, never dropped in silence
BLANKS = []     # passages that only say the answer is missing: counted as empty places, printed at the end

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
 "Sản phẩm":       ["sản phẩm", "bán gì", "khoá", "khóa", "dịch vụ", "mặt hàng"],
 "Giá trị chào bán":["giá trị", "chào bán", "cam kết", "khác biệt", "vì sao chọn"],
 "Tiếp thị":       ["tiếp thị", "quảng cáo", "nội dung", "bài đăng", "khách biết tới"],
 "Bán hàng":       ["bán hàng", "chốt", "tư vấn", "báo giá", "ngần ngại"],
 "Phục vụ":        ["phục vụ", "chăm sóc", "sau bán", "bảo hành", "hỗ trợ"],
 "Con người":      ["nhân sự", "con người", "đội", "thợ", "ai làm"],
 "Quy tắc kinh doanh":["quy tắc", "nguyên tắc", "quy trình", "luật", "không làm"],
}

MARKS = r"^(?:[\s#>*_•+\-]+|\d+[.)]\s+)+"          # Markdown marks and list numbers in front of a line
LABEL = r"\s*(?:\([^)]*\)\s*)?(?:[:—–]|-\s)"       # right after a name: «Bán hàng: …», «Bán hàng — …», «Bán hàng (Zalo): …»
OUT_FILES = ("ho-so-doanh-nghiep.md", "ho-so-khach-hang.md", "bo-nao-thu-hai.md", "checklist-tu-cham.md")
EMPTY = "_chưa có dữ liệu — cần bồi_"
UNPLACED_BIZ, UNPLACED_CUS = "Chưa xếp được vào ngăn nào", "Chưa xếp được vào ô nào"


def has(words, text):
    """True when one of the words stands in the text as a whole word: «lo» is not inside «loại», nor «anh» inside «nhanh»."""
    return any(re.search(r"(?<!\w)%s(?!\w)" % re.escape(w), text) for w in words)


def clean(line):
    return re.sub(r"\*\*|__", "", re.sub(MARKS, "", line)).strip()


def named(line):
    """(compartment, text after its name) when a line opens with the name of one of the nine, else (None, line)."""
    s = re.sub(MARKS, "", line).strip()
    for k in sorted(NGAN_DN, key=len, reverse=True):
        m = re.match(re.escape(k) + r"(?!\w)[*_]*", s, flags=re.IGNORECASE)
        if m:
            return k, s[m.end():]
    return None, s


def alone(line):
    """The compartment when a line holds its name and nothing else, else None."""
    name, rest = named(line)
    return name if name and not rest.strip(" :—–-*_.") else None


BLANK_WORDS = set("chưa có dữ liệu thông tin gì cả cần bồi thêm biết rõ để trống bỏ ô ngăn mục phần này sẽ hỏi bổ sung cập nhật sau lại đang không".split())


def says_nothing(text):
    """For customer cards: true when the words only say that the answer is missing, «Chưa có dữ liệu — cần bồi», «(để trống)».
    Kept narrow: a customer may really say «Chưa có thông tin bảo hành». Notes about the business use is_blank()."""
    rest = named(text)[1].lower()
    marked = re.search(r"chưa (?:có|biết|rõ)|cần bồi|(?:để|bỏ) trống|không có (?:dữ liệu|thông tin)|^\W*trống\W*$", rest)
    return bool(marked) and all(w in BLANK_WORDS for w in re.findall(r"\w+", rest))


# The wider test for notes about the business. Dropping a real answer is worse than counting an empty place, so in doubt the line stays.
# Words people and AIs use to talk about the notes themselves. One word outside this list («giá», «thợ», «cọc»…) makes the line an answer.
NOTE_TALK = set("""chưa có không dữ liệu thông tin nội dung số chi tiết gì cả hết cần bồi thêm biết rõ để trống bỏ ô ngăn mục phần chỗ này đây sẽ hỏi bổ sung cập nhật
sau lại đang ghi chú chép nhận viết chữ điền nhập nêu nhắc tới đến đề cập xác định cung cấp được đủ thấy tìm liên quan tương ứng nào hiện tại tạm còn vẫn thiếu xin phép vui lòng
nhờ giúp giùm dạ ạ nha đâu rất tiếc mình em chủ anh chị lát hôm khác lần tiếp hẹn chờ khi thì mới vì trong từ về cho ở bản tài đầu vào gửi đã đoạn nói xuất hiện câu trả lời giới
thiệu hoạt động mô tả việc quay cùng các những một công ty thương hiệu sản phẩm tiếp thị bán hàng phục vụ con người quy trình tắc kinh doanh nghiệp khách n a tbd none null đống
tôi bác cô cháu mai nhé đó dành nên tổng hợp cơ sở thuộc thời trình bày tại học kể sổ nhớ""".split())
COMPARTMENT = "|".join(NGAN_DN + ["quy trình"]).lower()
W = lambda p: r"(?<!\w)(?:%s)(?!\w)" % p
NOTES = r"(?:dữ liệu|thông tin|nội dung|số liệu|chi tiết|ghi chú|ghi chép|tài liệu)"
FILL = r"(?:ghi|điền|nhập|bổ sung|cập nhật|bồi|nêu|nhắc|đề cập|viết|cung cấp|xác định|kể|trả lời|nói (?:tới|đến|về)|tiếp nhận)"
# the line says that the notes are missing, are left empty, or will be filled in later
# sure even when a business word stands in the line
SURE = (W(r"(?:chưa|không)(?: \w+){1,7} trong(?: \w+)? (?:%s|bản ghi|sổ nhớ)" % NOTES),
        W(r"(?:chưa|không)(?: \w+){0,3} (?:được )?(?:đề cập|nhắc (?:tới|đến)|nói (?:tới|đến))"),
        W(r"chưa(?: nhận được| có)(?: phần| câu)? (?:trả lời|mô tả|giới thiệu)"),
        r"^\W*(?:%s)\W+(?:hiện )?chưa có\W*$" % NOTES,
        r"^\W*(?:vui lòng|nhờ|mời|xin)(?: \w+){0,3} (?:bổ sung|điền|cập nhật|bồi)(?!\w)")
MISSING = re.compile("|".join(SURE + (
    W(r"(?:chưa|không|thiếu)(?: hề| được| đủ| rõ)?(?: có| thấy| tìm thấy| tìm được| nhận được)?(?: gì)?(?: phần| đoạn| câu| chữ)?(?: nào)?(?: %s)" % NOTES),
    W(r"(?:chưa|không)(?: hề| thấy| được| có| có ai)?(?: %s)" % FILL),
    W(r"chưa có gì|chưa biết(?: ghi| viết| điền)? gì|chưa có câu|chưa có chữ|không có gì"),
    W(r"(?:để|bỏ|còn|đang|vẫn) trống|trống"),
    W(r"cần(?: phải)?(?: hỏi| ghi| viết| tìm)? (?:%s|thêm %s)" % (FILL, NOTES)),
    W(r"(?:đang|sẽ|xin|chờ|để)(?: \w+){0,3} (?:%s)" % r"cập nhật|bổ sung|bồi|điền"),
    W(r"(?:%s)(?: \w+){0,3} sau" % r"cập nhật|bổ sung|bồi|điền|ghi|nhập|gửi|hỏi"),
    W(r"(?:mai|lát|hôm khác|lần sau)(?: \w+){0,3} (?:%s|hỏi)" % FILL),
    W(r"(?:để|xin)(?: \w+){0,3} (?:ghi|điền|bổ sung|cập nhật|bồi)"),
    W(r"(?:cần|sẽ|chờ) hỏi(?: lại| thêm| chủ| anh| chị| bác| cô| em| sau)*"))))
BUSINESS = re.compile(W(r"khách|bán|hàng|mua|sản phẩm|tiếp thị|phục vụ|giới thiệu|hoạt động|kinh doanh|quy trình|quy tắc|con người|thương hiệu|công ty|doanh nghiệp|đống"))
# with a business word in the line, only these leave no doubt
PLAIN = re.compile("|".join(SURE + (
    W(r"(?:chưa|không|thiếu)(?: hề| đủ| rõ)?(?: có| thấy| tìm thấy)?(?: gì)?(?: phần| đoạn)?(?: %s)" % NOTES),
    W(r"chưa(?: được)? (?:ghi|điền|nhập|nêu|nhắc|đề cập|cập nhật|bổ sung|viết)"),
    W(r"(?:để|bỏ|còn|đang|vẫn) trống"),
    W(r"cần (?:bồi|bổ sung|cập nhật)(?: thêm)?(?: (?:%s))?" % NOTES))))
OPENS = re.compile(r"^\W*(?:(?:mục|ngăn|ô|phần|chỗ|chủ đề)\W+)(?:%s)(?!\w)" % COMPARTMENT)      # «Mục bán hàng để chú bổ sung sau»
ASK_WHO = re.compile(r"\W*(?:chưa (?:có|rõ|biết)(?: %s)?)\W+(?:(?:cần|sẽ|để|phải) )?hỏi(?: lại| thêm)?(?: (?:anh|chị|em|chú|cô|bác|chủ|bên)(?: \w+){0,2})?\W*" % NOTES)
SHORT = re.compile(r"\W*(?:(?:hiện|hiện tại|dạ|chủ|em|mình|anh chị|tôi|bác|cô)\W+)?"
                   r"(?:chưa (?:có|biết|rõ|xác định|thấy|(?:được )?cung cấp|kể|trả lời)|không (?:rõ|xác định))(?: gì)?(?: cả| hết)?(?: ạ| nha| nhé)?\W*|\W*(?:n/?a|tbd|none|null)\W*"
                   r"|\W*(?:để )?sau(?: nhé| ạ| nha)?\W*")
SENT_LATER = re.compile(r"\W*(?:(?:chủ|anh|chị|em|tôi|mình|bác|cô)\W+)?(?:sẽ )?(?:gửi|ghi|hỏi|bổ sung|cập nhật|điền)(?: lại| thêm)? sau(?: nhé| ạ| nha)?\W*")
TOPIC = re.compile(r"((?:chưa|không|thiếu)(?: có| thấy| đủ| tìm thấy)? (?:%s)) (?:về|cho|của) (?:(?!(?:thì|nên|vì|nhưng|mà|phải|do)(?!\w))[^\s,.;:()—–-]+ ?){1,6}" % NOTES)


def is_blank(rest):
    """rest: the passage without its compartment name, as named(text)[1] gives it."""
    s = TOPIC.sub(r"\1 ", rest.lower())                          # «Chưa có dữ liệu về giá»: the topic says what is missing, not an answer
    s = OPENS.sub("", s).strip()
    words = re.findall(r"\w+", s)
    if not words or SHORT.fullmatch(s) or SENT_LATER.fullmatch(s) or ASK_WHO.fullmatch(s):
        return True
    if not all(w in NOTE_TALK for w in words):
        return False
    if re.search(W(r"thì|phải"), s) and not PLAIN.search(s):     # «Chưa có thông tin về giá thì hỏi chủ» tells staff what to do
        return False
    if re.search(W(r"thì hỏi|phải hỏi|thì gửi|phải ghi|phải có"), s):
        return False
    if re.search(r"(?<!\w)không (?:nhận|gửi|bán|cho|hỏi|để|xin|giới thiệu|trả lời)(?!\w)", s):
        return False                                             # a house rule
    return bool((PLAIN if BUSINESS.search(s) else MISSING).search(s))


def under_heading(line, heads):
    """The compartment that owns the text below a heading. heads keeps the named headings still open, [(depth, compartment)], so a
    smaller heading with another title («### Ca tối» below «## Con người») stays where the owner put it. A heading that only opens with
    a name («# Công ty TNHH Trà Lan») owns the text right below it, not the headings that follow."""
    depth = len(re.match(r"\s*(#+)", line).group(1))
    while heads and heads[-1][0] >= depth:
        heads.pop()
    name, rest = named(line)
    if name and not re.sub(r"\([^)]*\)", "", rest).strip(" :—–-*_."):      # «## Con người (bản nháp)» is still the bare name
        heads.append((depth, name))
    return name or (heads[-1][1] if heads else None)


def table_rows(lines):
    """Rows of a Markdown table as «Tên ngăn: phần còn lại»; the heading row and the ruler are left out. None when it is not a table."""
    rule = next((i for i, l in enumerate(lines) if "|" in l and re.fullmatch(r"[\s:|-]*-{3,}[\s:|-]*", l)), None)
    if not rule:
        return None
    rows = []
    for l in lines[:rule - 1] + lines[rule + 1:]:
        cells = [c.strip() for c in l.strip().strip("|").split("|") if c.strip()]
        k = next((i for i, c in enumerate(cells) if alone(c)), 0)      # a number column may stand in front of the name
        rows.append(": ".join([cells[k]] + cells[:k] + cells[k + 1:]) if cells else "")
    return [r for r in rows if r]


def business_passages(text):
    """Split notes about the business into (passage, compartment or None). What the owner wrote decides, the strongest first:
      1. a label in front of the passage            «Bán hàng: qua Zalo»
      2. the heading or label above it              everything under «## Quy tắc kinh doanh» stays there, even «- Bán hàng chỉ thu cọc sau khi ký»
      3. the name that opens the passage            «Con người gồm chủ xưởng, tư vấn…» is about people although it holds the word «xưởng»
    None of the three: None, and viet() guesses from keywords. Short passages are kept: «Con người: hai người» is a full answer."""
    blocks = [b for b in re.split(r"\n\s*\n", text) if b.strip()]
    titled = len({alone(b) for b in blocks if "\n" not in b.strip() and "#" not in b[:3] and alone(b)}) > 1    # bare names used as headings all through
    out, section, firm, leads = [], None, False, []      # firm: the section comes from a heading, so only a label leaves it
    heads = []
    for n, block in enumerate(blocks):
        lines = [l for l in block.split("\n") if l.strip() and not re.fullmatch(r"\s*([-*_=])\1{2,}\s*", l)]
        rows = table_rows(lines)
        parts, fresh = [], True                          # parts: [lines, compartment] · fresh: the next line opens a new passage
        bullet = r"(\s*)(?:[-*+•]|\d+[.)])\s+"
        if not (lines and re.match(bullet, lines[0])):   # a list may go on after a blank line, a paragraph may not
            leads = []                                   # [(indent, compartment)] set by labels and bare names inside this block
        for i, line in enumerate(rows or lines):
            name, rest = named(line)
            bare, label = alone(line), bool(name and re.match(LABEL, rest))
            item = None if rows else re.match(bullet, line)
            indent = len(item.group(1).expandtabs(4)) if item else -1
            while item and leads and leads[-1][0] >= indent:
                leads.pop()
            if not rows and re.match(r"\s*#{1,6}\s", line):          # a heading covers what follows, up to the next heading
                section, leads, fresh = under_heading(line, heads), [], True
                firm = bool(section)
                title = n == 0 and i == 0 and not name and re.match(r"\s*#\s", line)
                if not bare and not title:
                    parts.append([[line], section]); fresh = False
                continue
            if bare:                                                  # a name on its own line heads what is below it
                if len(lines) == 1:
                    section, firm = bare, titled
                else:
                    leads = [x for x in leads if x[0] < indent] + [(indent, bare)]
                fresh = True
                continue
            above = leads[-1][1] if leads else (section if firm else None)
            opens = bool(name) and not above and (item or rows or fresh or clean(line)[:1].isupper())
            if name and (label or opens) and not above:
                section = section if firm else None                   # a loose section ends where another name begins
            want = name if label or opens else (above or section)
            if label:
                leads = [x for x in leads if x[0] < indent] + [(indent, name)]
            if item or rows or fresh or label or opens or not parts:
                parts.append([[line], want])
            else:
                parts[-1][0].append(line)
            fresh = False
        for ls, name in parts:
            chu = " ".join(clean(l) for l in ls).strip()
            if chu and all(is_blank(named(l)[1]) for l in ls):          # line by line, as owner_marks() reads them
                BLANKS.append(chu)
            elif chu:
                out.append((chu, name))
    return out


def customer_passages(text):
    """What customers said: a paragraph is one card, a list gives one card per item. Headings are titles, not customer words."""
    out = []
    for block in re.split(r"\n\s*\n", text):
        parts = []
        for line in block.split("\n"):
            if not re.search(r"\w", line) or re.match(r"\s*#{1,6}\s", line):
                continue
            item = re.match(r"\s*(?:[-*+•]|\d+[.)])\s+", line)
            if item or not parts:
                parts.append(clean(line) if item else line.strip())
            else:
                parts[-1] += " " + line.strip()
        out += parts
    return out


def read_text(f):
    """Text of a file saved on a Mac or on Windows (Notepad puts a mark in front, or saves as UTF-16)."""
    raw = f.read_bytes()
    enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    return unicodedata.normalize("NFC", raw.decode(enc, errors="replace")).replace("\r\n", "\n")


def about_business(f):
    return f.suffix.lower() in (".md", ".txt") and "doanh-nghiep" in unicodedata.normalize("NFC", f.stem).lower()


def source_files(folder):
    return [f for f in sorted(pathlib.Path(folder).expanduser().rglob("*"))
            if f.is_file() and not f.name.startswith(".") and f.name.lower() not in ("thumbs.db", "desktop.ini")]


def owner_marks(folder):
    """[(words, compartment)] the owner placed himself, read a second time straight from the source files and in a plainer way than
    business_passages(): a line with a label, a line under a heading, a paragraph that opens with a name. The table compares them with
    the written profile, so a mistake in the splitter shows up as «chưa» instead of being graded by itself. A line whose place depends
    on how far a label above it reaches is left out: better not graded than graded wrongly."""
    out = []
    for f in filter(about_business, source_files(folder)):
        rows = read_text(f).split("\n")
        blank = [not r.strip() for r in rows] + [True]
        names = {alone(r) for n, r in enumerate(rows) if alone(r) and "#" not in r[:3] and blank[n - 1] and blank[n + 1]}
        section, open_label, heads = None, False, []             # open_label: a label or a bare name above may still own this line
        for n, row in enumerate(rows):
            s = clean(row)
            if not re.search(r"\w", s) or "|" in s:
                continue
            blank_answer = is_blank(named(s)[1])                 # «Thương hiệu: chưa có» marks an empty place, there is nothing to find
            name, rest = named(row)
            tail = rest.strip(" :—–-*_.")
            item, starts = re.match(r"\s*(?:[-*+•]|\d+[.)])\s", row), n == 0 or blank[n - 1]
            if row.lstrip().startswith("#"):
                section, open_label = under_heading(row, heads), False
                if tail and section and not blank_answer:
                    out.append((s, section))
                continue
            if starts and not item and not row[:1].isspace():
                open_label = False                               # a new paragraph: labels above it are over
            if name and not tail:
                section, open_label = (name, False) if len(names) > 1 and starts and blank[n + 1] else (None, True)
            elif name and re.match(LABEL, rest):
                out += [] if blank_answer else [(s, name)]
                open_label = True
            elif blank_answer:
                continue
            elif open_label or row[:1].isspace():
                continue
            elif section:
                out.append((s, section))
            elif name and starts and not item:
                out.append((s, name))
    return out


def gom(thu_muc):
    """GOM: đọc mọi thứ đang có, không kén nguồn."""
    manh, nguon = [], []
    LEFT_OUT.clear(); BLANKS.clear()
    for f in source_files(thu_muc):
        if f.suffix.lower() == ".json":
            try:
                d = json.loads(read_text(f))
            except Exception:
                LEFT_OUT.append((f.name, "tệp .json hỏng"))
                continue
            the = d.get("the") if isinstance(d, dict) else (d if isinstance(d, list) else None)
            if not isinstance(the, list):
                LEFT_OUT.append((f.name, "không có danh sách thẻ"))
                continue
            co_chu = [t for t in the if isinstance(t, dict) and str(t.get("chu") or "").strip()]
            du_the = len(co_chu)                                 # a customer may answer «chưa biết»: only a card about missing data is blank
            bo = [t for t in co_chu if says_nothing(str(t["chu"])) and re.search(r"dữ liệu|thông tin|cần bồi|trống", str(t["chu"]).lower())]
            BLANKS.extend(str(t["chu"]).strip() for t in bo)
            co_chu = [t for t in co_chu if t not in bo]
            for t in co_chu:
                manh.append({"o": str(t.get("o", "")), "chu": str(t["chu"]).strip(),
                             "nguon": f.name, "loai_nguon": "khach",
                             "tang": t.get("tang", ""),
                             "nguyen_van": str(t.get("nguyen_van", "")).lower() == "true"})
            nguon.append((f.name, len(co_chu)))
            if du_the < len(the):
                LEFT_OUT.append((f.name, "%d thẻ không có chữ" % (len(the) - du_the)))
        elif f.suffix.lower() in (".md", ".txt"):
            van = read_text(f)
            # TÊN TỆP quyết định hồ sơ, KHÔNG đoán bằng từ khoá:
            # tệp có chữ «doanh-nghiep» trong tên là ghi chú về MÌNH, còn lại là về KHÁCH.
            if about_business(f):
                cau = business_passages(van)
                loai = "doanh_nghiep"
            else:                                               # every passage is kept, a three-word answer too; headings are not customer words
                cau = [(c, None) for c in customer_passages(van)]
                loai = "khach"
            for c, ngan in cau:
                manh.append({"o": "", "chu": c, "nguon": f.name, "ngan": ngan,
                             "loai_nguon": loai, "tang": "", "nguyen_van": False})
            nguon.append((f.name, len(cau)))
        else:
            LEFT_OUT.append((f.name, "máy chỉ đọc .json, .md, .txt"))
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
        o = m["o"] if m["o"] in khach else next((x for x in O if m["o"][:2] == x[:2]), "")      # «03» means «03-PAINS»
        if not o:
            t = m["chu"].lower()
            for ten_o, tu in dau.items():
                if has(tu, t):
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
        else:                                                   # a customer passage never moves to the business profile: the file name decides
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
         "%d ô mỏng dưới %d thẻ: %s" % (len(mong), MONG, ", ".join(TEN_O[x] for x in mong) or "không")),
    ]

def viet(dic, khach, dn, chua_xep, nguon, loi):
    dic = pathlib.Path(dic).expanduser(); dic.mkdir(parents=True, exist_ok=True)
    dau_trang = "> Máy dựng từ các tệp trong thư mục nguồn. Muốn sửa thì sửa ở nguồn rồi chạy lại."

    # ── hồ sơ khách ──
    r = ["# Hồ sơ khách hàng — bản tối thiểu", "", dau_trang, ""]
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
    if chua_xep:
        r += ["## " + UNPLACED_CUS, ""] + ["- %s" % m["chu"].replace("\n", " ") for m in chua_xep] + [""]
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
            vao = next((k for k in NGAN_DN if has(DAU_DN[k], t)), None)
        (ngan[vao] if vao else con_lai).append(m)
    r = ["# Hồ sơ doanh nghiệp — bản tối thiểu (9 ngăn)", "", dau_trang, ">",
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
        r += ["## " + UNPLACED_BIZ, ""]
        r += ["- %s" % m["chu"].replace("\n", " ") for m in con_lai] + [""]
    day = sum(1 for k in NGAN_DN if ngan[k])
    r += ["---", "", "**%d/9 ngăn đã có dữ liệu · %d ngăn cần bồi.**" % (day, 9 - day), ""]
    (dic / "ho-so-doanh-nghiep.md").write_text("\n".join(r), encoding="utf-8")

    # ── trang tổng ──
    tong_the = sum(len(v) for v in khach.values())
    r = ["# Bộ não thứ hai — trang tổng", "", dau_trang, "",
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
    r += (["Ô dày nhất lúc này là **%s** (%d mẩu)." % (TEN_O[dau_nhat], len(khach[dau_nhat])),
           "Đó là chỗ nên thiết kế giá trị trước, vì nó có bằng chứng nhiều nhất.", ""] if tong_the else
          ["Chưa có lời khách nào trong nguồn. Việc đầu tiên là đi hỏi khách, rồi mới thiết kế.", ""])
    r += [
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


def tu_cham(dic, khach, dn, chua_xep, nguon, tong_the, vao):
    """Bảng tự chấm — mỗi ô ĐO ĐƯỢC bằng số, đọc lại từ chính các tệp vừa ghi và từ tệp nguồn."""
    goc = pathlib.Path(dic).expanduser()
    biz, cus = sections(goc / "ho-so-doanh-nghiep.md"), sections(goc / "ho-so-khach-hang.md")
    du_o = sum(1 for o in O if "%s (%s)" % (TEN_O[o], o[:2]) in cus)
    du_ngan = sum(1 for k in NGAN_DN if k in biz)
    trong = [k for k in NGAN_DN if not any(l.startswith("- ") for l in biz.get(k, []))] + \
            [TEN_O[o] for o in O if not khach[o]]
    ghi = sum(1 for k in NGAN_DN if EMPTY in biz.get(k, [])) + \
          sum(1 for o in O if EMPTY in cus.get("%s (%s)" % (TEN_O[o], o[:2]), []))
    chu_ghi = owner_marks(vao)
    dung = sum(1 for s, k in chu_ghi if any(s in l for l in biz.get(k, [])))
    dong = lambda m: "- " + m["chu"].replace("\n", " ").strip()
    cho = [(dong(m), cus.get("%s (%s)" % (TEN_O[o], o[:2]), [])) for o in O for m in khach[o]] + \
          [(dong(m), cus.get(UNPLACED_CUS, [])) for m in chua_xep] + [(dong(m), sum(biz.values(), [])) for m in dn]
    ra = sum(d in ls for d, ls in cho)
    can = len(cho)
    tong = (goc / OUT_FILES[2]).read_text(encoding="utf-8") if (goc / OUT_FILES[2]).is_file() else ""
    tep = [n for n in OUT_FILES[:2] if (goc / n).is_file()] + \
          [OUT_FILES[2]] * ("| Mẩu vào hồ sơ khách | %d |" % tong_the in tong and "| Mẩu vào hồ sơ doanh nghiệp | %d |" % len(dn) in tong)
    o_day = sum(1 for o in O if len(khach[o]) >= MONG)
    sot = sorted({n for n, _ in LEFT_OUT})
    tong_tep = len(source_files(vao))
    muc = [
        ("Đủ 9 ô khung hồ sơ khách có mặt trong tệp", du_o == 9, "%d/9" % du_o),
        ("Đủ 9 ngăn hồ sơ doanh nghiệp có mặt trong tệp", du_ngan == 9, "%d/9" % du_ngan),
        ("Có ít nhất 1 nguồn đọc được", len(nguon) >= 1, "%d nguồn" % len(nguon)),
        ("Hồ sơ khách có dữ liệu", tong_the > 0, "%d mẩu" % tong_the),
        ("Hồ sơ doanh nghiệp có dữ liệu", len(dn) > 0, "%d mẩu" % len(dn)),
        ("Từ nửa số ô khách trở lên đủ dày (>= %d thẻ)" % MONG, o_day >= 5, "%d/9 ô" % o_day),
        ("Ô và ngăn trống đều ghi «cần bồi», không bỏ trắng", ghi == len(trong), "%d/%d" % (ghi, len(trong))),
        ("Dòng bạn đã ghi tên ngăn nằm đúng ngăn đó", dung == len(chu_ghi), "%d/%d dòng" % (dung, len(chu_ghi))),
        ("Mẩu nào cũng có trong hồ sơ, không rơi mất", ra == can and len(tep) == 3,
         "%d/%d mẩu · %d/3 tệp" % (ra, can, len(tep))),
        ("Đọc hết tệp trong thư mục nguồn, không bỏ sót", not sot,
         "%d/%d tệp%s" % (tong_tep - len(sot), tong_tep, "" if not sot else " · xem lại: " + ", ".join(sot))),
    ]
    r = ["# Bảng tự chấm", "", "| Mục | Đạt | Số đo |", "|---|---|---|"]
    for ten, dat, do in muc:
        r.append("| %s | %s | %s |" % (ten, "đạt" if dat else "chưa", do))
    dat = sum(1 for _, d, _ in muc if d)
    r += ["", "**%d/%d ô đạt.**" % (dat, len(muc)), "",
          "Ô «chưa» ở phần dữ liệu là chỗ còn mỏng, **cần bồi**. Ô «chưa» ở ba dòng cuối thì đọc lại tệp nguồn rồi chạy lại."]
    goc.joinpath("checklist-tu-cham.md").write_text("\n".join(r), encoding="utf-8")
    return dat, len(muc), {ten: d for ten, d, _ in muc}

def next_free(folder):
    """lan-2 is taken -> lan-3, and so on; a name with no number gets -2."""
    p = pathlib.Path(folder).expanduser(); m = re.fullmatch(r"(.*?)(\d+)", p.name)
    base, n = (m.group(1), int(m.group(2))) if m else (p.name + "-", 1)
    while True:
        n += 1
        if not (p.parent / ("%s%d" % (base, n))).exists():
            return p.parent / ("%s%d" % (base, n))


CASES = [  # (note, compartment that must hold the marked word, the word)
    ("Con người gồm chủ xưởng, tư vấn, chốt thiết kế và báo giá mỗi ngày W01.", "Con người", "W01"),
    ("Quy tắc kinh doanh: không báo giá khi chưa xem mặt bằng W02.", "Quy tắc kinh doanh", "W02"),
    ("Con người: W03 người", "Con người", "W03"),
    ("## Con người\n\nChủ xưởng và hai thợ W04.", "Con người", "W04"),
    ("## Phục vụ\n- Bảo hành một năm\n- Báo giá lại W05", "Phục vụ", "W05"),
    ("Công ty: xưởng nhỏ\nBán hàng: qua Zalo\nCon người: W06 người", "Con người", "W06"),
    ("**Thương hiệu:** giọng thẳng, bán hàng không ép W07.", "Thương hiệu", "W07"),
    ("4. Giá trị chào bán — bảng dự toán của công ty W08.", "Giá trị chào bán", "W08"),
    ("Khách biết tới qua bài đăng trên Trang W09.", "Tiếp thị", "W09"),
    ("Sản phẩm: " + "gói thi công trọn gói, " * 30 + "hết ở W10.", "Sản phẩm", "W10"),
    ("Con người:\n- chủ xưởng lo báo giá\n- hai thợ W11", "Con người", "W11"),
    ("| Ngăn | Nội dung |\n|---|---|\n| Bán hàng | qua Zalo |\n| Con người | thợ của xưởng W12 |", "Con người", "W12"),
    ("## Quy tắc kinh doanh\n\n- Bán hàng chỉ thu cọc sau khi có xác nhận W13.", "Quy tắc kinh doanh", "W13"),
    ("## Thương hiệu\n\nCông ty luôn gọi khách là bạn trong bài đăng W14.", "Thương hiệu", "W14"),
    ("## Con người\n\n- Hai thợ ca sáng\n- Phục vụ: bảo hành một năm W15", "Phục vụ", "W15"),
    ("Con người\n\nChủ xưởng xem báo giá W16.", "Con người", "W16"),
    ("- Bán hàng qua Zalo\n- Phục vụ qua điện thoại W17\n- Hai thợ trực ca", "Phục vụ", "W17"),
    ("Con người:\n- Phục vụ do hai bạn trực ca chiều W18", "Con người", "W18"),
    ("Quy tắc kinh doanh\n\nBán hàng chỉ thu cọc sau khi ký W19.\n\nCon người\n\nHai thợ.", "Quy tắc kinh doanh", "W19"),
    ("| STT | Ngăn | Nội dung |\n|---|---|---|\n| 1 | Con người | thợ của xưởng W20 |", "Con người", "W20"),
    ("- Con người:\n  - chủ xưởng lo báo giá W21\n- Bán hàng: qua Zalo", "Con người", "W21"),
    ("Mình hay ghi sổ loại nào chạy nhanh W22.", UNPLACED_BIZ, "W22"),
    ("## Con người\n\n### Ca tối\n\nHai thợ xưởng hỗ trợ bảo hành W23.", "Con người", "W23"),
    ("## Công ty\n\n### Bán hàng\n\nQua Zalo.\n\n### Địa bàn\n\nTư vấn ở ba quận W24.", "Công ty", "W24"),
    ("# Công ty TNHH Mẫu\n\n## Người làm\n\nHai thợ lo bảo hành W25.", "Phục vụ", "W25"),
    ("## Bán hàng\n\n### Zalo\n\nTrả lời trong ngày.\n\n## Ghi thêm\n\nThợ đi hai xe W26.", "Con người", "W26"),
]


def run(vao, ra):
    """The whole path once. Returns (passages, sources, customers, business, unplaced, faults, cards, passed, rows, {row: passed})."""
    manh, nguon = gom(vao)
    khach, dn, chua_xep = xep(manh)
    loi = soat_4_loi(khach, dn, chua_xep, nguon)
    tong_the, _ = viet(ra, khach, dn, chua_xep, nguon, loi)
    dat, tong, muc = tu_cham(ra, khach, dn, chua_xep, nguon, tong_the, vao)
    return manh, nguon, khach, dn, chua_xep, loi, tong_the, dat, tong, muc


def self_test():
    global business_passages
    ok = 0
    def once(files):
        with tempfile.TemporaryDirectory() as d:
            v, r = pathlib.Path(d) / "vao", pathlib.Path(d) / "ra"; v.mkdir()
            for name, words, enc in files:
                (v / name).write_text(words, encoding=enc)
            got = run(v, r)
            return got, sections(r / "ho-so-doanh-nghiep.md"), sections(r / "ho-so-khach-hang.md"), list(LEFT_OUT)
    placed = "Dòng bạn đã ghi tên ngăn nằm đúng ngăn đó"
    for i, (note, want, word) in enumerate(CASES, 1):
        got, biz, _, _ = once([("ghi-chu-doanh-nghiep.md", "# Ghi chú của tôi\n\n" + note + "\n", "utf-8")])
        at = [k for k, ls in biz.items() if any(word in l for l in ls)]
        good = at == [want] and got[-1][placed]; ok += good
        print("   %s  %2d. phải vào «%s»%s" % ("đúng" if good else "SAI ", i, want, "" if good else ", đang ở %s" % (at or "không ngăn nào")))
    print("⇒ XẾP NGĂN %d/%d" % (ok, len(CASES)))
    # files saved on Windows, a broken file, a file of another kind, a three-word answer, a customer sentence about «sản phẩm»
    got, _, cus, left = once([("the.json", '{"the":[{"o":"03-PAINS","chu":"Mệt vì làm một mình"},{"o":"03","chu":"Đắt"}]}', "utf-8-sig"),
                              ("hong.json", '{"the":[', "utf-8"), ("bang-gia.docx", "x", "utf-8"),
                              ("tin-khach.txt", "# Khách A\n\nTôi làm bánh\n\nSản phẩm này loại nào bền\n", "utf-16")])
    doc = (got[6], len(got[4]), len(got[3])) == (2, 2, 0) and sorted(n for n, _ in left) == ["bang-gia.docx", "hong.json"] \
        and cus.get(UNPLACED_CUS) == ["- Tôi làm bánh", "- Sản phẩm này loại nào bền"]
    print("⇒ ĐỌC TỆP %s" % ("đúng: tệp lưu trên Windows đọc được, câu ngắn còn đủ, tệp không đọc được thì báo tên" if doc else "SAI: %s %s" % (cus, left)))
    # «chưa có dữ liệu» typed by a person or an AI is an empty place, not an answer; a real sentence that opens the same way stays
    got, biz, _, _ = once([("ghi-chu-doanh-nghiep.md", "Công ty: bán trà\n\nThương hiệu\n\nChưa có dữ liệu — cần bồi.\n\nTiếp thị: chưa có\n\n"
                            "Phục vụ: chưa có dữ liệu về bảo hành\n\nBán hàng: hỏi khách cần gì\n\nSản phẩm: đang viết nội dung cho khách\n\n"
                            "## Quy tắc kinh doanh\n\n- (để trống)\n\n## Con người\n\nChưa có nhân viên, một mình chủ làm.\n", "utf-8"),
                           ("the.json", '{"the":[{"o":"02","chu":"Chưa có dữ liệu"},{"o":"03","chu":"Chưa biết"},{"o":"03","chu":"Đắt"}]}', "utf-8")])
    blank = all(EMPTY in biz.get(k, []) for k in ("Thương hiệu", "Tiếp thị", "Phục vụ", "Quy tắc kinh doanh")) and len(got[3]) == 4 \
        and not got[2]["02-JOBS"] and len(got[2]["03-PAINS"]) == 2 and got[-1][placed] and len(BLANKS) == 5
    print("⇒ CHỖ GHI «CHƯA CÓ» %s" % ("tính là chỗ trống, câu trả lời thật thì giữ" if blank else "SAI: %s %s" % (biz, BLANKS)))
    keep = business_passages                                    # break the splitter on purpose: the table must say so
    business_passages = lambda text: [(c, None) for c, _ in keep(text)]
    try:
        got, _, _, _ = once([("ghi-chu-doanh-nghiep.md", CASES[0][0] + "\n\n" + CASES[12][0] + "\n", "utf-8")])
    finally:
        business_passages = keep
    bat = not got[-1][placed]
    kept = "Mẩu nào cũng có trong hồ sơ, không rơi mất"           # spoil a written file on purpose: same number of lines, other words
    for name, old, new in ((OUT_FILES[1], "Tôi bán trà", "Chữ lạ"), (OUT_FILES[2], "| Mẩu vào hồ sơ khách |", "| Dòng hỏng |")):
        with tempfile.TemporaryDirectory() as d:
            v, r = pathlib.Path(d) / "vao", pathlib.Path(d) / "ra"; v.mkdir()
            (v / "the.json").write_text('{"the":[{"o":"01","chu":"Tôi bán trà"}]}', encoding="utf-8")
            g = run(v, r); whole = g[-1][kept]
            (r / name).write_text((r / name).read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
            bat = bat and whole and not tu_cham(r, g[2], g[3], g[4], g[1], g[6], v)[2][kept]
    print("⇒ BẢNG TỰ CHẤM %s" % ("bắt được lúc máy xếp sai và lúc tệp bị hỏng" if bat else "KHÔNG bắt được lúc máy xếp sai hay lúc tệp bị hỏng"))
    good = ok == len(CASES) and doc and blank and bat
    print("⇒ TỰ THỬ %s" % ("ĐẠT" if good else "HỎNG, đừng dùng kết quả"))
    return good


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
    manh, nguon, khach, dn, chua_xep, loi, tong_the, dat, tong, _ = run(vao, ra)
    print("GOM  : %d mẩu từ %d nguồn" % (len(manh), len(nguon)))
    for ten, vi_sao in LEFT_OUT:
        print("       CHƯA DÙNG ĐƯỢC %s: %s" % (ten, vi_sao))
    if BLANKS:
        print("       %d chỗ chỉ ghi là chưa có gì, máy tính là chỗ trống: %s%s" % (len(BLANKS), " · ".join("«%s»" % b[:60] for b in BLANKS[:9]), " …" if len(BLANKS) > 9 else ""))
    print("XẾP  : khách %d · doanh nghiệp %d · chưa xếp %d" % (tong_the, len(dn), len(chua_xep)))
    doan = [m["chu"] for m in dn if not m.get("ngan")]
    if doan:
        print("ĐOÁN : %d đoạn về doanh nghiệp không ghi tên ngăn, máy xếp theo từ khoá, đọc lại giúp: %s" % (len(doan), " · ".join("«%s…»" % c[:40] for c in doan[:5])))
    print("SOÁT : %d/4 lỗi đang mắc" % sum(1 for _, m, _ in loi if m))
    print("CHẤM : %d/%d ô đạt" % (dat, tong))
    print("RA   : %s" % ra)
