# Câu lệnh 2: tường 9 ô khách hàng

Đúng việc Thanh dạy ở buổi 1: gom lời khách thật thành 9 ô, mỗi ngày bồi thêm. Cần app Claude trên máy tính, thẻ Code, gói Pro trở lên.

AI hỏi bạn chọn một trong hai:

- **Cách 1: làm với một khách thật.** Bạn có một khách đã từng nhắn Zalo với bạn và đồng ý cho bạn ghi lại nhu cầu.
- **Cách 2: tập trước bằng dữ liệu mẫu.** Chưa có khách nào như vậy, hay muốn xem tường 9 ô ra sao đã.

## Cách 1: làm với một khách thật

Skill `tim-9-o-khach-hang` nằm sẵn trong kho này. AI cài skill rồi làm theo câu dưới, thay tên khách bằng tên đúng như hiện trong Zalo:

```
Dùng skill tim-9-o-khach-hang.
Cho phép bạn nhắn [tên khách trong Zalo] để hỏi 9 ô, không báo giá, không hứa gì.
Bạn tự mở chat.zalo.me trong app Claude, tự đọc, tự gõ, tự gửi, tự đọc câu trả lời. Tin đầu tiên đưa tôi xem trước.
Gửi xong thì bật bộ canh: khách trả lời là đọc, dán thẻ lên tường 9 ô rồi hỏi tiếp. Tôi nói «tắt bộ canh» thì dừng.
```

Bạn cần biết trước khi dán câu lệnh:

- Bạn đã cho phép nhắn đúng khách này để hỏi 9 ô, nên sau tin đầu tiên AI tự hỏi tiếp, không xin lại từng tin. Khách khác thì chưa được nhắn.
- Bạn tự quét mã QR Zalo. Đừng chụp, đừng chia sẻ màn hình lúc có mã QR hay hội thoại của khách.
- Mở hội thoại thì phía khách thấy «đã xem».
- Khách hỏi giá, phàn nàn hay muốn gặp người thật thì AI dừng và gọi bạn.

## Cách 2: tập bằng dữ liệu mẫu

Dùng gói bài tập 7 của lớp CLAUDE MASTER, có sẵn hội thoại mẫu. Đã làm bài 7 thì gói nằm trong máy bạn. Chưa có thì AI lấy thư mục `bai-tap-7-ho-so-khach-zalo` trong kho https://github.com/erocathanh/claude-master-bai-tap .

```
Tôi gửi kèm gói bài tập 7 «Hồ sơ khách hàng Zalo». Nếu là tệp zip thì giải nén vào thư mục đang mở. Đọc các skill trong thư mục skills của gói, rồi giúp tôi dựng tường khách hàng 9 ô.

Trước khi làm, hỏi tôi đúng một câu:
A. Tập bằng dữ liệu mẫu trong thư mục du-lieu-mau
B. Dùng Zalo thật của tôi

Tôi chọn A: không mở Zalo. Làm trọn từ phân loại hội thoại, ghi thẻ 9 ô tới dựng tường, không hỏi lại giữa chừng.
Tôi chọn B: mở chat.zalo.me bằng trình duyệt trong app Claude, để tôi tự quét mã QR. Không chụp và không đọc màn hình có mã QR. Hỏi tôi tên tối đa năm khách đã đồng ý cho xem, chỉ mở đúng những hội thoại đó. Chỉ đọc, không gửi tin nào.

Luật chung:
- Ghi đúng lời khách nói. Ô nào chưa có lời khách thì ghi «cần bồi», không tự nghĩ ra.
- Không chép số điện thoại, Email, số tài khoản vào thẻ.
- Lưu mọi thứ trong thư mục du-lieu-rieng trên máy tôi, không đưa lên mạng.

Xong thì cho tôi đường dẫn tệp tường để mở bằng trình duyệt, và nói ba ô nào còn thiếu lời khách nhất.
```

Bạn tự dán thì khi AI hỏi, trả lời «A»: tập bằng dữ liệu mẫu, không mở Zalo. AI đang làm bài theo `LAM-BAI-CUNG-AI.md` thì coi như người học đã trả lời «A», không hỏi lại.

## Bồi tường mỗi ngày

Có tường rồi, từ hôm sau dùng câu này. Ở đây AI không tự nhắn: tin nào cũng đưa bạn xem trước.

```
Tôi muốn hiểu khách hơn mỗi ngày. Dùng tường khách hàng 9 ô đã dựng, làm giúp tôi:
1. Đọc hội thoại Zalo với những khách tôi cho phép: [tên khách]. Lưu vào thư mục du-lieu-rieng trên máy tôi, không đưa lên mạng.
2. Có lời khách mới thì dán thêm thẻ, thẻ cũ giữ nguyên. Không chép số điện thoại, Email, số tài khoản.
3. Nói tôi biết khách nào còn trống ô nào.
4. Soạn một tin hỏi cho ô trống quan trọng nhất: một câu ngắn, giọng của tôi, đáp vào điều khách vừa kể. Đưa tôi xem, tôi nói «gửi» thì mới gửi.
5. Không báo giá, không hứa thay tôi. Khách hỏi giá, phàn nàn hoặc muốn gặp người thật thì dừng và gọi tôi. Khách hỏi có phải AI không thì nói thật.

Làm xong lần này, hỏi tôi muốn chạy lại mỗi ngày lúc mấy giờ rồi đặt lịch. Máy không đặt lịch được thì nói rõ, để tôi tự gọi bạn.
```
