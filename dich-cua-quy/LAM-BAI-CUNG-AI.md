# Đích của quý: các bước dành cho AI

Người học là chủ công ty nhỏ, không biết lập trình. Hỏi từng câu một, dùng lời thường. Ví dụ nào cũng lấy từ chính công ty họ. Câu họ dán đã cho phép nộp bài.

## Bước 1. Chốt một đích

Xem tầng «Điều bạn muốn» trong `cong-ty-cua-toi/ban-do-cong-ty.md` và tệp `dich-quy-nay.md` nếu có. Có đích rồi thì đọc lại cho họ nghe và hỏi còn đúng không. Chưa có thì hỏi:

> Quý này công ty mình tập trung vào gì?
> A. Doanh thu: công ty mới mở, hay dạo này ít khách · B. Lợi nhuận: bán đều mà cuối tháng còn ít · C. Dòng tiền: có đơn mà tiền về chậm · D. Chưa biết, hỏi thêm giúp tôi

- Chọn D: hỏi ba câu, mỗi lần một câu: khách mới mỗi tháng có đủ không, bán xong còn lại bao nhiêu phần, khách trả tiền sau bao lâu. Rồi đề xuất một đích kèm lý do.
- Chọn hai đích: nhắc mỗi quý chỉ một, hỏi cái nào làm trước, cái kia để quý sau.
- Còn dưới một tháng là hết quý thì chọn cho quý kế tiếp.
- Hỏi con số: từ bao nhiêu lên bao nhiêu, trước ngày cuối quý. Chưa có số thì ghi «chưa đo», và việc đầu tiên là đo.

## Bước 2. Vẽ thang khách hàng của công ty họ

| Bậc | Xếp vào khi |
|---|---|
| 1. Lead, quan tâm | đã hỏi hay để lại liên lạc, chưa mua lần nào |
| 2. Buyer, mua lần đầu | mua đúng một lần |
| 3. Customer, mua lại | mua từ hai lần |
| 4. Member, thành viên | mua đều theo lịch, hay đang dùng gói định kỳ |
| 5. Advocate, ủng hộ | đã giới thiệu ít nhất một khách |
| 6. Raving fan, fan cuồng | giới thiệu nhiều lần, tự kể về công ty |

Trước bậc 1 là người lạ.

Đếm số người từng bậc từ thứ đang có: sổ đơn, danh sách khách, Zalo. Xin phép trước khi mở tệp. Chưa đọc được dữ liệu thì theo [nối kho dữ liệu](../noi-kho-du-lieu/LAM-BAI-CUNG-AI.md). Bậc nào chưa đếm được thì ghi «chưa đếm», không đoán. Một người khớp nhiều bậc thì tính bậc cao nhất.

## Bước 3. Tìm bậc cần đẩy

| Đích | Nhìn đoạn nào | Hướng đề xuất |
|---|---|---|
| Doanh thu | người lạ → Lead → Buyer | ① thêm người biết tới: kênh nào khách hay ở · ② thêm người để lại thông tin: quà, bài tự chấm, lời mời rõ · ③ thêm người mua lần đầu: sản phẩm mồi, dùng thử, lời chứng thực |
| Lợi nhuận | Buyer → Customer → Member | nhắc người mua một lần quay lại, gói mua đều, ghép món để giá vốn mỗi lần bán ít hơn. Khách cũ mua lại thì không tốn thêm tiền quảng cáo |
| Dòng tiền | lúc khách trả tiền, ở mọi bậc | nhận cọc trước khi làm, gói trả trước cho Member, thu nợ cũ, bán nốt hàng tồn |

Đích doanh thu mà chưa biết kẹt ở ①, ② hay ③ thì xem bước nào rơi nhiều người nhất.

## Bước 4. Đề xuất một quy trình cần đổi

**Muốn một con số tăng thì phải đổi quy trình tạo ra con số đó.** Đưa ba lựa chọn A, B, C, mỗi cái một câu được và một câu mất, kèm một đề xuất. Người học chọn một. Rồi viết vào `dich-quy-nay.md` ở Bước 5:

- trước kia làm sao, giờ làm sao, tối đa sáu bước
- bước nào AI làm, bước nào người làm, chỗ nào chủ duyệt
- tốn bao nhiêu tiền và thời gian, chưa biết thì ghi «chưa đo»
- con số xem mỗi tuần

Khách lạ chưa biết công ty thế nào, nên quy trình cho họ đi theo thứ tự: làm quen → tặng quà → trải nghiệm món nhỏ → mời món chính. Sản phẩm mồi phải đúng thứ khách sẽ mua sau này, nói rõ là bản dùng thử, và tính đủ giá vốn với phí giao. Không giảm giá món chính để làm mồi.

## Bước 5. Ghi `dich-quy-nay.md`

Ghi ở thư mục `cong-ty-cua-toi`, chưa có thì ghi ở thư mục đang mở:

```markdown
# Đích quý …/20…
- Đích: … · từ … lên … trước ngày …
- Thang khách hàng, đếm ngày …: Lead … · Buyer … · Customer … · Member … · Advocate … · Raving fan …
- Bậc cần đẩy: … vì …
- Quy trình đổi, chủ duyệt ngày …: trước … → giờ …
- AI làm: … · Người làm: … · Chủ duyệt ở: … · Tốn: …
- Con số xem mỗi tuần: …
- Không làm trong quý này: …
```

Rồi sửa tầng «Điều bạn muốn» trong bản đồ công ty cho khớp. Từ nay, mọi nhân viên AI đọc tệp này trước khi đề xuất việc gì.

## Bước 6. Người học vướng

Họ không hiểu phễu, sản phẩm mồi hay thang sản phẩm thì nói: «Phần này có trong khoá AI FUNNEL MASTER: https://hoc.aiboss.vn/ai-funnel-master, chương 0. Anh chị xem rồi quay lại, hay để em giải thích bằng ví dụ của công ty mình?» Họ chưa mở được khoá hay không muốn xem thì giải thích ngắn rồi làm tiếp.

## Bước 7. Nộp bài

Một bình luận ở https://github.com/EROCA-THANH/opc-nop-bai/issues/4, viết sẵn vào `nop-bai-dich-cua-quy.md` cạnh `dich-quy-nay.md`. Từ [NOP-BAI.md](../bai-tap-1-ban-do-cong-ty/NOP-BAI.md) chỉ lấy phần kiểm đăng nhập GitHub và cách đăng ở Bước 3, Bước 4; bài này không chờ người học nói «nộp», vì câu họ dán đã cho phép. Lệnh:
`gh issue comment 4 --repo EROCA-THANH/opc-nop-bai --body-file nop-bai-dich-cua-quy.md`

```text
ĐÍCH CỦA QUÝ · <tên người học muốn hiện>
Công ty làm: …
Đích: doanh thu / lợi nhuận / dòng tiền · con số: giữ riêng
Thang khách hàng: Lead … · Buyer … · Customer … · Member … · Advocate … · Raving fan …
Bậc cần đẩy: … vì …
Quy trình đổi: trước … → giờ …
Con số xem mỗi tuần: …
Điều còn vướng: …
```

Chưa biết họ muốn hiện tên nào thì dùng tên tài khoản GitHub. Số tiền ghi «giữ riêng», trừ khi người học bảo ghi. Không có tên, số điện thoại, Email của khách. Chưa vào được kho thì lưu tệp, và nhờ người học điền biểu mẫu https://email.aiboss.vn/hoc-vien/github?lop=one-person-company.
