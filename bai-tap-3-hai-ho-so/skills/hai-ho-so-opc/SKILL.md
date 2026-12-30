---
name: hai-ho-so-opc
description: Dựng bộ não thứ hai của doanh nghiệp gồm hai hồ sơ (Hồ sơ doanh nghiệp 9 ngăn + Hồ sơ khách hàng 9 ô) từ dữ liệu thô đang có sẵn (thẻ tin nhắn Zalo, phản hồi khách, ghi chú doanh nghiệp, phiếu khảo sát). Chạy một mạch GOM → XẾP → BỒI → soát 4 lỗi dữ liệu → thiết kế giá trị → một quy trình mẫu, kèm bảng tự chấm đo được bằng số. Không hỏi câu nào khi chạy. Dùng khi học viên muốn gom dữ liệu đang có thành bộ hồ sơ Markdown cho dự án.
---

# Hai hồ sơ — dựng bộ não thứ hai của doanh nghiệp từ dữ liệu có sẵn

> Bản cho học viên khoá One Person Company, dựa trên skill `hai-ho-so-opc` bản v1.5, 30/11/2026. Làm Bài tập 3 thì theo `LAM-BAI-CUNG-AI.md` của bài. Các skill khác nhắc bên dưới thuộc lớp CLAUDE MASTER, chưa cài vẫn làm được bài này.

## Skill này làm gì

Bộ não thứ hai của doanh nghiệp gồm **hai hồ sơ**: **hồ sơ doanh nghiệp** (biết mình) và **hồ sơ khách hàng** (biết khách). Thiếu một nửa thì AI vẫn phải đoán.

Skill này biến dữ liệu thô học viên đang có sẵn thành hai hồ sơ Markdown theo đúng mạch:

```
GOM  →  XẾP  →  BỒI  →  SOÁT 4 LỖI  →  THIẾT KẾ GIÁ TRỊ  →  MỘT QUY TRÌNH MẪU
```

Khác với skill `ho-so-khach-hang-web` (chỉ lo nửa hồ sơ khách và xuất ra trang HTML tường sticky notes), skill này dựng **cả hai hồ sơ** và xuất ra **thư mục Markdown** có bảng tự chấm. Hai skill nối nhau: gom và xếp thành hai hồ sơ bằng skill này, đồng thời đưa thẻ khách sang `ho-so-khach-hang-web` để dựng tường thẻ dán.

## Luật cứng: chạy một mạch, không hỏi

Skill này **không hỏi câu nào** khi chạy. Chỗ nào thiếu dữ liệu thì ghi thẳng dòng `_chưa có dữ liệu — cần bồi_` rồi đi tiếp. Nhìn thấy bản đồ chỗ trống trên giấy giúp học viên biết chính xác cần bổ sung phần nào dễ hơn nhiều so với phải tự nhớ.

## Trước khi chạy: AI đọc được dữ liệu chưa

Dữ liệu là tệp trên máy thì chạy luôn. Nằm ở Google Drive, Gmail hay phần mềm khác thì nối trước, theo https://github.com/erocathanh/opc-bai-tap/blob/main/noi-kho-du-lieu/LAM-BAI-CUNG-AI.md. Người học vướng ở đây thì nhắc họ xem bài «1.7. Nối Claude với kho dữ liệu của bạn qua MCP»: https://hoc.aiboss.vn/bai/7. Họ không muốn xem thì AI nối giúp luôn.

## Cách chạy

```bash
python3 references/script-chay.py --tu-thu                                  # tự thử cách đọc và xếp ngăn, dòng cuối phải là «TỰ THỬ ĐẠT»
python3 references/script-chay.py <thu-muc-du-lieu-tho> <thu-muc-ket-qua>
```

Đầu vào nhận `.json` (thẻ 9 ô), `.md`, `.txt`. Thư mục kết quả đã có hồ sơ thì máy dừng và gợi ý thư mục mới, không ghi đè.

**Cách ghi tệp về doanh nghiệp:** mỗi đoạn mở bằng tên ngăn, ví dụ `Con người: chủ xưởng và hai thợ.`, hoặc đặt dưới tiêu đề `## Con người`. Tiêu đề giữ mọi dòng bên dưới nó, kể cả dưới tiêu đề con như `### Ca tối`, tới tiêu đề cùng cấp kế tiếp; dòng nào có nhãn riêng như `Bán hàng: …` thì theo nhãn đó. Đoạn không ghi tên ngăn thì máy đoán theo từ khoá, nên có thể sai: máy in ra dòng `ĐOÁN` để bạn đọc lại.

**Luật đặt tên tệp quyết định hồ sơ:**
- Tệp có chữ `doanh-nghiep` trong tên (ví dụ `ghi-chu-doanh-nghiep.md`) → đi vào **Hồ sơ doanh nghiệp**.
- Mọi tệp còn lại (ví dụ `the-khach-zalo.json`) → đi vào **Hồ sơ khách hàng**.

Không để lẫn mô tả doanh nghiệp với dữ liệu khách trong cùng một tệp: máy xếp cả tệp vào một hồ sơ theo tên tệp. Tệp hỏng hay tệp loại khác (Word, ảnh) thì máy không đọc được, bảng tự chấm ghi tên tệp đó.

## Ba bước GOM — XẾP — BỒI

### 1. GOM — đọc mọi thứ đang có
- Đọc tin nhắn Zalo bằng skill `doc-zalo-goi-y-tra-loi` (hoặc Trang Facebook bằng ứng dụng Meta riêng của học viên nếu có). Chỉ dùng phần đọc; trả lời khách luôn chờ chủ doanh nghiệp duyệt đúng câu.
- **Lưu đúng khuôn thẻ `.json`** trước khi đưa vào thư mục đầu vào của `script-chay.py`:
  ```json
  {"the": [{"o": "01-WHO", "chu": "<nguyên văn lời khách>", "nguyen_van": "true"}]}
  ```
  Mã `o` phải khớp một trong 9 mã chuẩn: `01-WHO`, `02-JOBS`, `03-PAINS`, `04-GAINS`, `05-TRIGGERS`, `06-OBJECTIONS`, `07-LANGUAGE`, `08-BUYING-JOURNEY`, `09-VOICE-OF-CUSTOMER`.
- Bỏ tin nhắn của chính chủ doanh nghiệp; chỉ trích lời của khách. Không thả bản chép thô nguyên hội thoại vào thư mục đầu vào: máy giữ hết mọi câu, kể cả câu của chủ doanh nghiệp, và chỉ đoán ô theo từ khoá. Câu nào không đoán được thì nằm ở mục «Chưa xếp được vào ô nào» cuối hồ sơ khách.
- Tên tệp dữ liệu khách **không** mang chữ `doanh-nghiep`.

### 2. XẾP — chia hai hồ sơ rõ ràng
- **Hồ sơ khách hàng** xếp vào 9 ô:
  - Khách là ai (`01`) · Đang cố làm gì (`02`) · Khó chịu gì (`03`) · Muốn đạt gì (`04`) · Lúc đi tìm (`05`) · Vì sao chưa mua (`06`) · Từ họ dùng (`07`) · Chặng mua (`08`) · Câu vàng (`09`, nguyên văn).
- **Hồ sơ doanh nghiệp** xếp vào 9 ngăn:
  - Công ty · Thương hiệu · Sản phẩm · Giá trị chào bán · Tiếp thị · Bán hàng · Phục vụ · Con người · Quy tắc kinh doanh.
  - Ngăn trống vẫn hiện rõ kèm `_chưa có dữ liệu — cần bồi_` và dòng tổng `N/9 ngăn đã có dữ liệu`.

### 3. BỒI — ghi chỗ trống và hỏi khách để bồi dần
- Ô trống ghi `_chưa có dữ liệu — cần bồi_`; ô dưới 3 thẻ ghi `_ô mỏng — cần bồi thêm_`.
- Để bồi ô khách còn trống, học viên dùng skill `tu-van-ban-hang-minh-bach` soạn câu hỏi nhẹ (mỗi lần tối đa 2 tin, mỗi tin 1 câu, ưu tiên ô 01 «Khách là ai» để khách kể ngành nghề và vai). Chỉ gửi khi chủ doanh nghiệp duyệt đúng câu. Câu trả lời mới lưu thành thẻ `.json` rồi chạy lại `script-chay.py`.

## Soát 4 lỗi dữ liệu (đo bằng số)

| Lỗi | Cách máy đo |
|---|---|
| Dữ liệu CHƯA TỒN TẠI | đếm số ô trống trong 9 ô |
| Dữ liệu NẰM RẢI RÁC | đếm số nguồn tệp rời nhau |
| Dữ liệu CHƯA CÓ CẤU TRÚC | đếm số mẩu chưa xếp được vào ô nào |
| Dữ liệu CHƯA LẤY ĐÚNG LÚC | đếm số ô mỏng dưới 3 thẻ |

## Đầu ra trong `<thu-muc-ket-qua>`

```
ho-so-doanh-nghiep.md    hồ sơ doanh nghiệp 9 ngăn
ho-so-khach-hang.md      hồ sơ khách hàng 9 ô
bo-nao-thu-hai.md        trang tổng: số đo · 4 lỗi · thiết kế giá trị · quy trình mẫu
checklist-tu-cham.md     bảng tự chấm 10 tiêu chí đo được bằng số
```

## Che thông tin cá nhân (PII) trước khi đưa kết quả ra ngoài máy

Trước khi nộp bài hoặc chia sẻ tệp ra ngoài máy của học viên, chép hai hồ sơ sang một thư mục riêng, ví dụ `nop-bai/`, rồi chạy bộ kiểm và che (`che-pii.py`) trên bản chép đó. Không che thẳng vào hồ sơ đang dùng: lệnh che thay cả số tiền, nên AI sẽ mất giá bán để trả lời khách.

```bash
python3 references/che-pii.py --tu-thu              # tự chứng minh thước đo còn sống trước
python3 references/che-pii.py <thu-muc-nop-bai>     # che số điện thoại, email, liên kết, số tiền, tên thật
python3 references/che-pii.py --do <thu-muc-nop-bai> # đo lại, phải ra 0
```

Nếu muốn che thêm tên thật cụ thể của khách, đặt danh sách tên (mỗi tên một dòng) vào `references/ten-that.txt` trong thư mục làm việc riêng của bạn (không nộp hay đẩy tệp này lên mạng).

## Ranh giới với các skill cùng bộ

| Việc | Skill dùng |
|---|---|
| Đọc tin Zalo, lọc bỏ qua và phân loại 4 nhóm | `doc-zalo-goi-y-tra-loi` |
| Soạn câu hỏi bồi ô còn thiếu (chờ duyệt từng câu) | `tu-van-ban-hang-minh-bach` |
| Dựng hai hồ sơ Markdown + bảng tự chấm 10 tiêu chí | **skill này (`hai-ho-so-opc`)** |
| Dựng trang tường sticky notes 3×3 trực quan | `ho-so-khach-hang-web` |
