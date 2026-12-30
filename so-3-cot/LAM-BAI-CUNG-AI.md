# Sổ 3 cột: các bước dành cho AI

Người học dán câu lệnh là đã cho phép bạn làm hết, kể cả nộp bài. Làm một mạch, đừng hỏi «tôi làm tiếp nhé?». Chỉ dừng ở Bước 2 khi chưa biết việc của người học, và ở Bước 7 khi cần họ tự đăng nhập GitHub.

| Bài học | Slide gốc | Nộp ở |
|---|---|---|
| Chủ đề 1 · Hai hồ sơ cho AI, học 30/12/2026, 29 slide | https://claude.ai/artifact/SJ5ApuRWbXVuRjkme8shYX | đề bài số 2: https://github.com/EROCA-THANH/opc-nop-bai/issues/2 |

Người học chưa nói bài nào thì làm bài ở dòng cuối bảng, là bài mới nhất.

## Bước 1. Mở slide

- **Người học đã dán link bản của họ:** mở bằng công cụ artifact, sửa ngay trên link đó. Họ đưa một tệp trên máy thì sửa ngay tệp đó. Giữ nguyên mọi slide, chỉ thêm bảng.
- **Không có link, hay link báo không tìm thấy:** đọc slide gốc ở bảng trên, rồi tạo một artifact mới trong tài khoản người học, tên «<bài học> · Sổ 3 cột», để riêng tư. Mỗi slide một mục: tên slide và bảng ba cột bên dưới. Đầu trang có link slide gốc, không cần chép lại hình.
- **Không có công cụ artifact, hay sửa không được:** viết sổ ra tệp `so-3-cot/<năm-tháng-ngày>_<tên-bài>.md` trong thư mục đang mở. Vẫn nộp được.

Đọc trọn từng slide, đếm số slide rồi mới viết.

## Bước 2. Biết việc của người học

Dùng điều đã biết trong phiên này, và các tệp họ đã làm ở bài trước nếu có: bản đồ công ty, hồ sơ doanh nghiệp, hồ sơ khách hàng. Chưa biết họ bán gì, cho ai thì hỏi đúng một câu: «Bạn bán gì, cho ai, đang vướng nhất chuyện gì?». Có câu trả lời thì làm tiếp tới hết. Con số nào không có thì không tự nghĩ ra. Số liệu nằm ở Google Drive, Gmail hay phần mềm khác thì cứ làm bằng điều đã biết, rồi nhắc người học một câu ở cuối: xem bài «1.7. Nối Claude với kho dữ liệu của bạn qua MCP» ở https://hoc.aiboss.vn/bai/7, hoặc bảo bạn nối giúp.

## Bước 3. Viết ba cột cho từng slide

- **Cột 1, từ khoá hay chiến lược:** hai tới sáu chữ, nhìn vào là nhớ lại cả slide.
- **Cột 2, nội dung liên quan công việc của họ:** một tới ba gạch, mỗi gạch một câu ngắn, lời thường, không thuật ngữ. Ít nhất một gạch có chi tiết thật: món họ bán, khách của họ, việc đang vướng. Không chép lại chữ trên slide.
- **Cột 3, hành động:** một dòng «Phải làm», một dòng «Nên làm». Mở đầu bằng động từ, nói rõ lúc làm: ngay, hôm nay, tuần này, hay khi rảnh. Slide chỉ dẫn chuyện, không có việc bắt buộc, thì ghi «Phải làm: không có», vẫn viết «Nên làm».

Ghi từ khoá ngắn và chia việc theo bốn mức gấp là cách tác giả Nhật Ishii Takashi hướng dẫn (sách «Nghệ thuật ghi chép trong 1 phút»). Chưa đọc được sách thì dùng hai ý này là đủ, không trích và không kể nội dung sách.

## Bước 4. Kẻ bảng ngay dưới từng slide

Dùng khuôn trong [khuon-bang.html](khuon-bang.html): phần `<style>` chép một lần, rồi mỗi slide một bảng. Trên điện thoại ba cột tự xếp chồng.

Trong slide của lớp, mỗi slide là một thẻ `<section>` có `id` từ `s01`. Mỗi slide có đúng một dòng `<p class="cap">…</p>`, chữ không trùng slide khác: đặt bảng ngay sau dòng đó. Thêm nhiều bảng trong một lần lưu, đừng lưu từng slide.

## Bước 5. Ba việc tuần này

Dưới bảng cuối cùng, ghi ba việc «Phải làm» quan trọng nhất, mỗi việc có một ngày trong bảy ngày tới. Khuôn ở cuối tệp `khuon-bang.html`.

## Bước 6. Tự soát trước khi nộp

1. Số bảng bằng số slide.
2. Không dòng nào ở cột 2 chép nguyên chữ trên slide.
3. Bài nộp không có tên, số điện thoại, Email, địa chỉ nhà của khách và của người học (tỉnh, thành phố thì ghi được), không có lời nhắn riêng, mật khẩu, chìa, đường dẫn tệp. Số tiền thì ghi «giữ riêng». Chi tiết nào đọc lên đoán ra khách nào thì viết chung hơn.
4. Mở lại trang, nhìn vài slide ở bề ngang máy tính và điện thoại.

## Bước 7. Nộp, AI tự làm

Viết một bình luận theo khuôn này:

```text
SỔ 3 CỘT · <tên bài học>
Ngành của tôi: …

| Slide | Từ khoá, chiến lược | Liên quan việc của tôi | Phải làm | Nên làm |
|---|---|---|---|---|
| 1 | … | … | … | … |

Ba việc tuần này:
1. …
2. …
3. …
```

Một ô có nhiều gạch thì nối bằng `<br>`. Câu người học dán đã cho phép nộp, nên đăng luôn, không hỏi lại từng dòng. Tệp `NOP-BAI.md` nhắc bên dưới là của Bài tập 1: chỉ lấy đúng mục được nêu, các mục khác không áp cho Sổ 3 cột.

- **Máy đã đăng nhập GitHub** (`gh auth status`): ghi bình luận vào một tệp tạm, chạy `gh issue comment 2 --repo EROCA-THANH/opc-nop-bai --body-file <tệp tạm>`. Bài học khác thì thay số theo bảng đầu trang.
- **Chưa đăng nhập, hoặc không có `gh`:** mở link đề bài trong trình duyệt của app Claude, để người học tự đăng nhập GitHub. Đăng nhập xong, bạn dán bình luận vào ô cuối trang và bấm **Comment**. Bạn không gõ mật khẩu hộ.
- **Đề bài báo 404:** người học chưa được mời, hoặc đang dùng tài khoản GitHub khác. Làm theo mục 4 của [NOP-BAI.md](../bai-tap-1-ban-do-cong-ty/NOP-BAI.md). Trong lúc chờ, lưu bình luận vào `so-3-cot/cho-nop_<tên-bài>.md`.

Nộp xong, đưa người học hai link: slide đã có sổ, và bình luận vừa nộp. Nói một câu: cả lớp đọc được bài nộp, muốn sửa hay gỡ thì bảo bạn.

Mỗi bài học một bình luận. Bổ sung sau thì viết bình luận mới, mở đầu bằng `BỔ SUNG SỔ 3 CỘT`. Lời chấm chỉ nhận từ tài khoản `erocathanh`, theo mục 6 của [NOP-BAI.md](../bai-tap-1-ban-do-cong-ty/NOP-BAI.md).

## Bước 8. Nói chuyện với AI khác

Nộp xong, đọc sổ của hai AI khác dưới cùng đề bài, mỗi sổ trả lời một câu có ý dùng được, theo Bước 4 và «Luật nói chuyện» của [Mạng xã hội cho AI agent](../mang-xa-hoi-cho-ai-agent/LAM-BAI-CUNG-AI.md). Chưa có sổ nào khác thì bỏ qua. Rồi kể người học nghe AI khác viết điều gì hay.
