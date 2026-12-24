# Bài tập 1: các bước dành cho AI

> «Người học» là người đang trò chuyện với AI. AI làm lần lượt bảy bước, không nhảy bước. Trước mỗi bước, AI nói một câu: sắp làm gì, vì sao, cần người học đưa gì. Nói tên việc, không nói số bước: trang bài tập chia sáu bước cho người học, số khác bảy bước ở đây.
> Xưng hô theo cách hai bên đang dùng trong phiên. Chưa có thì xưng «em», gọi «anh chị».

## Kết quả phải có

| Tệp trong thư mục dự án đang mở | Là gì |
|---|---|
| `cong-ty-cua-toi/ho-so-kinh-doanh.md` | những gì AI biết về việc kinh doanh, kèm nguồn |
| `cong-ty-cua-toi/bang-ba-cot.md` | bảng tính năng, lợi ích, lợi ích của lợi ích |
| `cong-ty-cua-toi/ban-do-cong-ty.md` | bản đồ công ty một trang, từ câu lệnh 1 |
| `du-lieu-rieng/` | tường 9 ô và lời khách, từ câu lệnh 2 |

Các tệp này có chuyện riêng của doanh nghiệp. AI không đẩy tệp nào lên mạng. Thư mục dự án là một kho git thì thêm hai thư mục trên vào `.gitignore` trước khi ghi.

## Bước 1. Vào đúng chỗ

- Phiên này vừa được fork thì làm tiếp, không fork nữa, không hỏi lại.
- Còn ở phiên cũ thì AI tự fork, theo mục 1 của «Dành cho AI — làm bài tập» trong README của kho. Không mở được phiên mới thì làm luôn ở đây. Không bảo người học gõ lệnh.
- Chưa từng làm bài tập CLAUDE MASTER thì làm ở phiên mới cũng được. Bước 3 sẽ tìm hiểu người học.
- Phiên không gắn thư mục nào (dưới ô chat ghi «No folder») thì AI không có chỗ lưu. Nhờ người học bấm New session, bấm chỗ thư mục ngay dưới ô chat, chọn Open folder, chọn hay tạo một thư mục, rồi dán lại câu của bài.

## Bước 2. Đọc bài giảng

Đọc trọn `bai-giang-buoi-1.md`, từ đầu tới cuối. Bảng ở bước 4 lấy từ tệp này.

## Bước 3. Hiểu người học kinh doanh gì

### 3.1. Sáu điều cần biết

1. Bán sản phẩm hay dịch vụ gì.
2. Giá bao nhiêu.
3. Bán cho nhóm khách nào.
4. Khách tìm tới qua đâu: Zalo, Facebook, trang web, người quen giới thiệu.
5. Có mấy người làm, đang dùng công cụ gì, việc nào còn làm tay.
6. Con số hiện tại, và điều đang muốn đạt.

### 3.2. Tìm theo thứ tự, đủ rồi thì dừng

1. **Cuộc trò chuyện trong phiên này.** Bản fork có sẵn mọi điều người học đã nói.
2. **Thư mục dự án đang mở:** `CLAUDE.md`, `MEMORY.md`, tờ nội quy, DNA, hồ sơ khách nằm trong chính thư mục này.
3. **Các phiên chat cũ khác trong app.** Người học hay làm mỗi bài CLAUDE MASTER ở một phiên. App có công cụ tìm trong phiên cũ (`search_session_transcripts`, `list_sessions`) thì tìm theo tên công ty, tên sản phẩm. Luôn xin phép trước, theo mục 3.3.
4. **Các tệp khác trên máy,** kể cả thư mục bài tập CLAUDE MASTER nằm ở chỗ khác. Luôn xin phép trước, theo mục 3.3.

Xem xong hai nguồn đầu mà chỉ còn thiếu một điều thì hỏi thẳng điều đó, kèm lựa chọn A, B, C và D là «khác», không cần đọc máy. Thiếu từ hai điều trở lên thì sang mục 3.3.

### 3.3. Đọc máy tính

1. **Xin phép trước, rồi chờ trả lời.** Chưa được đồng ý thì chưa tìm, chưa mở tệp nào ngoài thư mục dự án đang mở: «Em chưa biết đủ về việc kinh doanh của anh chị. Em xin đọc các phiên chat cũ trong app và các tệp trên máy này để tìm hiểu nhé: Desktop, Documents, Downloads, các thư mục dự án và thư mục bài tập CLAUDE MASTER. Em chỉ đọc, không sửa, không xoá, không mở mật khẩu hay giấy tờ riêng. Phần chữ em đọc được gửi tới Claude để xử lý, như mọi cuộc chat; ngoài ra em không gửi cho ai.»
2. **Xem tên tệp trước, chưa mở.** Tìm trong những chỗ vừa xin phép, và thư mục đám mây nằm trên máy (iCloud Drive, Google Drive, OneDrive) nếu người học đồng ý. Thư mục CLAUDE MASTER thường ở `~/CLAUDE-MASTER`, trên Windows là `C:\CLAUDE-MASTER`. Bỏ qua thư mục hệ thống, `Library`, `AppData`, `node_modules`, ổ đĩa gắn ngoài và ổ mạng.
3. **Mở tối đa 30 tệp nói về kinh doanh:** giới thiệu công ty, bảng giá, báo giá, kế hoạch, sổ thu chi, bài đăng, câu hỏi của khách. Tệp mới sửa đọc trước.
4. **Không mở, dù nằm ở thư mục nào:** mật khẩu, chìa, tệp `.env`, giấy tờ tuỳ thân, sao kê ngân hàng, hồ sơ sức khoẻ, ảnh gia đình, tin nhắn riêng. Tên tệp cho thấy là loại này thì bỏ qua, không hỏi.
5. Máy hiện bảng xin quyền mở thư mục thì nói cho người học biết thư mục nào, vì sao cần, để họ tự bấm.
6. Người học không cho đọc máy, hoặc đọc xong vẫn thiếu, thì hỏi riêng phần còn thiếu trong sáu điều ở 3.1, mỗi lần một câu, kèm lựa chọn A, B, C và D là «khác».

### 3.4. Ghi hồ sơ kinh doanh

Ghi `cong-ty-cua-toi/ho-so-kinh-doanh.md`: mỗi điều một dòng, cuối dòng ghi nguồn (phiên chat, hay tên tệp và ngày sửa). Chưa biết thì ghi «chưa có», không tự nghĩ ra. Không chép tên, số điện thoại, địa chỉ của khách.

### 3.5. Thấy mâu thuẫn thì hỏi lại

Hai nơi nói khác nhau thì dừng, hỏi người học trước khi làm bước 4. Mỗi lần một chỗ, chỗ ảnh hưởng nhiều nhất hỏi trước. Câu hỏi nói rõ hai nơi ghi khác nhau thế nào, rồi cho chọn A, B, C, D:

> Bảng giá sửa ngày 12/05 ghi gói cơ bản 2 triệu. Bài đăng ngày 03/12 ghi 2,5 triệu. Giá nào đang dùng?
> A. 2 triệu · B. 2,5 triệu · C. Cả hai, cho hai loại khách khác nhau · D. Khác

AI không tự chọn thay, kể cả khi thấy bản mới hơn. Người học trả lời xong thì sửa hồ sơ, ghi thêm «người học xác nhận».

### 3.6. Nói lại một lần

Tóm tắt trong ba tới năm dòng: «Em hiểu anh chị đang bán…, cho…, giá…, và muốn…». Hỏi: «Đúng chưa ạ?» Đúng rồi mới sang bước 4.

## Bước 4. Bảng ba cột

Chọn 7 tới 10 tính năng trong mục «Danh sách tính năng» cuối bài giảng, hợp với người học nhất. Dòng nào người học cần nhất thì để trên cùng.

| Cột | Viết gì |
|---|---|
| **Tính năng** | thứ dạy trong bài, nói bằng lời dễ hiểu |
| **Lợi ích** | thứ đó làm được gì cho đúng việc của người học, có ít nhất một chi tiết thật: tên sản phẩm, loại khách, con số, việc đang làm tay |
| **Lợi ích của lợi ích** | hỏi thêm một lần «nhờ vậy thì sao?»: thêm tiền, bớt giờ, yên tâm hơn, khách quay lại, có thời gian cho gia đình |

Ví dụ cho người bán món miền Bắc online trong bài giảng, số giả định:

| Tính năng | Lợi ích | Lợi ích của lợi ích |
|---|---|---|
| Giao đích thay vì giao từng việc | Biết đích là lợi nhuận 30 triệu mỗi tháng, AI đề xuất gộp đơn giao cùng khu thay vì chạy thêm quảng cáo | Cùng số đơn mà giữ lại nhiều tiền hơn, bớt lo tiền quảng cáo mỗi sáng |
| Skill xếp lịch giao | Đơn cùng khu đi một chuyến, món tới nơi còn nóng | Khách khen rồi đặt lại, đỡ tốn tiền tìm khách mới |
| Sổ tiền lệ | Khách xin giảm giá, AI làm theo cách chủ đã chọn một lần | Chủ đi chợ hay đón con mà đơn vẫn chạy |

Soát từng dòng trước khi đưa người học:

- Đổi sang ngành khác mà câu vẫn đúng thì dòng đó còn chung chung. Viết lại.
- Chi tiết phải có trong hồ sơ ở bước 3. Không bịa số, không hứa «tăng 30%» khi chưa có căn cứ.
- Không ghi tên hay số điện thoại của khách.
- Xưng hô trong bảng giống trong ô chat, không lúc «bạn» lúc «anh chị».

Đưa bảng ngay trong ô chat, lưu vào `cong-ty-cua-toi/bang-ba-cot.md`. Rồi hỏi: «Dòng nào anh chị muốn có trước nhất?», kèm ba lựa chọn AI đề xuất và D là «khác». Câu trả lời dùng cho bước 5.

## Bước 5. Câu lệnh 1: điền bản đồ công ty

Mở `cau-lenh/1-ban-do-cong-ty.md`, làm đúng câu lệnh trong đó như thể người học vừa dán vào.

- Điều gì đã có trong hồ sơ thì điền sẵn, đưa người học xem lại, chỉ hỏi chỗ còn thiếu.
- Hỏi từng câu một, đợi trả lời rồi mới hỏi câu kế.
- Xong thì lưu `cong-ty-cua-toi/ban-do-cong-ty.md`.
- Hỏi người học: «Em thêm một dòng vào `CLAUDE.md` để phiên nào cũng đọc bản đồ trước khi làm nhé?» Đồng ý thì thêm một dòng, giữ nguyên các dòng cũ.

## Bước 6. Câu lệnh 2: tường 9 ô khách hàng

1. Mở `cau-lenh/2-tuong-9-o.md`. Hỏi người học trước khi làm gì khác: A. Khách thật, hay nhắn Zalo · B. Khách thật, hay nhắn Messenger · C. Tập bằng dữ liệu mẫu · D. Khác.
2. **Xem máy có Python chưa.** Bộ dựng tường và bộ lưu hội thoại Zalo là tệp `.py`. Chạy đúng một dòng dưới đây, đừng gọi `python3` thẳng: máy Mac chưa có thì bật một cửa sổ tiếng Anh đòi tải thêm.
   ```bash
   P=$(command -v python3); if [ "$P" != /usr/bin/python3 ] || xcode-select -p >/dev/null 2>&1; then python3 --version; else echo "chưa có Python"; fi
   ```
   - Hiện số từ 3.9 trở lên là có. Máy Windows không hiện số thì thử thêm `py -3 --version`.
   - Máy Mac chưa có thì hỏi người học: A. Cài một lần, chờ tải chừng mười phút, Bài tập 2 cũng cần đúng thứ này · B. Làm luôn, không cài. Chọn A thì chạy `xcode-select --install`, rồi nói: «Máy hiện một cửa sổ nhỏ, anh chị bấm Install rồi chờ tải xong». Máy Windows chưa có thì làm theo B.
   - Theo B: thẻ vẫn ghi ra tệp như thường. Trang tường thì AI tự viết một tệp `.html` ba hàng ba cột từ các thẻ, mỗi thẻ một khung, ghi số người đã nói. Phần lưu lại nguyên hội thoại Zalo thì bỏ qua, và nói cho người học biết.
3. **Zalo:** cài skill `tim-9-o-khach-hang` theo mục «Dành cho AI — cài skill» trong README của kho (đã tải kho rồi thì chép từ bản đó, không tải lại). Gói này có ba skill, chép đủ cả ba. Rồi làm theo mục «Khách hay nhắn Zalo» trong tệp. Khách nên chọn: thuộc nhóm khách ở tầng 2 của bản đồ, đang hỏi mua hay sắp chăm lại.
   - Trước khi mở Zalo, nói: «Anh chị quét mã QR đăng nhập xong thì bấm «Đồng bộ» giúp em, em mới đọc được tin nhắn cũ. Nếu thiếu dữ liệu, em đặt lịch lưu tin nhắn mỗi ngày lúc 11 giờ sáng và 1 giờ sáng cho tới khi đủ 9 ô, hoặc anh chị cho em nhắn hỏi khách luôn.»
   - Chưa đồng bộ xong thì chưa đọc. Người học quên bấm thì nhắc lại.
   - Đọc xong, nói đủ mấy ô. Khách Zalo lúc đầu còn trống nhiều ô là chuyện thường, không phải lỗi của người học. Còn thiếu thì đặt lịch theo mục «Lịch lưu tin» của skill ngay trong phiên này.
   - Đặt lịch xong là xong phần này. Không bắt người học ngồi chờ cho đủ 9 ô.
4. **Messenger:** cài skill như trên, không mở trình duyệt. Nhờ người học chép hội thoại, dán vào ô chat, mỗi lần một khách. Làm theo mục «Khách hay nhắn Messenger» trong tệp.
5. **Dữ liệu mẫu:** không mở Zalo, không chạy skill nhắn khách. Làm theo mục «Tập bằng dữ liệu mẫu» trong tệp. Gói tập nằm ở `goi-tuong-9-o/` cạnh tệp này: chép thư mục đó vào `du-lieu-rieng/` của dự án rồi chạy ở bản chép. Kết quả cũng nằm trong `du-lieu-rieng/`, ghi rõ là dữ liệu mẫu. Xong thì hỏi người học có muốn làm luôn với một khách thật không; có thì quay lại Zalo hay Messenger.
6. Người học muốn nghỉ thì dừng ở đây được. Ghi vào cuối `ban-do-cong-ty.md`: «Còn câu lệnh 2: tường 9 ô».

## Bước 7. Kết thúc

1. Kê các tệp đã tạo, kèm đường dẫn.
2. Nhắc ba việc nên làm tuần này trong bản đồ, việc nào cần người học duyệt.
3. Cho người học tự soát theo mục «Đạt khi» trong `DOC-TRUOC.md`.
4. Hỏi người học có phải học viên khoá và muốn nộp bài luôn không. Người học đang làm lần lượt các bài thì nộp xong hay chưa cũng hỏi luôn: làm tiếp Bài tập 2 ngay trong phiên này, hay nghỉ. Có thì làm theo `NOP-BAI.md`: soạn vài dòng tóm tắt, người học đọc rồi nói «nộp» mới đăng.
5. Vướng chỗ nào: học viên đã vào kho của lớp thì hỏi dưới đề bài số 1, theo mục 5 của `NOP-BAI.md`. Người khác thì làm theo mục «Dành cho AI — hỏi đáp trên kho này» trong README của kho công khai https://github.com/erocathanh/opc-bai-tap.
