---
name: ho-so-khach-hang-web
description: Dựng và nuôi lớn Customer Wiki (hồ sơ khách hàng) dưới dạng tường sticky notes (thẻ dán dạng ghi chú) trên trang HTML mở ngay trong trình duyệt của học viên — mỗi hiểu biết về khách là một sticky note; mỗi lần chạy lại thì soát kho trước (trùng thì bồi số lần, đầu người, mật độ; chưa có mới dán thẻ mới; không bao giờ xoá thẻ). Bố cục bảng 3×3 quanh ô 01-WHO ở chính giữa, có 9 ô Customer Wiki (WHO, JOBS, PAINS, GAINS, TRIGGERS, OBJECTIONS, LANGUAGE, BUYING JOURNEY, VOICE OF CUSTOMER) và phân nhóm khách A–H. Dùng khi học viên muốn dựng tường thẻ dán khách hàng từ tin nhắn Zalo, Trang Facebook hoặc dữ liệu khách có sẵn.
---

# Tường sticky notes — hồ sơ khách hàng 9 ô dày thêm mỗi lần chạy

> Bản dùng chung với lớp CLAUDE MASTER, dựa trên skill `ho-so-khach-hang-web` bản v1.12, 30/11/2026.

## Vì sao dựng tường sticky notes thay vì tệp văn bản nằm im

1. **Bằng chứng không bị giấu mà cũng không làm rối mắt:** mặt thẻ chỉ hiện câu chữ ngắn, nhãn nguồn, màu tầng bằng chứng và ngày xác nhận gần nhất (`last_validated`). Toàn bộ hồ sơ (số lần nhắc, số đầu người, mật độ, nguồn truy ngược, các lần quét thấy) nằm sau một cú bấm vào thẻ.
2. **Chống vòng tự tham chiếu:** lấy hồ sơ tự suy từ bài bán hàng của mình đi chấm lại chính bài bán hàng của mình thì lúc nào cũng khớp mà không nói lên nhu cầu thật của khách. Phần đáng giá nhất là lời khách thật và chỗ lệch giữa lời khách với suy đoán của mình.
3. **Hồ sơ nhìn thấy được và dày lên theo thời gian:** mỗi lần có tin nhắn hay hội thoại mới, AI soát kho trước rồi bồi số vào thẻ cũ hoặc dán thêm thẻ mới; không xoá thẻ cũ và không đẻ nhiều bản trùng lặp.

## Khung 9 ô Customer Wiki

Mỗi thẻ chỉ nằm trong **đúng một ô** (không nhân bản một thẻ ra nhiều ô):

| # | Ô | Câu hỏi ô đó trả lời | Dấu nhận biết trong nguyên liệu |
|---|---|---|---|
| 01 | **WHO** | Khách là ai? | ngành nghề, vai trò (chủ, quản lý, làm tự do), quy mô dự án |
| 02 | **JOBS** | Họ đang cố làm gì? | «muốn…», «cần…», «để mà…» kèm hành động cụ thể |
| 03 | **PAINS** | Cái gì làm họ khó chịu? | «mệt», «ngại», «kẹt», «trễ», «sửa đi sửa lại», kể cảnh vướng mắc |
| 04 | **GAINS** | Họ thật sự muốn đạt gì? | «giá mà…», «ước…», «chỉ cần… là đủ» |
| 05 | **TRIGGERS** | Cái gì làm họ bắt đầu đi tìm? | mốc thời điểm, sự cố vừa xảy ra, «hôm đó tự nhiên…» |
| 06 | **OBJECTIONS** | Vì sao họ chưa mua? | «sợ…», «nhưng…», «chưa chắc…», «lo phát sinh», «không kịp lịch» |
| 07 | **LANGUAGE** | Họ gọi vấn đề bằng từ gì? | **nguyên chữ khách dùng**, không dịch sang chữ chuyên ngành của mình |
| 08 | **BUYING JOURNEY** | Họ đi qua mấy chặng? | biết tới từ đâu → hỏi gì / so gì → điều gì giúp họ quyết |
| 09 | **VOICE OF CUSTOMER** | Câu vàng để trích | câu nguyên văn đọc lên thấy rõ người thật, cảnh thật |

Lưu ý: **ô 07 (LANGUAGE)** và **ô 09 (VOICE OF CUSTOMER)** bắt buộc giữ **nguyên văn** chữ khách dùng.

## Bốn câu chấm bằng chứng cho từng thẻ

1. **Ai nói câu này?** (mỗi thẻ bắt buộc có một tầng, không dán thẻ không tầng):
   - 🟢 **KHÁCH NÓI (`xanh`):** người thật nói trong hội thoại, khảo sát, bình luận; có nguồn ngày giờ truy ngược được.
   - 🟡 **MÌNH SUY (`vang`):** suy từ nội dung của mình, tài liệu thị trường hay ghi chú cũ; dùng định hướng, không gọi là lời khách.
   - 🔴 **MÌNH ĐOÁN (`do`):** giả định chưa có nguồn; chỉ treo trên tường như câu hỏi cần đi kiểm chứng.
   - 🕸 **BỤI (`bui`):** thẻ quá lâu chưa có người nhắc lại (ví dụ quá 90 ngày khi gộp tường hoặc quá 12 tháng không xác nhận lại); không xoá nhưng không làm căn cứ quyết định mới khi chưa kiểm lại.
2. **Mấy người nói (không phải mấy lần)?** Đếm **đầu người**: một khách nhắn 5 lần cùng một ý chỉ tính là **1 người**.
   - Từ 3 người trở lên: vào tường ở vị trí chính.
   - 2 người: vào tường, ghi rõ số người.
   - 1 người: chỉ đưa vào nếu là tầng 🟢 và câu có cảnh cụ thể, giá trị rõ.
3. **Nói khi nào?** Ghi ngày xác nhận gần nhất (`last_validated`).
4. **Tường có đang tự chấm chính nội dung tạo ra nó không?** Nếu phần lớn thẻ là 🟡 suy từ nội dung của mình thì gắn cảnh báo rõ ở đầu tường và ưu tiên thu thêm thẻ 🟢 từ hội thoại thật.

## Quy trình 6 bước dành cho học viên

### Bước 1 — Chọn phân khúc và gom nguyên liệu thật
- Một tường = **một phân khúc khách hàng**. Lưu tệp dữ liệu trong thư mục riêng của dự án học viên, ví dụ `du-lieu-rieng/tuong-khach/`.
- Lập bảng khai nguồn trước khi đọc (loại nguồn, tầng bằng chứng, số người, ngày đọc):
  - **Zalo:** dùng skill `doc-zalo-goi-y-tra-loi` (chỉ đọc; mở hội thoại là Zalo báo «đã xem» nên lọc bỏ qua trước khi mở). Nhãn nguồn mặt thẻ ghi dạng `Tin nhắn Zalo · <tên tài khoản doanh nghiệp>` hoặc `Nhóm Zalo · <tên nhóm>`. Không đưa tên khách lên mặt thẻ (tên nằm trong trường `nguoi_that`, bấm thẻ mới mở nếu tường dùng nội bộ).
  - **Trang Facebook (không bắt buộc):** học viên tự tạo ứng dụng Meta của chính mình và lưu khoá riêng trong thư mục dự án, không dùng ứng dụng hay chìa khoá của người khác. Nhãn nguồn ghi `Bình luận · <tên Trang>` hoặc `Tin nhắn · <tên Trang>`.
  - **Nguồn khác:** ghi chú cuộc gọi, phiếu khảo sát, Email phản hồi, hoặc thư mục `du-lieu-mau/` khi đang tập.
- **Bảo vệ thông tin nhạy cảm:** không chép số điện thoại, Email, số tài khoản ngân hàng vào thẻ hay trang HTML.

### Bước 2 — Cắt thành thẻ một-ý và xếp vào 9 ô
- 1 thẻ = 1 ý. Câu dài chứa hai ý thì tách làm hai thẻ.
- Gắn mã truy ngược (`t001`, `t002`... hoặc mã theo nhóm `A.1`, `B.1`...).
- Tin rác («ok», «hay quá», thả tim) thì bỏ qua, không dán lên tường.
- Ô trống là **số đo thật** cho thấy mình đang thiếu hiểu biết ở đâu — không cố bịa cho đầy 9 ô.

### Bước 3 — Hỏi thêm khách cho ô còn trống (ưu tiên ô 01)
- Liệt kê các ô trống hoặc ô mỏng. Ưu tiên **ô 01 (WHO — ngành nghề và vai)** để khách không rơi vào nhóm «chưa rõ nghề» (nhóm H).
- Soạn bản nháp câu hỏi theo skill `tu-van-ban-hang-minh-bach` (mỗi lần tối đa 2 tin, mỗi tin một câu ngắn, đồng cảm rồi gợi một ô còn thiếu).
- Chỉ gửi khi học viên (chủ doanh nghiệp) duyệt đúng câu đó. Khi khách trả lời, đưa câu trả lời quay lại Bước 1 như nguồn mới có ngày.

### Bước 4 — Soát kho trước rồi mới bồi số hoặc dán thẻ mới
- Trước khi dán thẻ mới, mở tệp `the-<ngày>.json` cũ ra kiểm tra xem đã có thẻ cùng ý chưa:
  - **Đã có:** không tạo thẻ trùng; bồi số vào thẻ cũ (`so_lan`, `so_nguoi` chỉ cộng đầu người mới theo `da_dem`, tính lại `mat_do = so_nguoi / co_mau`, cập nhật `last_validated`, thêm ngày vào `lan_thay`, nâng `tang` nếu có khách thật nói).
  - **Chưa có:** dán sticky note mới.
  - **Ngược ý thẻ cũ:** không xoá thẻ cũ; đặt `trang_thai: "lat"` (gạch ngang) và dán thẻ mới ghi rõ `de_boi`.
- Luôn xếp thẻ trong ô theo **`mat_do`** (tỉ lệ đầu người trên cỡ mẫu), không xếp theo `so_lan`, để tránh bị đánh lừa khi cỡ mẫu tăng lên.

### Bước 5 — Phân nhóm khách (A–H) và nối chuỗi có bằng chứng
- **Ô 01 (WHO):** tách theo nhóm nghề khách **tự nói rõ** (ví dụ A: chủ doanh nghiệp nhỏ · B: dịch vụ chuyên môn · C: xây dựng–nội thất...; người chưa nói nghề vào nhóm cuối H «chưa rõ nghề», không đoán).
- **8 ô còn lại:** gắn mã `[chữ nhóm].[số]` (ví dụ `A.1`, `AB.1`).
- **Nối thẻ (`noi_voi`):** chỉ nối hai thẻ ở hai ô khác nhau khi **cùng một khách hàng thật** nói cả hai ý. Không nối chỉ vì nghe hợp lý.
- **Chuỗi chính (`chuoi_chinh`):** mỗi nhóm rút 1–3 chuỗi `Việc muốn làm (JOBS) → Nỗi đau (PAINS) → Mong muốn (GAINS)` từ các thẻ đã nối.
- Điền đủ ba khoá hiển thị cấp tường trong JSON để trang mang đúng tên doanh nghiệp của học viên: `doi_tuong`, `ten_site`, `mo_ta_nguon`.

### Bước 6 — Sinh trang tường 3×3 mở ngay trên máy học viên
Không gõ tay HTML từng thẻ. Chạy một trong hai bộ dựng sẵn trong `references/`:

- **Bản 9 ô cơ bản (`sinh-tuong.py`):**
  ```bash
  python3 references/sinh-tuong.py du-lieu-rieng/tuong-khach/the-YYYY-MM-DD.json du-lieu-rieng/tuong-khach/tuong-khach.html
  ```
- **Bản 9 ô có phân nhóm A–H, nút lọc nhóm và chuỗi chính (`sinh-tuong-nhom.py`):**
  ```bash
  python3 references/sinh-tuong-nhom.py du-lieu-rieng/tuong-khach/the-nhom-YYYY-MM-DD.json du-lieu-rieng/tuong-khach/tuong-khach-nhom.html
  ```

Mở tệp `.html` vừa sinh trực tiếp trong trình duyệt trên máy của học viên (không đưa trang chứa dữ liệu khách thật lên web công khai không có mật khẩu). Chạy lại hai lần trên cùng một tệp JSON phải ra **cùng một mã md5** (nhờ tách phần thân và sổ `lich-su-ban.json`).

## Khuôn dữ liệu một sticky note (JSON)

```json
{
  "ma": "A.1",
  "o": "03-PAINS",
  "nhom": ["A"],
  "ma_nhom": "A",
  "chu": "Bị trễ tiến độ bàn giao 3 tuần làm lỡ lịch khai trương",
  "quote": "Đợt trước làm với đội cũ bị trễ gần 3 tuần, suýt lỡ ngày khai trương cơ sở mới.",
  "nguyen_van": true,
  "tang": "xanh",
  "so_lan": 2,
  "so_nguoi": 1,
  "co_mau": 5,
  "mat_do": 0.2,
  "da_dem": ["khach-a"],
  "last_validated": "2026-11-30",
  "lan_thay": ["2026-11-30"],
  "nguon_loai": "Tin nhắn Zalo",
  "nguon_trang": "Zalo doanh nghiệp",
  "nhan_nguon": "Tin nhắn Zalo · Zalo doanh nghiệp",
  "nguoi_that": [{"ten": "Khách A", "nhom": "A", "loai": "Tin nhắn Zalo", "trang": "Zalo doanh nghiệp"}],
  "nguon": ["Tin nhắn Zalo 30/11 09:15 — Khách A"],
  "ly_do_tang": "Khách hàng thật tự chia sẻ trong hội thoại Zalo",
  "trang_thai": "song"
}
```

## Luật hình hài tường 3×3 (đã cài sẵn trong script sinh)

- **Một tấm bảng 3×3**, không xếp thành 9 dải dọc và không vẽ hình tròn chia múi.
- **Ô giữa là `01-WHO`:** khách ở tâm, 8 ô hiểu biết vây quanh (hàng trên: `02-JOBS · 03-PAINS · 04-GAINS`; hàng giữa: `05-TRIGGERS · 01-WHO · 06-OBJECTIONS`; hàng dưới: `07-LANGUAGE · 08-BUYING-JOURNEY · 09-VOICE-OF-CUSTOMER`). Trên màn hình hẹp, `01-WHO` nhảy lên đầu.
- **Nhãn bảng ghi «CUSTOMER WIKI»**, không dựng kèm nửa chào hàng trên cùng một tấm bảng (phần thiết kế giá trị đi sau khi đã có bằng chứng khách hàng).
- **Dáng giấy dán thật:** mỗi thẻ nghiêng và lệch nhỏ neo theo băm mã thẻ (`md5(ma)`) nên không nhảy loạn khi tải lại; ô dày thì cuộn bên trong ô hoặc bấm «mở hết», không giấu hay xoá thẻ nào.
- **Ô nổi chi tiết:** mỗi thẻ là `<button>`, bấm vào hiện đầy đủ câu nguyên văn, số liệu, nguồn truy ngược và thẻ liên kết; đóng bằng phím `Esc` hoặc bấm ra ngoài.

## Tránh các lỗi hay gặp

- Không dán thẻ khi chưa soát kho xem có thẻ cùng ý hay chưa.
- Không gọi số lần nhắc (`so_lan`) là số đầu người (`so_nguoi`), và không bỏ qua mật độ (`mat_do`).
- Không dịch lại chữ của khách sang chữ chuyên ngành của mình ở ô `07-LANGUAGE`.
- Không sửa tay trực tiếp tệp HTML sinh ra (sửa dữ liệu JSON rồi chạy lại script).
- Không đưa tường chứa tên thật của khách ra mạng công khai không khoá.
