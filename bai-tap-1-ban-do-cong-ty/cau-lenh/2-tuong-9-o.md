# Câu lệnh 2: tường 9 ô khách hàng

Đúng việc Thanh dạy ở buổi 1: gom lời khách thật thành 9 ô, mỗi ngày bồi thêm. Cần app Claude trên máy tính, thẻ Code, gói Pro trở lên.

AI hỏi bạn chọn một trong ba:

- **Khách hay nhắn Zalo.** Tin cũ nằm trên điện thoại. Zalo trên máy tính lúc mới đăng nhập chỉ có vài tin gần nhất, nên bạn phải bấm «Đồng bộ». Đồng bộ xong cũng thường chỉ có tin vài tuần gần đây, nên còn thiếu thì AI lưu tin mỗi ngày cho tới khi đủ.
- **Khách hay nhắn Messenger.** Dễ hơn, vì tin nhắn được lưu sẵn và lưu lâu.
- **Tập bằng dữ liệu mẫu.** Chưa có khách nào như vậy, hay muốn xem tường 9 ô ra sao đã.

## Khách hay nhắn Zalo

Skill `tim-9-o-khach-hang` nằm sẵn trong kho này, đi kèm hai skill Zalo. AI cài đủ ba rồi làm theo câu dưới, thay tên khách bằng tên đúng như hiện trong Zalo:

```
Dùng skill tim-9-o-khach-hang, dựng tường 9 ô cho khách [tên khách trong Zalo].
1. Bạn tự mở chat.zalo.me trong app Claude. Tôi quét mã QR, đăng nhập xong thì bấm «Đồng bộ» để bạn đọc được tin nhắn cũ. Tôi quên bấm thì nhắc tôi.
2. Đồng bộ xong, bạn đọc tin cũ, dán lời khách lên tường, nói còn thiếu ô nào.
3. Còn thiếu thì đặt lịch lưu tin nhắn mỗi ngày lúc 11 giờ sáng và 1 giờ sáng, dán thêm thẻ cho tới khi đủ 9 ô. Lượt theo lịch chỉ đọc và lưu, không gửi tin.
4. Tôi nói «nhắn khách đi» thì bạn tự hỏi khách từng câu ngắn cho đủ 9 ô: không báo giá, không hứa gì, tin đầu tiên đưa tôi xem trước.
```

| Tới lúc | Bạn làm | AI làm |
|---|---|---|
| Đăng nhập | mở Zalo trên điện thoại, quét mã QR | mở Zalo trong app, không chụp, không đọc màn có mã |
| Đồng bộ | bấm «Đồng bộ» trên khung Zalo, rồi xác nhận trên điện thoại | chờ xong mới đọc tin cũ |
| Đọc tin cũ | xem lại thẻ AI dán | dán lời khách lên tường, nói đủ mấy ô |
| Còn thiếu ô | để máy và app Claude mở | lưu tin mỗi ngày lúc 11 giờ sáng và 1 giờ sáng, đủ 9 ô thì tự tắt lịch |
| Muốn đủ nhanh hơn | nói «nhắn khách đi», đọc tin đầu tiên và các câu sẽ hỏi, rồi nói «gửi» | tự hỏi khách từng câu trong danh sách đó, canh khách trả lời rồi hỏi tiếp |

Bạn cần biết:

- Chọn khách đã từng nhắn với bạn và đồng ý cho bạn ghi lại nhu cầu. Khách khác thì AI không mở.
- Màn hình có mã QR hay hội thoại của khách thì đừng chụp, đừng chia sẻ.
- AI mở hội thoại thì phía khách thấy «đã xem», kể cả lượt theo lịch. Khách nào đang chờ bạn trả lời thì AI báo lại.
- Lịch chạy khi máy không ngủ và app Claude đang mở. Tắt app rồi mở lại thì bấm vào đúng phiên này, nói «bật lịch lưu tin»: AI lưu bù một lượt. Zalo đòi quét mã thì bạn quét lại.
- App hỏi cho phép mở trang Zalo thì chọn «Always allow», để lượt theo lịch không bị kẹt.
- Một chữ «gửi» của bạn duyệt ba thứ: người nhận, tin đầu tiên và danh sách câu hỏi. AI chỉ hỏi những câu trong danh sách. Muốn duyệt từng tin thì nói «tin nào cũng đưa tôi xem».
- Khách hỏi điều ngoài danh sách, hỏi giá, phàn nàn hay muốn gặp người thật thì AI dừng và gọi bạn.

## Khách hay nhắn Messenger

Mở hội thoại với khách, chép phần tin nhắn, dán vào cuối câu này rồi gửi cho AI:

```
Xếp hội thoại Messenger ở dưới vào tường 9 ô, theo mục «Dán thẻ» và «Bảng 9 ô» của skill tim-9-o-khach-hang. Không mở Zalo, không nhắn ai.
Chỉ lấy lời khách nói, không lấy lời tôi. Không chép số điện thoại, Email, số tài khoản.
Xong thì nói đủ mấy ô, còn thiếu ô nào, và soạn sẵn một câu hỏi ngắn cho ô thiếu quan trọng nhất để tôi tự gửi.
Hội thoại:
```

## Tập bằng dữ liệu mẫu

Gói tập nằm sẵn trong kho này, ở thư mục `goi-tuong-9-o` của Bài tập 1: hội thoại mẫu, skill đọc và phân loại hội thoại, skill dựng tường. AI không cần tải kho nào khác.

```
Dùng gói goi-tuong-9-o trong Bài tập 1 của kho bài tập One Person Company. Đọc các skill trong thư mục skills của gói, rồi giúp tôi dựng tường khách hàng 9 ô.

Trước khi làm, hỏi tôi đúng một câu:
A. Tập bằng dữ liệu mẫu trong thư mục du-lieu-mau
B. Dùng Zalo thật của tôi

Tôi chọn A: không mở Zalo. Làm trọn từ phân loại hội thoại, ghi thẻ 9 ô tới dựng tường, không hỏi lại giữa chừng.
Tôi chọn B: mở chat.zalo.me bằng trình duyệt trong app Claude, để tôi tự quét mã QR, đăng nhập xong thì tôi bấm «Đồng bộ», xong bạn mới đọc. Không chụp và không đọc màn hình có mã QR. Hỏi tôi tên tối đa năm khách đã đồng ý cho xem, chỉ mở đúng những hội thoại đó. Chỉ đọc, không gửi tin nào.

Luật chung:
- Ghi đúng lời khách nói. Ô nào chưa có lời khách thì ghi «cần bồi», không tự nghĩ ra.
- Không chép số điện thoại, Email, số tài khoản vào thẻ.
- Lưu mọi thứ trong thư mục du-lieu-rieng trên máy tôi, không đưa lên mạng.

Xong thì cho tôi đường dẫn tệp tường để mở bằng trình duyệt, và nói ba ô nào còn thiếu lời khách nhất.
```

Bạn tự dán thì khi AI hỏi, trả lời «A»: tập bằng dữ liệu mẫu, không mở Zalo. AI đang làm bài theo `LAM-BAI-CUNG-AI.md` thì coi như người học đã trả lời «A», không hỏi lại.

## Bồi tường mỗi ngày

Có tường rồi và muốn theo nhiều khách một lúc thì từ hôm sau dùng câu này. Ở đây AI không tự nhắn: tin nào cũng đưa bạn xem trước.

```
Tôi muốn hiểu khách hơn mỗi ngày. Dùng tường khách hàng 9 ô đã dựng, làm giúp tôi:
1. Đọc hội thoại Zalo với những khách tôi cho phép: [tên khách]. Lưu vào thư mục du-lieu-rieng trên máy tôi, không đưa lên mạng.
2. Có lời khách mới thì dán thêm thẻ, thẻ cũ giữ nguyên. Không chép số điện thoại, Email, số tài khoản.
3. Nói tôi biết khách nào còn trống ô nào.
4. Soạn một tin hỏi cho ô trống quan trọng nhất: một câu ngắn, giọng của tôi, đáp vào điều khách vừa kể. Đưa tôi xem, tôi nói «gửi» thì mới gửi.
5. Không báo giá, không hứa thay tôi. Khách hỏi giá, phàn nàn hoặc muốn gặp người thật thì dừng và gọi tôi. Khách hỏi có phải AI không thì nói thật.

Làm xong lần này thì đặt lịch chạy lại mỗi ngày lúc 11 giờ sáng và 1 giờ sáng. Lượt theo lịch chỉ đọc, lưu và dán thẻ; tin soạn sẵn thì để đó chờ tôi xem. Máy không đặt lịch được thì nói rõ, để tôi tự gọi bạn.
```
