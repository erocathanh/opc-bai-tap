# Bộ não thứ hai — trang tổng

> Máy dựng từ các tệp trong thư mục nguồn. Muốn sửa thì sửa ở nguồn rồi chạy lại.

Bộ não thứ hai gồm **hai hồ sơ**: hồ sơ doanh nghiệp (biết mình) và hồ sơ khách (biết khách).
Thiếu một nửa thì AI vẫn phải đoán.

## Số đo lần chạy này

| Mục | Số |
|---|---|
| Nguồn dữ liệu đọc được | 2 |
| Mẩu vào hồ sơ khách | 27 |
| Mẩu vào hồ sơ doanh nghiệp | 9 |
| Mẩu chưa xếp được | 0 |
| Ô đủ dày (từ 3 thẻ) | 9/9 |

## Bốn lỗi dữ liệu

| Lỗi | Đang mắc | Số đo |
|---|---|---|
| Dữ liệu CHƯA TỒN TẠI | không | 0/9 ô trống: không |
| Dữ liệu NẰM RẢI RÁC | CÓ | 2 nguồn rời: ghi-chu-doanh-nghiep.md, the-khach-mau.json |
| Dữ liệu CHƯA CÓ CẤU TRÚC | không | 0 mẩu chưa xếp được vào ô nào |
| Dữ liệu CHƯA LẤY ĐÚNG LÚC | không | 0 ô mỏng dưới 3 thẻ: không |

## Từ hồ sơ ra thiết kế giá trị

Ô dày nhất lúc này là **Khách là ai** (3 mẩu).
Đó là chỗ nên thiết kế giá trị trước, vì nó có bằng chứng nhiều nhất.

## Một quy trình mẫu cho người-làm-thay

1. Mở hồ sơ khách, đọc ô Khách là ai và ô Từ họ dùng.
2. Viết nháp bằng đúng lời khách đang dùng, không đổi sang lời mình.
3. Soát lại bằng hồ sơ doanh nghiệp: có đúng giọng và đúng thứ mình bán không.
4. Người duyệt trước khi gửi đi.
