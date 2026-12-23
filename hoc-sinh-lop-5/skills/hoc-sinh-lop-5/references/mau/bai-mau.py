# Sample lesson, four cards: what, why, how, example. Build it with:
#   python3 ../make_slides.py bai-mau.py a1 a2 a3 a4
# ic(icon, x, y, size, colour) · tx(x, y, text, size, colour, weight) · box(x, y, w, h, fill, stroke) · arrow(path, colour)
# grp(..., step=0) shows at step 1, step=1 at step 2, and so on. Colours: ink, gold, sky, good, bad.

A1 = dict(
    id="a1", kicker="Bài mẫu · AI agent là gì", tags=["WHAT"],
    title="AI agent là nhân viên biết tự làm hết việc",
    view="0 0 720 214",
    steps=["Bạn nói điều mình muốn.", "AI tự chia ra từng bước.", "AI làm, rồi đưa bạn xem."],
    caption="Chatbot chỉ trả lời; AI agent thì làm.",
    stage=grp(ic("person", 40, 46, 84, "gold"), ic("chat", 124, 34, 52, "gold", cls="pulse"), tx(104, 184, "Bạn nói", 18, "gold", 800), step=0)
    + grp(arrow("M196 92 L250 92", "gold", flow=True), ic("robot", 264, 40, 92, "sky", cls="bob"), ic("doc", 362, 56, 58, "sky"), tx(340, 184, "AI chia bước", 18, "sky", 800), step=1)
    + grp(arrow("M436 92 L490 92", "gold", flow=True), ic("laptop", 504, 40, 98, "good"), ic("check", 608, 58, 56, "good"), tx(584, 184, "Đưa bạn xem", 18, "good", 800), step=2),
    notes="<p>Ghi chú cho người dạy: lời giải thích dài, nguồn số liệu, câu hỏi cho lớp thì để ở đây.</p>",
)

A2 = dict(
    id="a2", kicker="Bài mẫu · vì sao cần", tags=["WHY"],
    title="Việc lặp lại ăn mất cả buổi sáng",
    view="0 0 720 214",
    steps=["Trả lời cùng một câu hỏi, ngày mười lần.", "Chép số từ chỗ này sang chỗ kia.", "Tới trưa, việc quan trọng vẫn chưa làm."],
    caption="Việc nào lặp lại mỗi ngày thì giao cho AI trước.",
    stage=grp(*[ic("chat", 24 + i * 58, 56, 54, "bad", cls="shake" if i == 1 else None) for i in range(3)], tx(110, 184, "Hỏi hoài một câu", 18, "bad", 800), step=0)
    + grp(arrow("M212 88 L262 88", "bad", flow=True), ic("table", 276, 48, 72, "ink"), ic("table", 356, 48, 72, "ink"), tx(354, 184, "Chép số", 18, "ink", 800), step=1)
    + grp(arrow("M444 88 L494 88", "bad", flow=True), ic("clock", 508, 42, 86, "bad", cls="pulse"), ic("star", 606, 56, 60, "gold"), tx(588, 184, "Hết buổi sáng", 18, "bad", 800), step=2),
)

A3 = dict(
    id="a3", kicker="Bài mẫu · cách làm", tags=["HOW"],
    title="Giao việc cho AI bằng bốn câu",
    view="0 0 720 200",
    steps=["Tôi muốn kết quả gì?", "Lấy dữ liệu ở đâu?", "Việc nào phải hỏi tôi trước?", "Thế nào là xong?"],
    caption="Thiếu câu thứ ba thì AI hay làm quá tay.",
    stage=grp(ic("star", 46, 40, 84, "gold", cls="pulse"), tx(88, 170, "Kết quả", 18, "gold", 800), step=0)
    + grp(ic("book", 222, 40, 84, "sky"), tx(264, 170, "Dữ liệu", 18, "sky", 800), step=1)
    + grp(ic("hand", 398, 40, 84, "bad"), tx(440, 170, "Hỏi trước", 18, "bad", 800), step=2)
    + grp(ic("check", 574, 40, 84, "good"), tx(616, 170, "Xong", 18, "good", 800), step=3),
)

A4 = dict(
    id="a4", kicker="Bài mẫu · ví dụ, số là giả định", tags=["VÍ DỤ"],
    title="Người dạy online có lại một buổi sáng",
    view="0 0 720 214",
    steps=["Trước: tự nhắn nhắc lịch cho 20 học viên.", "Nay: AI soạn sẵn 20 tin nhắc.", "Người dạy đọc lại, duyệt rồi gửi."],
    caption="AI soạn, người duyệt rồi mới gửi.",
    stage=grp(ic("person", 30, 46, 84, "ink"), ic("phone", 118, 52, 66, "bad", cls="shake"), tx(106, 184, "Tự nhắn 20 tin", 18, "bad", 800), step=0)
    + grp(arrow("M204 92 L258 92", "gold", flow=True), ic("robot", 272, 42, 88, "sky", cls="bob"), ic("chat", 366, 54, 58, "sky"), tx(346, 184, "AI soạn", 18, "sky", 800), step=1)
    + grp(arrow("M440 92 L494 92", "gold", flow=True), ic("person", 508, 46, 84, "good"), ic("check", 598, 58, 56, "good"), tx(580, 184, "Duyệt, gửi", 18, "good", 800), step=2),
)

for _c in (A1, A2, A3, A4):
    _c["title"] = _c["title"].upper()

PAGE = dict(
    title="Bài Mẫu Học Sinh Lớp 5",
    kicker="Bài mẫu",
    h1="Giao việc cho AI, dễ như lớp 5",
    lead="Bấm «Bước tiếp» để xem từng lớp hình hiện ra.",
    blocks=[{"card": A1}, {"card": A2}, {"card": A3}, {"card": A4}],
    sources=["Bài mẫu đi kèm skill; ví dụ và con số là giả định."],
)
