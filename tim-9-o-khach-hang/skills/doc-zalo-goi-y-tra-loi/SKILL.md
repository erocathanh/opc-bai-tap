---
name: doc-zalo-goi-y-tra-loi
description: Đọc tin nhắn Zalo trên chat.zalo.me bằng trình duyệt có sẵn trong app Claude trên máy tính, phân loại ai đang chờ trả lời, gợi ý câu đáp theo khung 9 ô, lưu hội thoại về máy, đặt lịch đọc và lưu mỗi ngày. CHỈ ĐỌC, không gửi tin. Dùng khi nói «đọc zalo», «xem tin nhắn zalo», «zalo có ai cần trả lời», «gợi ý trả lời zalo», «lưu hội thoại zalo», «đọc zalo mỗi ngày», hoặc chạy trên dữ liệu mẫu để thực hành. Nhắn khách thì dùng cham-soc-khach-qua-zalo.
---

# Đọc Zalo, phân loại 4 nhóm, gợi ý trả lời và lưu tin mỗi ngày

> Bản cho học viên, 23/12/2026. Lấy từ skill cùng tên, bản 1.32, ghế claude-marketing-pm của Eroca Thanh dùng hằng ngày. Nhắn khách thì dùng skill `cham-soc-khach-qua-zalo`, dựng tường 9 ô cho một khách thì dùng `tim-9-o-khach-hang`; cả ba nằm trong thư mục `tim-9-o-khach-hang/skills` của kho bài tập One Person Company.

Skill chạy trong phiên Claude Code của **app Claude trên máy tính (Claude Desktop)** (thẻ Code), vì ở đó có trình duyệt tích hợp sẵn (công cụ `mcp__Claude_Browser__*`). Phiên không có trình duyệt tích hợp thì AI nhờ học viên mở phiên trong app Claude Desktop (hoặc chạy tập trước trên thư mục `du-lieu-mau/` không cần mở trình duyệt).

## Phạm vi: CHỈ ĐỌC và chờ duyệt từng câu

- Mặc định **chỉ đọc**: không gửi tin, không thả cảm xúc, không tự bấm «Đồng bộ tin nhắn» (học viên bấm, xem Bước 1), không đổi cài đặt Zalo.
- **Chỉ gửi tin cho khách khi học viên (chủ doanh nghiệp) xem và duyệt đúng câu đó**, và gửi bằng skill `cham-soc-khach-qua-zalo`. Không báo giá, không hứa hẹn, không trả lời kỹ thuật thay chủ.
- **Mở một hội thoại là Zalo đánh dấu «đã xem» với người gửi.** AI báo rõ điều này cho học viên trước lần chạy đầu tiên trong ngày, và chỉ mở đúng các hội thoại cần đọc sau khi đã lọc bằng danh sách bỏ qua.
- **Hội thoại gia đình, bạn bè, việc riêng:** không đọc sâu, không soạn trả lời; xếp vào nhóm «không phải khách».
- **Thông báo ngân hàng, hãng vận chuyển, sàn thương mại, quảng cáo:** không mở thêm, ghi «thông báo».

## Dữ liệu là của khách hàng và của học viên

- Báo cáo và bản chép hội thoại có tên và lời của người thật. Lưu toàn bộ trong thư mục riêng của dự án học viên, ví dụ `du-lieu-rieng/zalo/` (không đưa lên kho git công khai, không đăng lên web công khai, không gửi sang máy bên ngoài).
- **Mật khẩu khách dán vào chat** (mã điều khiển máy, tài khoản phần mềm) được bộ đọc che thành «[CHE]». Không mở ảnh hay tin gốc để lấy lại, và nhắc học viên bảo khách đổi mật khẩu.
- Khi báo tóm tắt trong ô chat, ưu tiên nói theo vai và việc họ hỏi; khi cần hỏi học viên xác nhận ở nhóm «chưa chắc» thì ghi tên hội thoại kèm một dòng xem trước ngắn.
- Khi lưu thẻ vào hồ sơ 9 ô: **không chép email, số điện thoại, số tài khoản ngân hàng hay tài khoản cá nhân vào thẻ.**

## Quy trình 6 bước cho chủ doanh nghiệp và học viên

### Bước 1 — Mở Zalo và để học viên tự quét mã QR
1. Gọi `mcp__Claude_Browser__preview_start` với `url: https://chat.zalo.me/`.
2. Chờ vài giây rồi hỏi tiêu đề thẻ qua `mcp__Claude_Browser__javascript_tool`, bằng đúng lệnh này (lệnh không in tên tài khoản):
   ```
   (() => { const t = document.title.normalize('NFC'); return /Đăng nhập/i.test(t) ? 'MAN DANG NHAP' : /Zalo - /.test(t) ? 'DA VAO' : 'KHAC'; })()
   ```
   Ra `DA VAO` là đã đăng nhập. Ra chữ khác thì chờ 10 giây rồi đo lại, quá 1 phút vẫn vậy mới coi là chưa đăng nhập, vì trang vừa tải hay máy vừa khởi động cần gần một phút để tự vào lại. **Không gọi `get_page_text`, không chụp màn hình ở bước này**: trang có thể đang là màn mã QR.
3. Chưa đăng nhập: gọi `mcp__ccd_view__show_pane` với `pane: "preview"` để học viên thấy khung, nhờ học viên quét mã QR bằng app Zalo trên điện thoại. **AI không đăng nhập hộ, không đọc chữ hay chụp màn đó.** Học viên báo «xong» thì đo lại như mục 2.
4. **Vừa đăng nhập xong thì nhờ học viên bấm «Đồng bộ»** (dòng «Đồng bộ tin nhắn» trên khung Zalo), rồi xác nhận trên điện thoại. Chưa đồng bộ thì chỉ thấy vài tin gần nhất. Chờ học viên nói «xong» mới sang Bước 2; gom danh sách hai lần cách nhau một phút, số hội thoại đứng yên là đồng bộ xong (đo 20/12/2026: 109 lên 142 hội thoại). Đồng bộ thường chỉ kéo về tin vài tuần gần đây.
5. Nếu Zalo báo «Bạn đang mở Zalo trên một Tab khác…», hỏi học viên trước rồi mới bấm «Kích hoạt» và chờ `#conversationList .msg-item` hiện ra.

### Bước 2 — Nới khung, nạp bộ đọc và lọc bằng danh sách bỏ qua riêng
1. Gọi `mcp__Claude_Browser__resize_window` với cỡ `1400×900` (khung hẹp khoảng 800 thì Zalo ẩn cột tin nhắn và không mở được hội thoại).
2. **Nạp bộ đọc** `references/zalo-reader.js`, phải trả về `zalo-reader ready`. Làm lúc chưa mở hội thoại nào của khách. Nạp thẳng từ tệp, không chép mã ra (nhanh, đúng từng chữ, không gửi gì đi). Các công cụ dưới đây đều thuộc `mcp__Claude_Browser__`, chưa thấy thì `ToolSearch` với `select:mcp__Claude_Browser__find,mcp__Claude_Browser__file_upload`:
   a. Chạy `javascript_tool` để tạo ô chọn tệp riêng của mình, nằm ngoài các ô của Zalo:
      ```
      (() => { document.getElementById('__mkfile')?.remove(); const e = document.createElement('input'); e.type = 'file'; e.id = '__mkfile'; e.setAttribute('aria-label', 'mk reader file input'); for (const t of ['input', 'change', 'drop', 'dragover']) e.addEventListener(t, v => v.stopImmediatePropagation(), true); Object.assign(e.style, { position: 'fixed', left: '4px', bottom: '4px', zIndex: '2147483647' }); document.body.appendChild(e); return 'ready'; })()
      ```
   b. Gọi `find` với `query` là `mk reader file input`. Phải ra **đúng một** kết quả mang nhãn đó, lấy `ref`. Ra khác thì dừng, vì ô còn lại là chỗ gửi tệp cho khách.
   c. Với từng tệp: gọi `file_upload` (`origin` là `https://chat.zalo.me`, `ref` vừa lấy, `paths` là một đường dẫn đầy đủ), rồi chạy:
      ```
      (0, eval)(await document.getElementById('__mkfile').files[0].text())
      ```
      Kết quả phải là chữ `… ready` của tệp đó.
   d. Xong thì gỡ ô: `document.getElementById('__mkfile').remove()`.
   Không có `file_upload` thì mới dán nguyên cả tệp vào một lần gọi `javascript_tool`, không cắt bớt hàm nào. Tải lại trang thì nạp lại.
3. Gom danh sách hai mục:
   - `await __zalo.collect('Ưu tiên')`
   - `await __zalo.collect('Khác')`
   Danh sách trên Zalo là danh sách ảo (chỉ hiện khoảng 15 dòng mỗi lần), bộ đọc tự cuộn, chờ các dòng vẽ xong rồi mới đọc, gom đủ và sắp lại theo giờ tin cuối (không bị ghim che mất tin mới). Mỗi lần gom mất khoảng 9–12 giây. Sau mỗi lần gom, xem `__zalo.lastCollect`: `complete` phải là `true`; ra `false` là danh sách quá dài, chưa đọc tới cuối, gọi gom lại.
4. Chọn mục tiêu: `__zalo.pickTargets(20, 7)` lấy 20 hội thoại mới nhất ở «Ưu tiên» cộng tin riêng ở «Khác» trong 7 ngày gần nhất (thường là người lạ, có thể là khách mới).
5. **Lọc trước khi mở** để tránh đánh dấu «đã xem» nhầm lên nhóm gia đình hay thông báo:
   - Đọc danh sách bỏ qua riêng của học viên tại `du-lieu-rieng/zalo/danh-sach-bo-qua.json` (lập từ bản mẫu `references/mau-danh-sach-bo-qua.json`).
   - Gọi `__zalo.applyList(<nội dung tệp>)` ngay sau `pickTargets`.
   - Bộ lọc chia ba loại: `luon_doc` (luôn mở) · `khong_mo` (không mở) · `chi_xem_dong_dau` (chỉ mở khi dòng xem trước chứa từ khoá trong `tu_khoa_mo`). Tên mới chưa có trong danh sách thì vẫn để mở hoặc xếp sang «chưa chắc» nếu dòng xem trước mơ hồ.
   - Tên so khớp giữ dấu và khớp từ đầu một chữ; từ khoá khớp trọn chữ (ví dụ «giá» không khớp nhầm «giám»). Gọi xong thì nhìn số `bo_qua`: danh sách có nhóm gia đình hay ngân hàng mà ra 0 là danh sách chưa vào, xem lại. Máy có sẵn Node thì kiểm thêm bằng lệnh dưới; không có thì bỏ qua, không cài:
     ```bash
     node references/test-apply-list.js --check du-lieu-rieng/zalo/danh-sach-bo-qua.json
     ```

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
4. Mở lại «My Documents» (ghi chú riêng của chính học viên), rồi gọi `resize_window` với `preset: desktop` để trả khung trình duyệt về cỡ ban đầu. Để hội thoại của khách mở sẵn thì tin khách gửi sau đó bị đánh dấu «đã xem» dù chưa ai đọc.

## Lưu hội thoại về máy

Zalo trên máy tính chỉ giữ tin đã đồng bộ về trình duyệt, và đăng xuất là mất. Lưu ra tệp thì lần sau AI đọc lại được, không phải mở lại từng khách.

**Khi nào lưu:** xong một cuộc trò chuyện, chờ quá 1 tiếng mà khách chưa trả lời, hoặc tới lượt đọc theo lịch. Đang nhắn qua lại thì không lưu sau từng tin.

**Lưu hội thoại đang mở** (cần Python; máy chưa có thì bỏ qua, không bắt học viên cài):
1. `await __zalo.loadOlder()`, rồi `__zalo.exportCompact({ sau: '<giờ tin cuối đã lưu>', so: 80 })`. Lần đầu thì bỏ `sau`. Kết quả là một chuỗi JSON mở đầu bằng mã `__mk`.
   Gọi lệnh xuất **một mình trong một lượt `javascript_tool`, để nguyên kết quả**: không cắt bằng `slice`, không ghép thêm chữ. Bộ lưu đọc lại đúng kết quả đó, cắt đi là không lưu được.
2. Đứng ở thư mục dự án, chạy (Windows: thay `python3` bằng `py`):
   ```bash
   python3 <thư mục skill>/references/save_zalo_chat.py --ma <mã __mk>
   ```
   Lệnh tự tìm kết quả của bước 1 trong bản ghi phiên trên máy, nên không phải chép tin của khách vào lệnh.
3. Hiện `MORE PAGES … tu=N` thì gọi `__zalo.exportCompact({ sau, tu: N, so: 80 })` rồi lưu tiếp.
4. Nhóm thì mở từ danh sách bằng `__zalo.open` hay `__zalo.openAndExport`, để bộ lưu có mã nhóm.

Tệp nằm trong `du-lieu-rieng/zalo/lich-su-chat/`. Lưu lại thì chỉ thêm tin mới. Đọc lại một khách: `read_zalo_chat.py` của skill `cham-soc-khach-qua-zalo`.

## Đọc và lưu theo lịch mỗi ngày

Khách nhắn rải rác, đọc một lần thì ít dữ liệu. Lưu đều mỗi ngày thì hồ sơ khách dày dần. Đang dựng tường 9 ô cho một khách thì dùng lịch ở mục 6b của skill `tim-9-o-khach-hang`; hai lịch không chạy cùng lúc.

**Đặt lịch bằng `CronCreate`, ngay trong phiên này** (chưa thấy công cụ thì `ToolSearch` với `select:CronCreate,CronDelete,CronList`):
1. Lập `du-lieu-rieng/zalo/danh-sach-bo-qua.json` trước (Bước 2 mục 5). Khách cần lưu nằm trong `luon_doc`.
2. Gọi `CronList`. Đã có lịch đọc Zalo thì giữ, không đặt cái thứ hai.
3. Gọi `CronCreate`: `cron` là `0 11,1 * * *` (11 giờ sáng và 1 giờ sáng; học viên muốn giờ khác thì đổi), `recurring` là `true`, `prompt`:
   ```
   Tới giờ đọc và lưu tin Zalo. Làm đúng phần «Mỗi lượt theo lịch» của skill doc-zalo-goi-y-tra-loi. Thư mục dự án: <đường dẫn đầy đủ>. Chỉ đọc và lưu, không gửi tin cho ai.
   ```
4. Nói với học viên: lịch chạy khi máy không ngủ và app Claude đang mở. Tắt app thì mở lại đúng phiên này, nói «bật lịch đọc Zalo». Lịch tự hết sau 30 ngày, lúc đó đặt lại. Muốn dừng thì nói «tắt lịch đọc Zalo».

**Mỗi lượt theo lịch**
1. Làm Bước 1 và Bước 2 tới mục 3, dùng lại thẻ đang có. Zalo báo đang mở ở tab khác thì bấm «Kích hoạt». Chưa đăng nhập thì không đọc màn đó: báo «cần quét lại mã QR» rồi dừng.
2. Chạy `python3 <thư mục skill>/references/zalo_history_index.py --js` ở thư mục dự án, dán dòng nó in ra vào `javascript_tool`. Kết quả là những hội thoại có tin mới cần lưu, mỗi dòng có `id`, `ten`, `sau`, `chua_doc`.
3. Dòng có `chua_doc: true` là khách vừa nhắn mà học viên chưa đọc: ghi vào báo cáo trước, vì AI mở xong là điện thoại mất dấu chưa đọc.
4. Từng dòng: `await __zalo.openAndExport('<id>', '<sau>', 80)`, gọi một mình và để nguyên kết quả, rồi lưu bằng `save_zalo_chat.py --ma`.
5. Mở lại «My Documents», trả khung về `preset: desktop`.
6. Báo gọn: ai đang chờ trả lời, đã lưu mấy hội thoại, bao nhiêu tin mới. Không gửi tin cho ai.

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
- Zalo Web chỉ hiển thị phần tin đã đồng bộ lên máy; có hội thoại chỉ đọc được 1–2 tin thì ghi đúng số tin đọc được, không suy diễn phần thiếu. Muốn dày thêm thì đặt lịch, xem mục «Đọc và lưu theo lịch mỗi ngày».
- Hội thoại ghim luôn nằm đầu danh sách dù cũ; bộ đọc luôn sắp xếp lại theo giờ tin nhắn gần nhất.
