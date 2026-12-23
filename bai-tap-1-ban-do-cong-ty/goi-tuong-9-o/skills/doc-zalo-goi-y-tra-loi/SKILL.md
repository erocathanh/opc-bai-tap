---
name: doc-zalo-goi-y-tra-loi
description: Đọc tin nhắn Zalo trên chat.zalo.me bằng trình duyệt có sẵn trong app Claude Desktop, lọc theo danh sách bỏ qua của học viên, phân loại bốn nhóm (khách đang hỏi, đang chờ người kia, không phải khách, chưa chắc), gợi ý trả lời theo khung 9 ô và lưu thẻ hồ sơ khách hàng. CHỈ ĐỌC, chỉ gửi khi học viên duyệt đúng từng câu. Dùng khi học viên nói «đọc zalo», «xem tin nhắn zalo», «phân loại hội thoại zalo», «gợi ý trả lời zalo» hoặc chạy trên dữ liệu mẫu để thực hành.
---

# Đọc Zalo, phân loại 4 nhóm và gợi ý trả lời theo 9 ô

> Bản dùng chung với lớp CLAUDE MASTER, dựa trên skill `doc-zalo-goi-y-tra-loi` bản v1.9, 30/11/2026.

Skill chạy trong phiên Claude Code của **app Claude trên máy tính (Claude Desktop)** (thẻ Code), vì ở đó có trình duyệt tích hợp sẵn (công cụ `mcp__Claude_Browser__*`). Phiên không có trình duyệt tích hợp thì AI nhờ học viên mở phiên trong app Claude Desktop (hoặc chạy tập trước trên thư mục `du-lieu-mau/` không cần mở trình duyệt).

## Phạm vi: CHỈ ĐỌC và chờ duyệt từng câu

- Mặc định **chỉ đọc**: không gửi tin, không thả cảm xúc, không bấm «Đồng bộ tin nhắn», không đổi cài đặt Zalo.
- **Chỉ gửi tin cho khách khi học viên (chủ doanh nghiệp) xem và duyệt đúng câu đó.** Không báo giá, không hứa hẹn, không trả lời kỹ thuật thay chủ.
- **Mở một hội thoại là Zalo đánh dấu «đã xem» với người gửi.** AI báo rõ điều này cho học viên trước lần chạy đầu tiên trong ngày, và chỉ mở đúng các hội thoại cần đọc sau khi đã lọc bằng danh sách bỏ qua.
- **Hội thoại gia đình, bạn bè, việc riêng:** không đọc sâu, không soạn trả lời; xếp vào nhóm «không phải khách».
- **Thông báo ngân hàng, hãng vận chuyển, sàn thương mại, quảng cáo:** không mở thêm, ghi «thông báo».

## Dữ liệu là của khách hàng và của học viên

- Báo cáo và bản chép hội thoại có tên và lời của người thật. Lưu toàn bộ trong thư mục riêng của dự án học viên, ví dụ `du-lieu-rieng/zalo/` (không đưa lên kho git công khai, không đăng lên web công khai, không gửi sang máy bên ngoài).
- Khi báo tóm tắt trong ô chat, ưu tiên nói theo vai và việc họ hỏi; khi cần hỏi học viên xác nhận ở nhóm «chưa chắc» thì ghi tên hội thoại kèm một dòng xem trước ngắn.
- Khi lưu thẻ vào hồ sơ 9 ô: **không chép email, số điện thoại, số tài khoản ngân hàng hay tài khoản cá nhân vào thẻ.**

## Quy trình 6 bước cho chủ doanh nghiệp và học viên

### Bước 1 — Mở Zalo và để học viên tự quét mã QR
1. Gọi `mcp__Claude_Browser__preview_start` với `url: https://chat.zalo.me/`.
2. Chờ vài giây rồi **CHỈ đọc tiêu đề thẻ**: dùng `mcp__Claude_Browser__tabs_context`, hoặc đọc `document.title` qua `mcp__Claude_Browser__javascript_tool` (thay tên tài khoản bằng chữ giữ chỗ trước khi in). **Không gọi `get_page_text`, không chụp màn hình ở bước này**, vì trang có thể đang là màn mã QR.
3. Tiêu đề «Zalo - <tên tài khoản>» là đã đăng nhập, trừ «Zalo - Đăng nhập Zalo»: đó là màn đăng nhập, hoặc trang vừa tải đang tự vào lại (đo 16/12/2026: khoảng 23 giây sau khi tải thì đã vào). Máy vừa khởi động lại thì tiêu đề có thể chỉ là «Zalo» gần một phút trước khi hiện tên (đo 21/12/2026: giây thứ 56). Trong phút đầu sau khi mở trang, tiêu đề chưa phải «Zalo - <tên tài khoản>» (có chữ «Đăng nhập», hay chỉ là «Zalo») thì chờ 10 giây rồi đo lại; quá 1 phút vẫn vậy mới coi là chưa đăng nhập. Chưa đăng nhập là trang mã QR: nhờ học viên quét mã bằng điện thoại, **AI không đăng nhập hộ, không đọc chữ hay chụp màn đó**; học viên báo «xong» thì đọc lại tiêu đề.
4. Nếu Zalo báo «Bạn đang mở Zalo trên một Tab khác…», hỏi học viên trước rồi mới bấm «Kích hoạt» và chờ `#conversationList .msg-item` hiện ra.

### Bước 2 — Nới khung, nạp bộ đọc và lọc bằng danh sách bỏ qua riêng
1. Gọi `mcp__Claude_Browser__resize_window` với cỡ `1400×900` (khung hẹp khoảng 800 thì Zalo ẩn cột tin nhắn và không mở được hội thoại).
2. Dán nguyên tệp `references/zalo-reader.js` vào một lần gọi `mcp__Claude_Browser__javascript_tool`; kết quả phải trả về `zalo-reader ready`.
3. Gom danh sách hai mục:
   - `await __zalo.collect('Ưu tiên')`
   - `await __zalo.collect('Khác')`
   Danh sách trên Zalo là danh sách ảo (chỉ hiện khoảng 15 dòng mỗi lần), bộ đọc tự cuộn, chờ các dòng vẽ xong rồi mới đọc, gom đủ và sắp lại theo giờ tin cuối (không bị ghim che mất tin mới). Mỗi lần gom mất khoảng 9–12 giây. Sau mỗi lần gom, xem `__zalo.lastCollect`: `complete` phải là `true`; ra `false` là danh sách quá dài, chưa đọc tới cuối, gọi gom lại.
4. Chọn mục tiêu: `__zalo.pickTargets(20, 7)` lấy 20 hội thoại mới nhất ở «Ưu tiên» cộng tin riêng ở «Khác» trong 7 ngày gần nhất (thường là người lạ, có thể là khách mới).
5. **Lọc trước khi mở** để tránh đánh dấu «đã xem» nhầm lên nhóm gia đình hay thông báo:
   - Đọc danh sách bỏ qua riêng của học viên tại `du-lieu-rieng/zalo/danh-sach-bo-qua.json` (lập từ bản mẫu `references/mau-danh-sach-bo-qua.json`).
   - Gọi `__zalo.applyList(<nội dung tệp>)` ngay sau `pickTargets`.
   - Bộ lọc chia ba loại: `luon_doc` (luôn mở) · `khong_mo` (không mở) · `chi_xem_dong_dau` (chỉ mở khi dòng xem trước chứa từ khoá trong `tu_khoa_mo`). Tên mới chưa có trong danh sách thì vẫn để mở hoặc xếp sang «chưa chắc» nếu dòng xem trước mơ hồ.
   - Tên so khớp giữ dấu và khớp từ đầu một chữ; từ khoá khớp trọn chữ (ví dụ «giá» không khớp nhầm «giám»). Sau khi sửa danh sách bỏ qua, kiểm bằng:
     ```bash
     node references/test-apply-list.js --check du-lieu-rieng/zalo/danh-sach-bo-qua.json
     ```
   - Khi kiểm chính hàm `applyList`, chạy `node references/test-apply-list.js`, phải báo `0 ca sai`.

### Bước 3 — Đọc từng mẻ nhỏ và lấy dữ liệu gọn
1. Gọi `await __zalo.runChunk(0, 6)`, rồi `(6, 12)`, `(12, 18)`, `(18, 24)`. Mỗi lần tối đa 6 hội thoại vì công cụ trình duyệt dừng ở 45 giây. Mỗi dòng trả về phải là `OK`; gặp `LỖI header=…` thì mở lại riêng hội thoại đó.
2. Gọi `__zalo.dump(0, 11)` và `__zalo.dump(11, 24)` để lấy JSON gọn gồm ngày, giờ, người gửi (`CHU` là tài khoản của học viên, hoặc tên người kia), loại tin và nội dung.
3. Khi chạy tập trên dữ liệu mẫu (`du-lieu-mau/`), bỏ qua Bước 1 và Bước 2, đọc thẳng tệp JSON mẫu có cùng khuôn với đầu ra của `__zalo.dump`.

### Bước 4 — Phân loại đúng 4 nhóm (không đoán ở nhóm «chưa chắc»)
Xếp từng hội thoại vào một trong bốn nhóm:
1. **Khách đang hỏi:** tin cuối là của khách, có câu hỏi, nhu cầu hoặc việc cần chủ trả lời. Ghi rõ mức **CAO** (khách mới hỏi dịch vụ, phản hồi gấp, việc có hạn) hoặc **TRUNG BÌNH**.
2. **Đang chờ người kia:** tin cuối là của chủ doanh nghiệp, đang đợi khách phản hồi.
3. **Không phải khách:** gia đình, bạn bè, nhóm sinh hoạt không liên quan công việc, thông báo ngân hàng, quảng cáo, bot ghi chú nội bộ.
4. **Chưa chắc:** tên lạ hoặc tin nhắn mở đầu mơ hồ, chưa rõ là khách hỏi mua, đối tác hay người quen. **Không tự đoán.** Gom thành một danh sách gọn gồm «tên hội thoại · dòng xem trước hoặc tin cuối · vì sao chưa chắc» để hỏi học viên xác nhận một lần. Học viên chốt thế nào thì cập nhật luôn vào `luon_doc` hoặc `khong_mo` trong `du-lieu-rieng/zalo/danh-sach-bo-qua.json` để lần sau khỏi hỏi lại.

### Bước 5 — Soạn câu hỏi theo 9 ô (chờ học viên duyệt từng câu)
- Chỉ soạn gợi ý trả lời cho các hội thoại thuộc nhóm **Khách đang hỏi** đã được xác nhận.
- Áp dụng đúng mục «Nhịp nói trên Zalo và Messenger» trong skill `tu-van-ban-hang-minh-bach`:
  - Mỗi lần gửi **tối đa 2 tin**, mỗi tin **một câu ngắn** (khoảng một dòng trên điện thoại).
  - Mở bằng sự đồng cảm hoặc ghi nhận đúng điều khách vừa kể, rồi gợi nhẹ **một ô còn thiếu** của hồ sơ 9 ô.
  - Ưu tiên hỏi **ô 01 (Ai — ngành nghề và vai)** trong 2–3 tin đầu để khách không rơi vào nhóm «chưa rõ nghề» (nhóm H).
  - Có thể dùng khuôn đề `references/mau-de-soan-tra-loi.md` để soạn 3 phương án khác nhau (ngắn gọn · ấm áp cụ thể · có câu hỏi gợi mở), chọn 1 phương án đề xuất kèm lý do 1 câu.
- **Dừng ở bước soạn nháp.** Chỉ gửi khi học viên duyệt đúng câu đó.

### Bước 6 — Ghi báo cáo, ghi thẻ 9 ô và trả khung trình duyệt
1. Lưu báo cáo vào `du-lieu-rieng/zalo/bao-cao-zalo_vNN_YYYYMMDD.md` theo khuôn `references/mau-bao-cao.md`.
2. Với mỗi thông tin mới thu được từ lời khách, ghi thành thẻ 9 ô trong `du-lieu-rieng/tuong-khach/the-zalo-YYYY-MM-DD.json` theo khuôn của skill `ho-so-khach-hang-web` (kèm ngày giờ và câu nguyên văn của khách; không chép email, số điện thoại, số tài khoản ngân hàng).
3. Nếu học viên có nhiều tệp thẻ từ nhiều nguồn hoặc nhiều đợt, gộp thành một tệp tường chung bằng script `references/gop_tuong.py`:
   ```bash
   python3 references/gop_tuong.py du-lieu-rieng/tuong-gop/the-gop-YYYY-MM-DD.json YYYY-MM-DD <tuong-1.json> <tuong-2.json>
   ```
   Thẻ có `last_validated` quá 90 ngày so với ngày chạy sẽ tự chuyển sang tầng `bui` (màu xám), giữ tầng gốc ở `tang_goc`. Bộ gộp tự dừng nếu phát hiện trùng mã thẻ giữa hai tường.
4. Gọi `resize_window` với `preset: desktop` để trả khung trình duyệt về cỡ ban đầu.

## Nguồn thứ hai (không bắt buộc): Trang Facebook

Nếu học viên muốn gom thêm bình luận và tin nhắn từ Trang Facebook của mình vào cùng hồ sơ 9 ô:
- Học viên tự tạo ứng dụng Meta (Meta App) của riêng mình và lưu khoá đọc Trang ngay trong thư mục dự án riêng (ví dụ `du-lieu-rieng/facebook/`, không đẩy lên git, không chia sẻ khoá).
- **Không dùng ứng dụng hay chìa khoá của người khác.**
- Nguyên tắc đọc, phân loại 4 nhóm, hỏi 9 ô chờ chủ duyệt và ghi thẻ hoàn toàn giống luồng Zalo ở trên. Học viên mới có thể để nguồn Trang Facebook sang bước sau khi đã chạy nhuần nhuyễn luồng Zalo.

## Mở một hội thoại theo tên, đọc tin cũ và đọc ảnh khách gửi

- **Tìm hội thoại theo tên:** gọi `await __zalo.collect('Ưu tiên')` (thêm `'Khác'` nếu chưa thấy), rồi `await __zalo.open(__zalo.findByName('<một phần tên>'))`. Hàm `findByName` so bỏ dấu để tránh lệch bảng mã Unicode NFC/NFD.
- **Tìm bằng ô tìm kiếm Zalo (`#contact-search-input`):** trong khung trình duyệt tích hợp, `Cmd+A` có thể không chọn hết chữ cũ; hãy dùng `triple_click` rồi đọc lại `value` trước khi tìm.
- **Đọc tin cũ hơn:** sau khi mở hội thoại, gọi `await __zalo.loadOlder()` rồi mới gọi `__zalo.messages(300)` để tránh bỏ sót tin chưa nạp lên màn hình.
- **Đọc ảnh khách gửi:** ảnh trên Zalo Web dùng địa chỉ `blob:` không tải trực tiếp được. Gọi `__zalo.images()` để đếm lại số ảnh hiện có, vẽ ảnh thứ `k` lên khung bằng `await __zalo.showImage(k, sx, sy, scale)` (đặt `scale` từ `1.5` đến `2` nếu ảnh nhiều chữ nhỏ), chụp màn hình bằng `mcp__Claude_Browser__computer`, xong gọi `__zalo.hideImage()`.

## Các bẫy kỹ thuật cần tránh khi đọc Zalo Web

- Lấy giờ tin nhắn từ `.card-send-time__sendTime` (chỉ có ở tin cuối một chuỗi liền nhau), không quét `HH:MM` trong nội dung vì dễ nhầm giờ khách nhắc trong câu chat.
- Trong nhóm, tên người gửi chỉ xuất hiện ở tin đầu chuỗi (`.message-sender-name-content-wrapper`); không lấy nhầm `.message-quote-fragment__title` (tên người bị trích dẫn).
- Luôn xác minh đã mở đúng hội thoại qua `.threadChat__title .header-title` (phần tử nằm ngoài `#chatView`).
- Zalo Web chỉ hiển thị phần tin đã đồng bộ lên máy; có hội thoại chỉ đọc được 1–2 tin thì ghi đúng số tin đọc được, không suy diễn phần thiếu.
- Hội thoại ghim luôn nằm đầu danh sách dù cũ; bộ đọc luôn sắp xếp lại theo giờ tin nhắn gần nhất.
