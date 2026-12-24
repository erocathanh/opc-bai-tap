---
name: doc-zalo-goi-y-tra-loi
description: Đọc tin nhắn Zalo trên chat.zalo.me bằng trình duyệt có sẵn trong app Claude trên máy tính, phân loại ai đang chờ trả lời, gợi ý câu đáp theo khung 9 ô, lưu hội thoại về máy, đặt lịch lưu mỗi ngày. CHỈ ĐỌC, không gửi tin. Dùng khi nói «đọc zalo», «xem tin nhắn zalo», «zalo có ai cần trả lời», «gợi ý trả lời zalo», «lưu hội thoại zalo», «đọc zalo mỗi ngày», hoặc chạy trên dữ liệu mẫu để thực hành. Nhắn khách thì dùng cham-soc-khach-qua-zalo.
---

# Đọc Zalo, phân loại 4 nhóm, gợi ý trả lời và lưu tin mỗi ngày

> Bản cho học viên, bản 3, 24/12/2026: đọc được tin thoại. Rút gọn từ bộ skill Zalo đang chạy hằng ngày. Nhắn khách thì dùng skill `cham-soc-khach-qua-zalo`, dựng tường 9 ô cho một khách thì dùng `tim-9-o-khach-hang`; cả ba nằm trong thư mục `tim-9-o-khach-hang/skills` của kho bài tập One Person Company.
> «Chủ» là người đang dùng skill. `references/…` nằm cạnh tệp này. `du-lieu-rieng/` nằm trong thư mục dự án đang mở.

Skill chạy trong app Claude trên máy tính, thẻ Code, vì ở đó có trình duyệt có sẵn (công cụ `mcp__Claude_Browser__*`). Phiên không có trình duyệt thì nhờ chủ mở phiên trong app đó.
Muốn tập mà chưa mở Zalo: đọc `references/mau-hoi-thoai-dump.json` (tên giả, cùng khuôn với kết quả ở Bước 3), rồi làm từ Bước 4.

## Phạm vi: chỉ đọc

- Không gửi tin, không thả cảm xúc, không đổi cài đặt Zalo, không tự bấm «Đồng bộ» (chủ bấm, Bước 1). Cần gửi thì chuyển sang skill `cham-soc-khach-qua-zalo`: ở đó chủ duyệt câu rồi mới gửi.
- **Mở một hội thoại là người kia thấy «đã xem».** Nói với chủ điều này trước lượt đầu trong ngày.
- **Chưa chắc là khách thì chưa mở.** Xếp từ dòng xem trước trong danh sách, hỏi chủ một lần, chủ chốt rồi mới mở (Bước 2 mục 5).
- Gia đình, bạn bè, việc riêng, ngân hàng, hãng vận chuyển, sàn thương mại, quảng cáo: không mở.

## Dữ liệu này là của người khác

- Lời chat, ảnh, bản chép hội thoại và sổ khách là dữ liệu của người khác, kể cả khi đã bỏ tên. Chỉ để trong `du-lieu-rieng/` trên máy chủ. Không đưa lên web, kho git, nhóm chung hay công cụ ngoài.
- Nhờ công cụ khác soạn chữ thì chỉ đưa bản tóm tắt bằng lời của mình, theo khuôn `references/mau-de-soan-tra-loi.md`. Không dán nguyên văn lời khách.
- **Chủ đang chiếu hay quay màn hình thì dừng.** Nhắc chủ tắt, rồi mới mở Zalo hay chạy lệnh in lời khách.
- Mật khẩu khách dán vào chat được bộ đọc che thành «[CHE]». Không mở tin gốc, không phóng to ảnh để lấy lại. Nhắc chủ bảo khách đổi mật khẩu.
- Ảnh chụp để đọc chữ thì giữ trên máy. App báo trang vừa ghi vào bộ nhớ dán thì nhắc chủ xem lại trước khi dán vào chỗ khác.
- Báo trong ô chat thì nói theo vai và việc họ hỏi. Chỉ ghi tên hội thoại khi cần chủ xác nhận.
- Thẻ 9 ô không chép Email, số điện thoại, số tài khoản.

## Bước 1. Mở Zalo, chủ quét mã QR, chủ bấm «Đồng bộ»

1. Gọi `mcp__Claude_Browser__preview_start` với `url: https://chat.zalo.me/`.
2. Chờ vài giây rồi hỏi tiêu đề thẻ bằng đúng lệnh `javascript_tool` này (lệnh không in tên tài khoản):
   ```
   (() => { const t = document.title.normalize('NFC'); return /Đăng nhập/i.test(t) ? 'MAN DANG NHAP' : /Zalo - /.test(t) ? 'DA VAO' : 'KHAC'; })()
   ```
   Ra `DA VAO` là đã đăng nhập. Ra chữ khác thì chờ 10 giây rồi đo lại. Quá 1 phút vẫn vậy mới coi là chưa đăng nhập. **Không gọi `get_page_text`, không chụp màn hình ở bước này**: trang có thể đang là màn mã QR.
3. Chưa đăng nhập: gọi `mcp__ccd_view__show_pane` với `pane: "preview"` để chủ thấy khung, nhờ chủ quét mã QR bằng app Zalo trên điện thoại. AI không đăng nhập hộ, không đọc chữ hay chụp màn đó. Chủ báo «xong» thì đo lại như mục 2.
4. **Vừa đăng nhập xong thì nhờ chủ bấm «Đồng bộ»** (dòng «Đồng bộ tin nhắn» trên khung Zalo), rồi xác nhận trên điện thoại. Chưa đồng bộ thì chỉ thấy vài tin gần nhất. Chủ nói «xong» thì nạp bộ đọc (Bước 2 mục 1, 2) rồi gom tab «Ưu tiên» hai lần cách nhau một phút: hai lần ra cùng một số là đồng bộ xong. Đồng bộ thường chỉ kéo về tin vài tuần gần đây, đừng hứa có tin của các tháng trước.
5. Zalo báo «Bạn đang mở Zalo trên một Tab khác…»: hỏi chủ rồi mới bấm «Kích hoạt», chờ `#conversationList .msg-item` hiện ra.

**Chủ đang bấm hay gõ trong khung Zalo** (công cụ báo như vậy, hoặc khung tự đổi sang hội thoại mình không mở) thì dừng, không chuyển hội thoại. Chủ xong mới làm tiếp.

## Bước 2. Nạp bộ đọc, lọc, chủ xác nhận người lạ

1. Gọi `mcp__Claude_Browser__resize_window` cỡ 1400×900, và gọi lại ở đầu mỗi lượt. Khung hẹp dưới khoảng 800 thì Zalo ẩn cột tin nhắn.
2. **Nạp bộ đọc** `references/zalo-reader.js`, phải trả về `zalo-reader ready`. Làm lúc chưa mở hội thoại nào của khách. Nạp thẳng từ tệp, không chép mã ra. Các công cụ dưới đây đều thuộc `mcp__Claude_Browser__`, chưa thấy thì `ToolSearch` với `select:mcp__Claude_Browser__find,mcp__Claude_Browser__file_upload`:
   a. Chạy `javascript_tool` để tạo ô chọn tệp riêng của mình, nằm ngoài các ô của Zalo:
      ```
      (() => { document.getElementById('__mkfile')?.remove(); const e = document.createElement('input'); e.type = 'file'; e.id = '__mkfile'; e.setAttribute('aria-label', 'mk reader file input'); for (const t of ['input', 'change', 'drop', 'dragover']) e.addEventListener(t, v => v.stopImmediatePropagation(), true); Object.assign(e.style, { position: 'fixed', left: '4px', bottom: '4px', zIndex: '2147483647' }); document.body.appendChild(e); return 'ready'; })()
      ```
   b. Gọi `find` với `query` là `mk reader file input`. Phải ra **đúng một** kết quả mang nhãn đó, lấy `ref`. Ra khác thì dừng, vì ô còn lại là chỗ gửi tệp cho khách.
   c. Gọi `file_upload` (`origin` là `https://chat.zalo.me`, `ref` vừa lấy, `paths` là một đường dẫn đầy đủ), rồi chạy:
      ```
      (0, eval)(await document.getElementById('__mkfile').files[0].text())
      ```
      Kết quả phải là `zalo-reader ready`.
   d. Xong thì gỡ ô: `document.getElementById('__mkfile').remove()`.
   Không có `file_upload` thì mới dán nguyên cả tệp vào một lần gọi `javascript_tool`, không cắt bớt hàm nào. Tải lại trang thì nạp lại.
3. **Gom danh sách, mỗi lệnh một lần gọi công cụ, chờ xong mới gọi lệnh kế:**
   - `await __zalo.collect('Ưu tiên')`
   - `await __zalo.collect('Khác')`
   Mỗi lần mất khoảng 10 giây. Sau mỗi lần, xem `__zalo.lastCollect`: `complete` phải là `true`; ra `false` thì gom lại.
   `collect`, `runChunk`, `openAndExport`, `voiceText` không chạy song song. Công cụ báo hết 45 giây thì lệnh vẫn đang chạy trong trang: chờ 20 giây rồi mới gọi tiếp. Thấy `BUSY` cũng vậy.
4. `__zalo.pickTargets(20, 7)`: 20 hội thoại mới nhất ở «Ưu tiên», cộng tin riêng ở «Khác» trong 7 ngày.
5. **Lọc và xác nhận trước khi mở:**
   a. `__zalo.applyList(<nội dung tệp du-lieu-rieng/zalo/danh-sach-bo-qua.json>)`. Chưa có tệp thì lập từ `references/mau-danh-sach-bo-qua.json`, hoặc gọi `__zalo.applyList({ khong_mo: [] })`. Báo lỗi mở đầu bằng «Danh sách lọc» là tệp hỏng hay thiếu mục `khong_mo`, và lúc đó không còn hội thoại nào để mở: sửa tệp, gọi lại từ `pickTargets`.
      Tệp có ba loại tên: `luon_doc` (khách, mở được), `khong_mo` (không mở, thắng mọi loại khác), `chi_xem_dong_dau` (chỉ mở khi dòng xem trước có từ trong `tu_khoa_mo`). Danh sách có nhóm gia đình mà `bo_qua` ra 0 là tên trong tệp chưa khớp, xem lại.
   b. `__zalo.preview()`: mỗi dòng là số · dấu · tên · giờ · dòng xem trước. Lệnh này chưa mở ai. `✔` là tên chủ đã xếp loại, `?` là tên lạ.
   c. Dòng `?`: chỉ nhìn dòng xem trước mà xếp. Rõ là việc với khách, như hỏi dịch vụ, nhắc đơn hàng, thì mở được. **Mơ hồ thì không mở, không đoán**: gom thành một danh sách «tên · dòng xem trước · vì sao chưa chắc», hỏi chủ một lần.
   d. `__zalo.keep([<các số được mở>])`: giữ lại đúng những hội thoại đó và trả về số hội thoại sẽ đọc. Chưa gọi `keep` thì bộ đọc không mở ai. Báo `LOOK FIRST` là danh sách đã đổi từ lần xem trước: gọi lại `preview`, xem lại, rồi `keep` theo số mới.
   Chủ chưa trả lời thì đọc trước những dòng đã chắc. Chủ chốt tên nào thì ghi ngay vào `luon_doc` hay `khong_mo`, để lần sau khỏi hỏi. Máy có sẵn Node thì kiểm tệp bằng `node references/test-apply-list.js --check du-lieu-rieng/zalo/danh-sach-bo-qua.json`; không có thì bỏ qua, không cài.

## Bước 3. Đọc từng mẻ, đủ số

1. `await __zalo.runChunk(0, 6)`, rồi `(6, 12)`, `(12, 18)`… cho tới hết số mà `keep` trả về. Mỗi mẻ tối đa 6, mỗi mẻ một lần gọi.
2. Dòng nào ra `LỖI` thì chạy lại riêng dòng đó: dòng số 7 là `runChunk(6, 7)`. Lỗi `not found in list` chưa có nghĩa là mất hội thoại: gom lại tab đó ở một lượt riêng, rồi chạy lại dòng đó.
3. `__zalo.dump(0, 12)`, rồi `(12, 24)`… cho tới hết: ngày, giờ, người gửi (`CHU` là chủ, còn lại là tên người kia), loại tin, nội dung.
   **Có `[tin thoại 00:10, chưa chuyển thành chữ…]`** thì đọc nốt tin đó theo mục «Mở một hội thoại, đọc tin cũ, đọc ảnh, đọc tin thoại» ở dưới, rồi mới xếp nhóm.
4. Đủ số mới nói «đã đọc hết». Còn dòng `LỖI` thì nói rõ mấy hội thoại chưa đọc được.
5. Tải lại trang là mất phần đã đọc, nên lấy `dump` trước. Đừng tải lại nhiều lần liền nhau: trang có thể mất vài phút mới vào lại.

## Bước 4. Xếp vào 4 nhóm

1. **Khách đang hỏi:** tin cuối là của khách, có câu hỏi, nhu cầu hay việc cần chủ trả lời. Ghi mức **CAO** (khách mới hỏi dịch vụ, việc gấp, việc có hạn) hoặc **TRUNG BÌNH**.
2. **Đang chờ người kia:** tin cuối là của chủ.
3. **Không phải khách:** những dòng đã lọc ở Bước 2.
4. **Chưa chắc:** những dòng chưa mở ở Bước 2 mục 5, kèm dòng xem trước và lý do. Không tự đoán.

## Bước 5. Soạn câu gợi ý, chủ duyệt

Chỉ soạn cho nhóm **Khách đang hỏi**.
- Mỗi lần **tối đa 2 tin**, mỗi tin **một câu ngắn**, gửi xong thì chờ khách trả lời.
- Đáp vào điều khách vừa kể trước, rồi gợi nhẹ **một ô còn thiếu** của hồ sơ 9 ô.
- Chưa biết ngành nghề và vai của khách (ô 1) thì hỏi ô đó trong 2–3 tin đầu.
- Soạn 3 phương án khác nhau (ngắn gọn · ấm áp · gợi mở), đề xuất một, kèm một câu lý do.
- Không báo giá, không hứa ngày giao, không trả lời kỹ thuật thay chủ.
- Dự án có skill `tu-van-ban-hang-minh-bach` thì theo thêm mục «Nhịp nói trên Zalo và Messenger» của skill đó.

**Dừng ở bản nháp.** Chủ muốn gửi thì chuyển sang skill `cham-soc-khach-qua-zalo`.

## Bước 6. Ghi báo cáo, dán thẻ, trả khung

1. Báo cáo: `du-lieu-rieng/zalo/bao-cao-zalo_vNN_YYYYMMDD.md`, theo khuôn `references/mau-bao-cao.md`.
2. Lời khách mới thì dán thành thẻ. Dự án có skill `ho-so-khach-hang-web` thì theo khuôn của skill đó, lưu ở `du-lieu-rieng/tuong-khach/the-zalo-YYYY-MM-DD.json`. Chưa có thì ghi `du-lieu-rieng/tuong-khach/9-o-<tên không dấu>.md`: mỗi dòng một thẻ gồm số ô, câu nguyên văn của khách, ngày giờ.
3. Nhiều tệp thẻ `.json` từ nhiều nguồn thì gộp bằng:
   ```bash
   python3 references/gop_tuong.py du-lieu-rieng/tuong-gop/the-gop-YYYY-MM-DD.json YYYY-MM-DD <tuong-1.json> <tuong-2.json>
   ```
   Thẻ có `last_validated` quá 90 ngày tự chuyển sang tầng `bui` (màu xám). Hai tường trùng mã thẻ thì lệnh dừng và báo.
4. Mở lại «My Documents» (ghi chú riêng của chủ), rồi gọi `resize_window` với `preset: desktop`. Để hội thoại của khách mở sẵn thì tin khách gửi sau đó bị đánh dấu «đã xem» dù chưa ai đọc.

## Lưu hội thoại về máy

Zalo trên máy tính chỉ giữ tin đã đồng bộ về trình duyệt, và đăng xuất là mất. Lưu ra tệp thì lần sau AI đọc lại được, không phải mở lại từng khách. Cần Python; máy chưa có thì bỏ qua, không bắt chủ cài.

**Khi nào lưu:** xong một cuộc trò chuyện, chờ quá 1 tiếng mà khách chưa trả lời, hoặc tới lượt theo lịch. Đang nhắn qua lại thì không lưu sau từng tin.

1. Hội thoại đang mở: `await __zalo.loadOlder()`, có tin thoại thì `await __zalo.voiceText()`, rồi `__zalo.exportCompact({ sau: '<giờ tin cuối đã lưu>', so: 80 })`. Lần đầu thì bỏ `sau`. Kết quả là một chuỗi JSON mở đầu bằng mã `__mk`.
   Gọi lệnh xuất **một mình trong một lượt `javascript_tool`, để nguyên kết quả**: không cắt bằng `slice`, không ghép thêm chữ. Kết quả dài quá bị công cụ cắt thì xuất trang nhỏ hơn, `so: 40`.
2. Đứng ở thư mục dự án, chạy (Windows: thay `python3` bằng `py`):
   ```bash
   python3 <thư mục skill>/references/save_zalo_chat.py --ma <mã __mk>
   ```
   Lệnh tự tìm kết quả của mục 1 trong bản ghi phiên trên máy, nên không phải chép tin của khách vào lệnh.
3. Hiện `MORE PAGES … tu=N` thì gọi `__zalo.exportCompact({ sau, tu: N, so: 80 })` rồi lưu tiếp.
4. **Nhóm thì phải mở từ danh sách**, mở bằng ô tìm thì bộ lưu không có mã nhóm. Gom danh sách, chạy `(() => { const c = __zalo.findByName('<tên nhóm>'); return c && [c.name, __zalo.encId(c.id)]; })()`, tên phải đúng nhóm cần lưu. Rồi `await __zalo.openAndExport('<mã>', '<giờ tin cuối đã lưu>', 40)`, gọi một mình, và lưu như mục 2.

Tệp nằm trong `du-lieu-rieng/zalo/lich-su-chat/`. Lưu lại thì chỉ thêm tin mới. Đọc lại một khách: `read_zalo_chat.py` của skill `cham-soc-khach-qua-zalo`.

## Lưu theo lịch mỗi ngày

Khách nhắn rải rác, đọc một lần thì ít dữ liệu. Lưu đều mỗi ngày thì hồ sơ khách dày dần. Đang dựng tường 9 ô cho một khách thì dùng lịch ở mục 6b của skill `tim-9-o-khach-hang`; hai lịch không chạy cùng lúc.

**Đặt lịch bằng `CronCreate`, ngay trong phiên này** (chưa thấy công cụ thì `ToolSearch` với `select:CronCreate,CronDelete,CronList`):
1. Lập `du-lieu-rieng/zalo/danh-sach-bo-qua.json` trước (Bước 2 mục 5). Khách cần lưu nằm trong `luon_doc`.
2. Gọi `CronList`. Đã có lịch đọc Zalo thì giữ, không đặt cái thứ hai.
3. Hỏi chủ một câu: «Tới giờ mà Zalo đang mở ở chỗ khác, em bấm «Kích hoạt» để chuyển về đây được không?» Ghi câu trả lời vào lời dặn dưới. Chủ chưa trả lời thì ghi «chưa cho».
4. Gọi `CronCreate`: `cron` là `0 11,1 * * *` (11 giờ sáng và 1 giờ sáng; chủ muốn giờ khác thì đổi), `recurring` là `true`, `prompt`:
   ```
   Tới giờ lưu tin Zalo. Làm đúng phần «Mỗi lượt theo lịch» của skill doc-zalo-goi-y-tra-loi. Thư mục dự án: <đường dẫn đầy đủ>. Bấm «Kích hoạt»: <chủ cho / chưa cho>. Chỉ đọc và lưu, không gửi tin cho ai.
   ```
5. Nói với chủ: lịch này chỉ lưu những khách trong `luon_doc` và những hội thoại đã lưu trước đó. Muốn biết cả Zalo ai đang chờ thì nói «đọc zalo». Lịch chạy khi máy không ngủ và app Claude đang mở. Tắt app thì mở lại đúng phiên này, nói «bật lịch đọc Zalo». Lịch tự hết sau 30 ngày, lúc đó đặt lại. Muốn dừng thì nói «tắt lịch đọc Zalo».

**Mỗi lượt theo lịch**
1. Làm Bước 1 và Bước 2 tới mục 3, dùng lại thẻ đang có. Zalo báo đang mở ở tab khác: chủ đã cho thì bấm «Kích hoạt», chưa cho thì báo một dòng rồi dừng. Chưa đăng nhập thì không đọc màn đó: báo «cần quét lại mã QR» rồi dừng.
2. Chạy `python3 <thư mục skill>/references/zalo_history_index.py --js` ở thư mục dự án, dán dòng nó in ra vào `javascript_tool`. Kết quả là những hội thoại có tin mới cần lưu, mỗi dòng có `id`, `ten`, `sau`, `chua_doc`.
   **Lượt theo lịch chỉ mở đúng những dòng này,** vì chủ không ngồi đó mà mở là người kia thấy «đã xem». Không gọi `pickTargets`, `keep`, `runChunk`. Thấy ai trông như khách mới thì ghi tên vào báo cáo cho chủ quyết, không mở.
3. Dòng có `chua_doc: true` là khách vừa nhắn mà chủ chưa đọc: ghi vào báo cáo trước, vì AI mở xong là điện thoại mất dấu chưa đọc.
4. Từng dòng: `await __zalo.openAndExport('<id>', '<sau>', 80)`, gọi một mình và để nguyên kết quả, rồi lưu bằng `save_zalo_chat.py --ma`. Lệnh lưu in `MORE PAGES … tu=N` thì hội thoại còn tin: khung đang mở đúng khách đó, gọi `__zalo.exportCompact({ sau: '<sau>', tu: N, so: 80 })` rồi lưu tiếp, lặp tới khi hết chữ `MORE PAGES`. Trong kết quả có «chưa chuyển thành chữ» thì gọi `await __zalo.voiceText()`, xuất lại bằng `__zalo.exportCompact({ sau: '<sau>', so: 80 })` và lưu thêm lần nữa. Xong khách này mới sang dòng kế.
5. Mở lại «My Documents», trả khung về `preset: desktop`.
6. Báo gọn: đã lưu mấy hội thoại, bao nhiêu tin mới, trong số đó khách nào nói câu cuối. Không gửi tin cho ai.

## Nguồn thứ hai (không bắt buộc): Trang Facebook

Muốn gom thêm bình luận và tin nhắn từ Trang Facebook của mình vào cùng hồ sơ 9 ô:
- Chủ tự tạo ứng dụng Meta (Meta App) của riêng mình và lưu khoá đọc Trang trong thư mục dự án, ví dụ `du-lieu-rieng/facebook/`, không đẩy lên git, không chia sẻ khoá. Không dùng ứng dụng hay khoá của người khác.
- Cách đọc, phân loại, hỏi 9 ô, chờ duyệt và dán thẻ giống luồng Zalo ở trên. Mới làm thì để nguồn này sau, khi đã quen luồng Zalo.

## Mở một hội thoại, đọc tin cũ, đọc ảnh, đọc tin thoại

- **Mở theo tên:** gom danh sách, rồi `await __zalo.open(__zalo.findByName('<một phần tên>'))`. `findByName` so bỏ dấu và lấy tên đầu tiên khớp, nên mở xong phải xem `__zalo.headerName()` có đúng người không. Không thấy tên thì chưa kết luận là không có: mở «My Documents», gom lại ở một lượt riêng, hoặc gõ tên vào ô tìm của Zalo để đối chiếu.
- **Mở từ kết quả tìm có lúc khung chat thiếu tin mới.** Mở «My Documents» rồi mở lại hội thoại đó, so tin cuối trên màn hình với dòng xem trước trong danh sách.
- **Tin cũ hơn:** `await __zalo.loadOlder()` rồi mới `__zalo.messages(300)`.
- **Tin thoại:** mở đúng hội thoại, gọi `await __zalo.voiceText()`, rồi `__zalo.messages(15)` là thấy chữ. Lệnh bấm nút chuyển thành chữ của chính Zalo, không gửi gì cho khách. Mỗi lần tối đa 36 giây. Dòng nào có `why` là `NOT TRIED YET` hay `STILL WORKING` thì gọi lại. `why` khác là Zalo không ra chữ: ghi vào báo cáo «tin thoại lúc <giờ>, chưa đọc được, nhờ chủ nghe», không đoán theo tin chữ bên cạnh, chưa soạn câu đáp. Máy nghe có thể sai tên, số, ngày, nên thẻ lấy từ tin thoại thì ghi thêm «(tin thoại)».
- **Ảnh khách gửi:** `__zalo.images()` để đếm ảnh, `await __zalo.showImage(k, sx, sy, scale)` để vẽ ảnh thứ `k` lên khung (`scale` từ 1.5 tới 2 nếu chữ nhỏ), chụp bằng `mcp__Claude_Browser__computer`, xong gọi `__zalo.hideImage()`. Ảnh trông như mật khẩu, mã xác thực, giấy tờ hay thẻ thì bỏ qua, không phóng to.

## Chỗ hay hỏng

- Giờ của tin lấy ở `.card-send-time__sendTime` (chỉ có ở tin cuối một chuỗi liền nhau), không quét `HH:MM` trong nội dung, vì dễ nhầm giờ khách nhắc trong câu.
- Trong nhóm, tên người gửi chỉ có ở tin đầu chuỗi (`.message-sender-name-content-wrapper`). `.message-quote-fragment__title` là tên người bị trích dẫn.
- Có hội thoại chỉ đọc được 1–2 tin thì ghi đúng số tin đọc được, không suy ra phần thiếu. Muốn dày thêm thì đặt lịch.
- «Tháng Chạp», «mùng», «rằm» là ngày âm, không phải tháng 12 dương lịch. Ghi nguyên văn lời khách, nhắc chủ hỏi lại ngày dương.
- Hội thoại ghim luôn nằm đầu danh sách dù cũ. Bộ đọc đã sắp lại theo giờ tin gần nhất.
- Zalo giao diện tiếng Anh: bộ đọc làm theo chữ tiếng Việt. Nhờ chủ đổi Zalo sang tiếng Việt.
