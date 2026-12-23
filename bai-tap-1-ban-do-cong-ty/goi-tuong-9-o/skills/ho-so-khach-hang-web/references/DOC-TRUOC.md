# references/ — bộ dựng tường sticky notes chạy lại được

Bộ tệp trong thư mục này gồm đủ ba phần để học viên xem mẫu và tự chạy lại trên dữ liệu của mình: script sinh trang, dữ liệu mẫu không chứa thông tin thật và trang HTML mẫu sinh trực tiếp từ chính script đó.

| Tệp | Là gì |
|---|---|
| `sinh-tuong.py` | Script sinh tường 9 ô cơ bản (bảng 3×3, ô `01-WHO` ở giữa) |
| `trang-mau.html` | Trang mẫu để xem bố cục, sinh trực tiếp từ `du-lieu-mau.json` |
| `du-lieu-mau.json` | Dữ liệu mẫu giả định (10 thẻ đủ 9 ô), không có tên người thật |
| `sinh-tuong-nhom.py` | Script sinh tường 9 ô có phân nhóm khách A–H, nút lọc nhóm và chuỗi chính |
| `trang-mau-nhom.html` | Trang mẫu có phân nhóm, sinh trực tiếp từ `du-lieu-mau-nhom.json` |
| `du-lieu-mau-nhom.json` | Dữ liệu mẫu giả định có phân nhóm A, B, C, H và 3 khoá hiển thị (`doi_tuong`, `ten_site`, `mo_ta_nguon`) |

Lưu ý: khi chạy, script tự tạo tệp `lich-su-ban.json` ngay cạnh nó để lưu sổ phiên bản. Đây là tệp sinh tự động, không phải dữ liệu đầu vào.

## Chạy lại trên dữ liệu mẫu

Bản cơ bản:
```bash
python3 sinh-tuong.py du-lieu-mau.json trang-mau.html
```

Bản có phân nhóm (nên chạy trong thư mục riêng của dự án học viên để tách `lich-su-ban.json`):
```bash
python3 sinh-tuong-nhom.py du-lieu-mau-nhom.json trang-mau-nhom.html
```

Chạy hai lần liên tiếp trên cùng một tệp JSON phải ra **cùng một mã kiểm md5**. Nếu không ra cùng mã kiểm thì kiểm lại xem có chỉnh sửa thủ công hoặc đưa đồng hồ vào thân trang hay không.

## Ba điểm cần nhớ khi dùng

1. **Dữ liệu mẫu không phản ánh tỉ lệ thật ở doanh nghiệp của bạn.** Mẫu cố ý chứa đủ các tầng màu để học viên nhìn thấy giao diện; khi chạy trên dữ liệu thật của bạn, các ô trống hoặc ít thẻ xanh chính là chỗ cần đi hỏi thêm khách.
2. **Bố cục là bảng 3×3, không phải 9 dải xếp dọc.** Ô giữa là `01-WHO` để mọi hiểu biết xoay quanh người khách.
3. **Không sửa tay tệp HTML.** Khi có thẻ mới hay cần sửa chữ, cập nhật tệp JSON rồi chạy lại script để không mất dữ liệu ở lần sinh sau.
