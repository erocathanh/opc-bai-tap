# Skill «Tìm 9 ô khách hàng»

AI tự nhắn Zalo với khách bạn cho phép, mỗi lần một câu ngắn, để điền đủ 9 ô hồ sơ khách hàng. Khách trả lời thì AI tự đọc, dán thẻ, rồi hỏi tiếp.

## Cần có

- App Claude trên máy tính, gói Pro trở lên, thẻ Code.
- Zalo trên điện thoại của bạn, để tự quét mã QR.
- Một thư mục dự án của bạn. Mở phiên không gắn thư mục nào («No folder») thì AI không có chỗ lưu trí nhớ về khách.

## Làm lần đầu

1. Mở app Claude, thẻ Code, chọn thư mục dự án.
2. Chép thư mục `skills/tim-9-o-khach-hang` vào `.claude/skills/` của dự án. Không quen chép thì dán câu này cho AI: «Đọc kho https://github.com/erocathanh/opc-bai-tap rồi làm đúng mục «Dành cho AI — cài skill» trong README. Cài cho tôi skill: tim-9-o-khach-hang».
3. Dán câu dưới đây, thay tên khách bằng tên đúng như hiện trong Zalo:

```
Dùng skill tim-9-o-khach-hang.
Cho phép bạn nhắn [tên khách trong Zalo] để hỏi 9 ô, không báo giá, không hứa gì.
Bạn tự mở chat.zalo.me trong app Claude, tự đọc, tự gõ, tự gửi, tự đọc câu trả lời. Tin đầu tiên đưa tôi xem trước.
Gửi xong thì bật bộ canh: khách trả lời là đọc, dán thẻ lên tường 9 ô rồi hỏi tiếp. Tôi nói «tắt bộ canh» thì dừng.
```

4. AI mở Zalo. Bạn tự quét mã QR, bấm «Đồng bộ tin nhắn», rồi xác nhận trên điện thoại.
5. AI gửi thử một tin vào «My Documents» của chính bạn, rồi đưa bạn xem tin đầu tiên cho khách. Bạn nói «gửi».

## Bạn cần biết

- Chọn khách đã từng nhắn với bạn và đồng ý cho bạn ghi lại nhu cầu.
- Khách hỏi giá, phàn nàn hay muốn gặp người thật thì AI dừng và gọi bạn.
- AI chỉ nhắn từ 8 giờ tới 21 giờ, không gửi hàng loạt.
- Bộ canh chỉ chạy khi app Claude đang mở và máy không ngủ. Tắt app thì mở lại rồi nói «bật bộ canh Zalo».
- Đang chia sẻ màn hình thì tắt trước khi AI mở hội thoại của khách.
- Mở hội thoại thì phía khách thấy «đã xem».
- Tệp ghi lời khách nằm trong `du-lieu-rieng/` trên máy bạn, không đưa lên mạng. Phần tin AI đọc thì gửi tới Claude để xử lý, như mọi cuộc chat với AI.

## Vướng thì hỏi

Nói với AI: «Hỏi giúp tôi trên kho opc-bai-tap.» AI làm theo mục hỏi đáp trong README của kho https://github.com/erocathanh/opc-bai-tap.
