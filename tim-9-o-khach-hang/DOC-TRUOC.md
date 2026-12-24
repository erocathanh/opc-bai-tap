# Skill «Tìm 9 ô khách hàng»

AI đọc tin Zalo cũ với khách bạn cho phép, dán lời khách lên tường 9 ô. Còn thiếu thì AI lưu tin mỗi ngày cho tới khi đủ, hoặc tự nhắn hỏi khách từng câu ngắn khi bạn nói «nhắn khách đi».

## Trong gói có ba skill

| Skill | Làm gì | Bạn nói |
|---|---|---|
| `tim-9-o-khach-hang` | dựng tường 9 ô cho một khách, lưu tin tới khi đủ | «dựng tường 9 ô cho khách …» |
| `doc-zalo-goi-y-tra-loi` | đọc Zalo, tìm ai đang chờ trả lời, gợi ý câu đáp, lưu tin mỗi ngày. Không gửi tin | «đọc Zalo xem ai đang chờ» |
| `cham-soc-khach-qua-zalo` | nhắn từng tin cho khách, bạn duyệt câu rồi AI mới gửi | «nhắn Zalo cho …» |

Hai skill Zalo rút gọn từ bộ đang chạy hằng ngày. Cài cả ba cùng lúc, vì các skill dùng chung bộ đọc Zalo.

## Cần có

- App Claude trên máy tính, gói Pro trở lên, thẻ Code.
- Zalo trên điện thoại của bạn, để quét mã QR và bấm đồng bộ.
- Một thư mục dự án của bạn. Mở phiên không gắn thư mục nào («No folder») thì AI không có chỗ lưu trí nhớ về khách.

> **Hôm nay phần tự nhắn khách đang khoá.** Thanh cho thử thêm một vòng trên Zalo thật để AI không gửi nhầm. AI vẫn đọc tin cũ, lưu tin, đặt lịch, dán 9 ô và soạn sẵn câu hỏi; bạn chép câu vào Zalo rồi tự gửi. Mở lại lúc nào thì dòng này sẽ được bỏ đi.

## Làm lần đầu

1. Mở app Claude, thẻ Code, chọn thư mục dự án.
2. Chép cả ba thư mục trong `skills/` vào `.claude/skills/` của dự án. Không quen chép thì dán câu này cho AI: «Đọc kho https://github.com/erocathanh/opc-bai-tap rồi làm đúng mục «Dành cho AI — cài skill» trong README. Cài cho tôi skill: tim-9-o-khach-hang».
3. Dán câu dưới đây, thay tên khách bằng tên đúng như hiện trong Zalo:

```
Dùng skill tim-9-o-khach-hang, dựng tường 9 ô cho khách [tên khách trong Zalo].
1. Bạn tự mở chat.zalo.me trong app Claude. Tôi quét mã QR, đăng nhập xong thì bấm «Đồng bộ» để bạn đọc được tin nhắn cũ. Tôi quên bấm thì nhắc tôi.
2. Đồng bộ xong, bạn đọc tin cũ, dán lời khách lên tường, nói còn thiếu ô nào.
3. Còn thiếu thì đặt lịch lưu tin nhắn mỗi ngày lúc 11 giờ sáng và 1 giờ sáng, dán thêm thẻ cho tới khi đủ 9 ô. Lượt theo lịch chỉ đọc và lưu, không gửi tin.
4. Tôi nói «nhắn khách đi» thì bạn tự hỏi khách từng câu ngắn cho đủ 9 ô: không báo giá, không hứa gì, tin đầu tiên đưa tôi xem trước.
```

4. AI mở Zalo trong app. App hỏi cho phép mở trang Zalo thì chọn «Always allow». Bạn quét mã QR bằng điện thoại để đăng nhập.
5. Đăng nhập xong, bạn bấm «Đồng bộ» trên khung Zalo, rồi xác nhận trên điện thoại. Có bước này AI mới đọc được tin nhắn cũ.
6. AI đọc, dán thẻ, nói đủ mấy ô. Còn thiếu thì AI đặt lịch lưu tin mỗi ngày lúc 11 giờ sáng và 1 giờ sáng.
7. Muốn đủ nhanh hơn thì nói «nhắn khách đi». AI đưa bạn xem: gửi cho ai, tin đầu tiên, và các câu sẽ hỏi tiếp. Bạn sửa câu nào cũng được. Bạn nói «gửi» thì AI mới nhắn. Lần đầu trên máy, AI gửi thử một tin vào «My Documents» của chính bạn trước.

## Bạn cần biết

- Chọn khách đã từng nhắn với bạn và đồng ý cho bạn ghi lại nhu cầu.
- Một chữ «gửi» của bạn duyệt ba thứ: người nhận, tin đầu tiên và danh sách câu hỏi. AI chỉ hỏi những câu trong danh sách, thêm được một câu đáp ngắn vào điều khách vừa kể. Muốn duyệt từng tin thì nói «tin nào cũng đưa tôi xem».
- Khách hỏi điều ngoài danh sách, hỏi giá, phàn nàn hay muốn gặp người thật thì AI dừng và gọi bạn.
- Bạn tự nhắn với khách trong lúc AI đang hỏi thì AI dừng, hỏi bạn có cần hỏi tiếp không.
- AI chỉ nhắn từ 8 giờ tới 21 giờ, không gửi hàng loạt.
- Lịch lưu tin chạy khi máy không ngủ và app Claude đang mở. Tắt app rồi mở lại thì bấm vào đúng phiên đó, nói «bật lịch lưu tin»: AI lưu bù một lượt. Đủ 9 ô thì AI tự tắt lịch.
- Lúc AI đang nhắn khách thì có thêm bộ canh chờ câu trả lời. Tắt app là bộ canh mất: mở lại rồi nói «bật bộ canh Zalo».
- Đang chiếu hay quay màn hình thì tắt trước khi AI mở hội thoại của khách.
- Mở hội thoại thì phía khách thấy «đã xem», kể cả lượt theo lịch. Khách đang chờ bạn trả lời thì AI báo lại.
- Khách hay nhắn Messenger thì dễ hơn: tin nhắn lưu sẵn, lưu lâu. Chép hội thoại, dán vào ô chat, bảo AI xếp vào 9 ô.
- Tệp ghi lời khách nằm trong `du-lieu-rieng/` trên máy bạn, không đưa lên mạng. Phần tin AI đọc thì gửi tới Claude để xử lý, như mọi cuộc chat với AI.

## Vướng thì hỏi

Nói với AI: «Hỏi giúp tôi trên kho opc-bai-tap.» AI làm theo mục hỏi đáp trong README của kho https://github.com/erocathanh/opc-bai-tap.
