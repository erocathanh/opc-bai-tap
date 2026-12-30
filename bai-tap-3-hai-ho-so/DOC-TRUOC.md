# Bài tập 3: bộ não thứ hai, gồm hai hồ sơ

AI chỉ làm việc sát với bạn khi biết hai điều: bạn là ai, và khách của bạn là ai. Bài này gom những gì bạn đang có thành hai hồ sơ đó, để AI tra lại được mà bạn không phải kể lại.

Làm xong, bạn có:

- **Hồ sơ doanh nghiệp,** chín ngăn: công ty, thương hiệu, sản phẩm, giá trị chào bán, tiếp thị, bán hàng, phục vụ, con người, quy tắc kinh doanh.
- **Hồ sơ khách hàng,** chín ô: khách là ai, đang cố làm gì, khó chịu gì, muốn đạt gì, lúc đi tìm, vì sao chưa mua, từ họ dùng, chặng mua, câu vàng.
- **Bảng tự chấm,** nói rõ ô nào còn trống để bạn biết cần hỏi khách thêm điều gì.

## Cần có

- App Claude trên máy tính, gói Pro trở lên. Bài làm ở thẻ Code. Bài đã thử trọn trên máy Mac, chưa thử trên máy Windows. Máy chưa có Python vẫn làm được: AI tự viết hai hồ sơ.
- Bộ khung đã cài ở Bài tập 2. Chưa cài vẫn làm được: AI lưu hai hồ sơ trong thư mục đang mở.
- Lời của khách, và điện thoại có Zalo bên cạnh. Khách nhắn Zalo thì AI tự đọc ngay trong app Claude: bạn bấm «Đồng bộ», rồi xác nhận trên điện thoại. Đã làm bài đăng nhập Zalo của lớp CLAUDE MASTER thì thường vào được luôn; Zalo hiện mã QR thì bạn quét bằng điện thoại. Khách nhắn ở Trang Facebook, Email, hay có sẵn phiếu khảo sát thì dán chữ vào ô chat, mỗi lần một khách, hoặc kéo tệp vào. Đã lưu tin Zalo ở Bài tập 1 của khoá này thì dùng tin đó, nên làm ở nhà vì nhiều chữ. Chưa có tin khách thì tập bằng tin mẫu của ba khách; hồ sơ doanh nghiệp vẫn là của bạn. Chưa có khách nào thì hỏi ba người thuộc nhóm bạn muốn bán, chép đúng lời họ.

## Bắt đầu

Mở app Claude, thẻ Code, vào phiên «Chỗ làm việc · Bài tập 2». Chưa có phiên đó thì làm bốn bước:

1. Bấm New session.
2. Bấm chỗ thư mục ngay dưới ô chat, chọn Open folder.
3. Cửa sổ hiện ra thì bấm New Folder, đặt tên, ví dụ `cong-ty-ai`, bấm Create rồi bấm Open. Máy Windows: New folder, rồi Select Folder.
4. Dưới ô chat hiện tên thư mục là được. Hiện «No folder» thì AI chưa có chỗ lưu.

**Cách 1. Bạn đã được mời vào kho bài tập của lớp.** Dán câu này:

```
Đọc kho https://github.com/EROCA-THANH/opc-nop-bai (chưa vào được thì đọc https://github.com/erocathanh/opc-bai-tap) và cùng tôi làm Bài tập 3.
```

Không nhớ mình đã được mời chưa thì cứ dùng Cách 1: AI chưa vào được kho của lớp thì tự đọc bản công khai.

**Cách 2. Bạn chưa được mời, hoặc muốn tự tải tệp về làm.** Tải [gói bài tập](https://github.com/erocathanh/opc-bai-tap/archive/refs/heads/main.zip), một gói dùng cho cả bốn bài. Tải xong để nguyên tệp, không cần giải nén. Rồi dán câu này:

```
Tôi vừa tải gói bài tập opc-bai-tap-main (tệp .zip hoặc thư mục) về thư mục Tải về (Downloads). Đọc README.md trong đó và cùng tôi làm Bài tập 3.
```

App hỏi xin đọc tệp, chạy lệnh hay mở trang chat.zalo.me thì bấm Allow. Chưa rõ nó xin gì thì hỏi AI trước rồi hãy bấm.

## Bạn sẽ thấy gì

1. AI viết sẵn phần về doanh nghiệp từ những gì đã biết ở Bài tập 1 và 2, đưa bạn sửa.
2. AI xin lời khách, có bốn cách. A: bạn nêu tên ba khách, bấm «Đồng bộ», rồi AI tự đọc Zalo. B: dán chữ hay kéo tệp vào, khi khách nhắn ở chỗ khác. C: dùng tin Zalo đã lưu ở Bài tập 1 của khoá này, làm ở nhà. D: tập bằng tin mẫu. Chọn A mà quá năm phút Zalo chưa vào được hay chưa đồng bộ xong thì chuyển sang D, lúc khác làm lại A.
3. AI xếp thành hai hồ sơ, nói ô nào còn trống, rồi hỏi bạn tối đa mười câu để bồi thêm.
4. AI làm một bản nộp đã che tên, số điện thoại, Email và giá, đọc soát lại, rồi gói sẵn tệp nộp bài.
5. Bạn đưa một tin khách đang chờ. AI viết hai câu trả lời để so, một câu chưa biết gì về công ty, một câu đọc hai hồ sơ. Bạn đọc, sửa rồi tự gửi.
6. Ở nhà, AI đọc bài giảng của buổi học (`bai-giang-chu-de-1-hai-ho-so.md`, bạn đọc cũng được), rồi lập bảng ba cột: tính năng, lợi ích, lợi ích của lợi ích, theo đúng việc kinh doanh của bạn.

## Bạn cần biết

- Khi bạn chọn AI đọc Zalo, AI chỉ mở đúng ba khách bạn nêu tên, chỉ đọc, không gửi tin nào. Mở hội thoại thì phía khách thấy chữ «đã xem». Phần chữ AI đọc được gửi tới Claude để xử lý, như mọi lần chat: khách nào từng nhắn số tài khoản hay số căn cước mà bạn không muốn gửi đi thì chọn khách khác.
- Khi dán chữ hay kéo tệp vào ô chat, bạn xoá trước số tài khoản, mã số thuế, số căn cước. Tên và số điện thoại của khách thì AI tự che lúc ghi vào hồ sơ.
- AI không chép số điện thoại hay Email của khách vào hồ sơ. Tệp gốc của bạn giữ nguyên chỗ cũ.
- Bản nộp bài là một bản chép đã che, che cả giá tiền. Hai hồ sơ trên máy bạn vẫn còn giá bán, để AI dùng khi trả lời khách.
- Phần chữ AI đọc được gửi tới Claude để xử lý, như mọi cuộc chat với AI.
- Ô trống không phải điểm trừ. Đó là danh sách việc đi hỏi khách.

## Đạt khi

- [ ] Hồ sơ doanh nghiệp có đủ chín ngăn, ngăn chưa có thì ghi «chưa có dữ liệu — cần bồi».
- [ ] Hồ sơ khách có đủ chín ô, và có lời khách nói thật.
- [ ] Bảng tự chấm có đủ mười dòng, mỗi dòng một con số.
- [ ] AI báo còn 0 chỗ có số điện thoại hay Email, và đã đọc soát lại tên người.

## Nộp bài

Học viên khoá nộp tệp `bo-nao-thu-hai_<tên bạn>.zip` và ảnh chụp bảng tự chấm ở https://nop-bai.aiboss.vn/nop/opc-bt/2. AI gói sẵn tệp và mở thư mục có tệp đó. Trang mở ra ghi «Bài tập 3» là đúng chỗ.

## Vướng thì hỏi

Nói với AI trong phiên đang làm: «Hỏi giúp tôi về Bài tập 3.» AI soạn câu hỏi, bỏ tên và số của khách, đưa bạn đọc rồi mới gửi vào mục hỏi đáp của lớp.
