# Bài tập 1: bản đồ công ty và tường khách hàng 9 ô

Bài này đi cùng buổi 1 của khoá One Person Company. AI của bạn đọc bài giảng, chỉ cho bạn từng điều trong bài giúp được gì cho đúng việc kinh doanh của bạn, rồi cùng bạn làm hai câu lệnh Thanh dạy trong buổi.

Làm xong, bạn có ba thứ:

- Bảng ba cột: tính năng, lợi ích, lợi ích của lợi ích, viết theo việc kinh doanh của bạn.
- Bản đồ công ty một trang. AI đọc trang này trước khi làm việc cho bạn.
- Tường 9 ô của một khách, ghi bằng lời khách nói.

## Cần có

- App Claude trên máy tính, gói Pro trở lên. Bài làm ở thẻ Code, chỗ AI đọc và lưu được tệp trên máy bạn.
- Phiên chat bạn đã làm bài tập CLAUDE MASTER. Chưa có thì vẫn làm được, xem mục dưới.
- Zalo trên điện thoại, chỉ cần khi làm câu lệnh 2 với khách thật.

## Bắt đầu

1. Mở app Claude, thẻ Code. Mở phiên bạn đã làm bài tập CLAUDE MASTER. Không nhớ phiên nào thì chọn phiên bạn hay nói chuyện công việc nhất.
2. Gõ `/fork` rồi Enter. App mở một phiên mới có đủ trí nhớ của phiên cũ. Phiên cũ giữ nguyên.
3. Dán câu này vào phiên mới:

```
Em đọc mục «Dành cho AI — làm bài tập» trong kho https://github.com/erocathanh/opc-bai-tap rồi cùng tôi làm Bài tập 1.
Phiên này là bản fork của phiên tôi đã làm bài tập CLAUDE MASTER, em dùng luôn những gì đã biết về việc kinh doanh của tôi.
Đọc bài giảng buổi 1 rồi tóm tắt cho tôi thành bảng ba cột: tính năng | lợi ích | lợi ích của lợi ích. Lợi ích phải gắn với đúng việc kinh doanh của tôi.
Chưa đủ dữ liệu thì xin phép tôi rồi đọc máy này để hiểu tôi kinh doanh gì. Chỗ nào mâu thuẫn thì hỏi lại tôi.
Xong bảng thì cùng tôi làm hai câu lệnh của buổi 1.
```

Gõ `/fork` mà app không hiểu thì cập nhật app. Windows: bấm nút menu ở góc trái trên, chọn Help, rồi Check for Updates. Mac: bấm chữ Claude trên thanh menu, chọn Check for Updates. Bạn dùng Claude Code trong Terminal, tức cửa sổ gõ lệnh, thì gõ `/branch` thay cho `/fork`.

**Chưa có phiên CLAUDE MASTER:**

1. Tạo một thư mục trống trên máy, ví dụ `cong-ty-ai` trong Documents. AI lưu kết quả vào đây.
2. Mở app Claude, thẻ Code, mở phiên mới và chọn thư mục đó. Dưới ô chat phải hiện tên thư mục. Hiện «No folder» là chưa chọn, AI không có chỗ lưu.
3. Dán câu lệnh ở trên, bỏ dòng thứ hai. AI xin phép đọc máy để hiểu bạn kinh doanh gì, chỗ chưa rõ thì hỏi.

## Trong thư mục này có gì

- `bai-giang-buoi-1.md`: bài giảng buổi 1 bằng chữ.
- `LAM-BAI-CUNG-AI.md`: các bước dành cho AI.
- `NOP-BAI.md`: cách nộp bài, dành cho AI.
- `cau-lenh/1-ban-do-cong-ty.md`: câu lệnh 1.
- `cau-lenh/2-tuong-9-o.md`: câu lệnh 2.
- Skill của bài: [`tim-9-o-khach-hang`](../tim-9-o-khach-hang), nằm ở thư mục gốc của kho. Skill là gói hướng dẫn để AI làm một việc đúng quy trình. AI tự cài khi bạn chọn làm với khách thật.

## Bạn cần biết

- AI đọc máy thì chỉ đọc, không sửa, không xoá. Phần chữ AI đọc được gửi tới Claude để xử lý, như mọi cuộc chat với AI. Bạn không muốn thì nói «không», AI sẽ hỏi bạn từng câu.
- Bản đồ và bảng ba cột có con số riêng của bạn. Đừng đăng lên kho công khai hay nhóm chat.
- Câu lệnh 2 với khách thật thì chọn khách đã đồng ý cho bạn ghi lại nhu cầu.

## Đạt khi

- [ ] Bảng ba cột có từ 7 dòng. Dòng nào cũng có một chi tiết thật của bạn: tên sản phẩm, loại khách hay con số.
- [ ] Tầng 1 của bản đồ có một đích tài chính, ghi đủ ba phần: con số hiện tại, con số muốn đạt, thời hạn.
- [ ] Dòng đầu bản đồ nói còn cách đích bao xa và cách đi vừa với nguồn lực của bạn.
- [ ] Có ba việc nên làm tuần này, ghi rõ việc nào cần bạn duyệt.
- [ ] Tường 9 ô có ít nhất ba ô ghi bằng lời khách, ô trống ghi «chưa rõ» hay «cần bồi», không đoán thay khách. Tập bằng dữ liệu mẫu cũng tính.
- [ ] Mở một phiên mới trong thư mục dự án, hỏi «Đích của công ty tôi là gì?», AI trả lời đúng con số trong bản đồ.

## Nộp bài

Học viên khoá nộp bằng một bình luận trong kho GitHub riêng của lớp. Dán câu này vào phiên vừa làm bài:

```
Nộp giúp tôi Bài tập 1 khoá One Person Company. Đọc tệp https://github.com/erocathanh/opc-bai-tap/blob/main/bai-tap-1-ban-do-cong-ty/NOP-BAI.md rồi làm theo. Bỏ tên và số điện thoại của khách. Đưa tôi đọc trọn, tôi nói «nộp» thì mới đăng.
```

AI soạn vài dòng tóm tắt, bạn đọc rồi mới đăng. Các tệp của bạn vẫn nằm trên máy.

- **Lần đầu nộp:** bạn cần một tài khoản GitHub đã được mời vào kho của lớp. Chưa có tài khoản, hay chưa biết tên tài khoản của mình, thì xem mục A và B của https://baitap.aiboss.vn/claude-master/huong-dan-github. Rồi nhắn tên tài khoản vào nhóm Zalo của lớp, kèm câu «xin vào kho nộp bài OPC», và bấm nhận lời mời trong Email.
- **Mở đề bài mà thấy trang 404:** bạn chưa vào kho, hoặc trình duyệt đang dùng tài khoản khác.
- **Máy chưa đăng nhập GitHub:** AI đưa bạn đoạn chữ, bạn dán vào ô bình luận cuối trang đề bài rồi bấm Comment.

Người ngoài khoá làm để tự kiểm, không cần nộp.

## Vướng thì hỏi

Nói với AI: «Hỏi giúp tôi về Bài tập 1.» AI soạn câu hỏi, bỏ tên và số của khách, đưa bạn đọc trước khi đăng. Bạn đã vào kho của lớp thì câu hỏi nằm dưới đề bài số 1, chỉ lớp đọc được. Chưa vào, hay là người ngoài khoá, thì câu hỏi nằm trên kho công khai này.
