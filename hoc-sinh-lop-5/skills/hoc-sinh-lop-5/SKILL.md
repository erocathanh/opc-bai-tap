---
name: hoc-sinh-lop-5
description: Biến một chủ đề khó thành slide hình to, chữ ít, dễ hiểu như nói với học sinh lớp 5. Dùng khi người dùng nói «giải thích như học sinh lớp 5», «làm slide học sinh lớp 5», «slide này nhiều chữ quá, làm lại cho dễ hiểu», hoặc gõ /hoc-sinh-lop-5 kèm chủ đề. Kết quả là một tệp HTML mở được bằng trình duyệt. Không dùng để làm tệp PowerPoint.
---

# Học sinh lớp 5: hình to, chữ ít, ai cũng hiểu

Mỗi slide nói đúng một ý, bằng một hình có icon chuyển động. Bấm «Bước tiếp» thì hình hiện ra từng lớp, người nghe theo kịp.

Cần có: Python 3.9 trở lên. Có thêm Playwright và Pillow thì AI tự đo trên khổ điện thoại và tự chụp ảnh để nhìn; chưa có thì vẫn làm được slide.

## Các bước AI làm

1. **Hỏi tối đa một câu** nếu chưa rõ người xem là ai. Câu hỏi kèm lựa chọn A, B, C, D.
2. **Chia chủ đề thành 4 tới 8 ý.** Cả bài phải đủ bốn loại slide: là gì (WHAT), vì sao cần (WHY), làm thế nào (HOW), ví dụ (VÍ DỤ).
3. **Chép `references/mau/bai-mau.py`** ra thư mục làm việc, đặt tên mới, sửa thành nội dung của người dùng. Không sửa tệp mẫu gốc.
4. **Chạy một lệnh,** thay đường dẫn cho đúng chỗ đặt skill:
   ```bash
   python3 <thư mục skill>/references/make_slides.py <tệp bài>.py <mã slide muốn chụp ảnh>
   ```
   Máy Windows thì dùng `python` thay cho `python3`. Phải in `READY`. In `NOT READY` thì đọc dòng báo, sửa tệp bài rồi chạy lại.
5. **Có ảnh `_anh.png` thì mở ra nhìn:** icon đúng nghĩa chưa, chữ có tràn khung hay đè mũi tên không.
6. **Đưa người dùng tệp `.html`,** hỏi muốn đổi slide nào. Người dùng nói sửa gì thì sửa tệp bài rồi chạy lại, không sửa tay tệp HTML.

Người dùng muốn có link để gửi người khác thì hỏi trước, rồi mới đưa tệp HTML lên artifact của Claude.

## Luật một slide

- Tiêu đề là một câu kết luận, tối đa 12 chữ.
- 2 tới 5 bước, mỗi bước tối đa 14 chữ. Một câu chốt, tối đa 24 chữ.
- Ngoài hình tối đa 70 chữ, trong hình tối đa 45 chữ.
- Ít nhất 3 icon, và cứ 10 chữ có một icon. Có ít nhất một vật chuyển động.
- Từ khó thì giải nghĩa ngay lần đầu, bằng một so sánh đời thường.
- Lời giải thích dài, nguồn số liệu, câu hỏi cho lớp thì để trong `notes`.

## Nghĩa của icon và màu

- `person` người · `people` nhóm khách · `robot` AI · `heart` khách hàng · `coin` tiền, mục tiêu · `wrench` quy trình · `book` kiến thức, dữ liệu · `hand` dừng lại hỏi · `lock` riêng tư · `check` xong, đã duyệt · `chat` tin nhắn · `clock` thời gian · `warning` nguy hiểm.
- Tên đủ các icon nằm trong `ICONS` ở đầu tệp `references/build_slides.py`.
- `gold` ý chính · `sky` AI, công cụ · `good` kết quả tốt · `bad` chỗ đau, chỗ sai · `ink` trung tính.
- Chuyển động: `bob` nhân vật chính · `pulse` chỗ quan trọng nhất · `shake` chỗ có vấn đề. Mỗi slide một tới ba kiểu là đủ.

## Điều AI không được làm

- Không tự nghĩ ra số liệu. Số nào chưa có nguồn thì ghi «giả định» hoặc bỏ.
- Không đưa tên thật, số điện thoại hay email của khách lên slide.
- Không hứa quá điều sản phẩm làm được. AI soạn, người duyệt rồi mới gửi khách.
