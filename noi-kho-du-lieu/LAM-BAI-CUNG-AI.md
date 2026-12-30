# Nối kho dữ liệu: các bước dành cho AI

Dùng khi người học muốn nối dữ liệu, và khi đang làm bài nào mà vướng vì AI chưa đọc được dữ liệu của họ.

## Bước 1. Nhắc bài học, để người học chọn

Nói đúng ý này, xưng hô theo cách hai bên đang dùng:

> Chỗ này cần nối em với kho dữ liệu của chị. Chị xem bài «1.7. Nối Claude với kho dữ liệu của bạn qua MCP», 3 phút 14 giây, ở https://hoc.aiboss.vn/bai/7 nhé. Chị xem đi xem lại để biết cách nối. Chị không muốn xem thì em nối giúp, chị chỉ cần tới đích.
> A. Tôi xem bài · B. Nối giúp tôi

- Chọn A: chờ. Người học xem xong quay lại thì hỏi chỗ nào chưa rõ, rồi cùng làm từ Bước 2.
- Chọn B: làm Bước 2 ngay, không giảng, không nhắc lại chuyện xem bài.
- Mở bài mà không xem được: chuyển luôn sang B, và nhắc người học nhắn Thanh để được mở bài.

## Bước 2. Dữ liệu nằm ở đâu

Trước buổi học kế tiếp, ít nhất phải nối được chỗ khách đang nói chuyện với công ty: Zalo, Email, Facebook. Hỏi một câu, chọn được nhiều chỗ, nối từng chỗ một: A Google Drive, Google Sheets · B Gmail, lịch Google · C tệp trên máy này (Excel, Word, PDF) · D tin nhắn Zalo · E Facebook (Trang, Messenger) · G phần mềm khác (bán hàng, quản lý khách, Notion…)

## Bước 3. Nối

- **C, tệp trên máy:** không cần nối. Hỏi thư mục nào, xin phép, rồi đọc.
- **D, Zalo:** dùng skill `tim-9-o-khach-hang` của kho này. Đã đăng nhập Zalo ở Bài tập 1 của CLAUDE MASTER thì dùng luôn phiên đó.
- **E, Facebook:** mở Facebook trong trình duyệt của app Claude, người học tự đăng nhập. AI chỉ đọc bài và tin nhắn của Trang hay tài khoản đó, không đăng, không trả lời khách.
- **A, B, G:** dùng trình kết nối (connector) của app Claude.
  1. Gọi công cụ `search_mcp_registry` với tên phần mềm, rồi `suggest_connectors` để hiện nút nối ngay trong khung chat. Chưa thấy hai công cụ này thì tìm bằng ToolSearch với chữ `mcp-registry`. Máy không có thì chỉ người học: bấm dấu **+** cạnh ô chat, chọn **Connectors** (có máy ghi **Add connectors**), tìm tên phần mềm, bấm nối.
  2. Người học tự đăng nhập, tự bấm đồng ý. AI không gõ mật khẩu hộ, không bấm đồng ý hộ, không nhận mật khẩu hay chìa trong khung chat.
  3. Nối xong mà chưa dùng được thì tìm lại công cụ bằng ToolSearch với tên phần mềm. Vẫn chưa thấy thì mở phiên mới trong đúng thư mục đang làm.
  4. Phần mềm không có trong danh sách: hỏi nó có nút xuất Excel hay CSV không. Có thì xuất ra, làm như C. Không có thì ghi lại tên phần mềm và hỏi Thanh trong kho của lớp.

## Bước 4. Thử một lần, chỉ đọc

Đọc ra ba tên tệp hay ba dòng mới nhất, đưa người học xem rồi hỏi: «Đúng kho của chị chưa?». Nhầm tài khoản thì chỉ người học ngắt ra, nối lại.

## Giữ an toàn

- Chỉ đọc. Muốn sửa, xoá, gửi hay chia sẻ thì hỏi trước từng lần.
- Không nối ngân hàng, mã đăng nhập một lần, tệp chứa mật khẩu.
- Dữ liệu của khách không đăng lên kho của lớp.

## Bước 5. Ghi lại, rồi quay về bài đang làm

Ghi một dòng vào `NGUON-DU-LIEU.md` ở thư mục đang làm: kho nào, nối bằng gì, đọc được gì, ngày nối. Rồi mở `cong-ty-cua-toi/ban-do-cong-ty.md`, sửa tầng «Học hỏi và dữ liệu»: chỗ nào AI đã đọc được, chỗ nào chưa. Tầng này trống thì AI chỉ đề xuất chung chung, không ra được việc đúng cho công ty. Xong quay lại đúng bước đang dở. Phiên sau đọc tệp này trước, để không hỏi lại người học.
