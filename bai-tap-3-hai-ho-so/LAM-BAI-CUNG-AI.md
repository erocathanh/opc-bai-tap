# Bài tập 3: các bước dành cho AI

> «Người học» là người đang trò chuyện với AI. Họ là chủ doanh nghiệp, không biết lập trình. AI tự chạy lệnh; người học chỉ bấm Allow và trả lời câu hỏi. AI không bảo họ gõ lệnh, tạo tệp hay sửa tệp.
> AI làm lần lượt, không nhảy bước. Trước mỗi bước, AI nói một câu: sắp làm gì, vì sao, cần người học đưa gì. Xưng hô theo cách hai bên đang dùng.

## Kết quả phải có

Mọi thứ nằm trong một thư mục `bo-nao-thu-hai`. Phiên mở ở bộ khung thì đặt trong `CAC-DU-AN/DU-AN-01/DANG-LAM/`, chưa có thư mục này thì tạo; phiên khác thì đặt ngay trong thư mục đang mở.

**Đã có thư mục đó từ lần trước** thì xem đang dở ở bước nào (chưa có `nguon/the-khach.json` là dở ở Bước 3), rồi hỏi người học: A làm tiếp chỗ dở · B làm lại từ đầu. Chọn B thì tạo `bo-nao-thu-hai-02` (rồi `-03`…), không sửa, không ghi đè thư mục cũ. Chọn A thì chỉ ghi thêm vào `nguon/`, không thay điều người học đã sửa. Hồ sơ của lần cuối có chữ `[số tiền đã che]` nghĩa là giá bán đã mất trong bản đó: chạy lại từ `nguon/` ra một lần mới rồi mới dùng.

| Trong `bo-nao-thu-hai/` | Là gì |
|---|---|
| `nguon/ghi-chu-doanh-nghiep.md` | điều AI biết về doanh nghiệp |
| `nguon/the-khach.json` | lời khách, mỗi câu một thẻ |
| `lan-1/`, `lan-2/` | hai hồ sơ, trang tổng và bảng tự chấm của từng lần chạy |
| `nop-bai/` | bản chép của hai hồ sơ, đã che, chỉ để nộp |
| `bo-nao-thu-hai_<tên gọi tắt>.zip` | tệp nộp bài |
| `bang-ba-cot-chu-de-1.md` | bài giảng áp vào việc của người học, làm ở nhà (Bước 9) |

Tập bằng tin mẫu thì có thêm thư mục `bo-nao-mau`, đặt cạnh `bo-nao-thu-hai`: đó là hồ sơ của một xưởng nội thất giả định, không nộp.

## Bước 1. Vào đúng chỗ, cài skill

1. Nên làm ở phiên «Chỗ làm việc · Bài tập 2», mở tại `~/opc-business-harness`. Đang ở phiên khác mà máy đã có bộ khung thì nhờ người học bấm vào phiên đó rồi dán lại câu của bài. Máy chưa có bộ khung thì hỏi: A làm Bài tập 2 trước · B làm luôn ở thư mục đang mở. Máy Windows thì làm theo B, và nói thật là bài này mới thử trọn trên máy Mac. Dưới ô chat hiện «No folder» thì chưa có chỗ lưu. Nhờ người học bấm New session, bấm chỗ thư mục ngay dưới ô chat, chọn Open folder, bấm New Folder, đặt tên, bấm Create rồi bấm Open (máy Windows: New folder, rồi Select Folder), xong dán lại câu của bài.
2. Chép thư mục `skills/hai-ho-so-opc` của bài này vào `~/.claude/skills/hai-ho-so-opc`. Đã có thư mục cùng tên: nội dung giống nhau thì dùng luôn; khác nhau thì hỏi trước khi thay, và đổi tên bản cũ chứ không xoá.
3. Đọc `~/.claude/skills/hai-ho-so-opc/SKILL.md`. Dùng ngay trong phiên này được, không cần mở phiên mới.
4. Xem máy có Python chưa bằng **đúng một dòng dưới đây**. Đừng gọi `python3` thẳng: máy Mac chưa có thì bật một cửa sổ đòi tải thêm.
   ```bash
   P=$(command -v python3); if [ "$P" != /usr/bin/python3 ] || xcode-select -p >/dev/null 2>&1; then python3 --version; else echo "chưa có Python"; fi
   ```
   - Hiện số từ 3.9 trở lên là có. Máy Windows không hiện số thì thử thêm `py -3 --version`; hiện số thì dùng `py -3` thay cho `python3` ở các bước sau.
   - Chưa có thì không cài gì trong giờ học: AI tự viết, theo mục «Máy chưa có Python» ở cuối tệp. Người học vẫn nhận đủ các tệp như mọi người.

## Bước 2. Viết phần về doanh nghiệp

1. Lấy điều đã biết, theo thứ tự: cuộc trò chuyện này, sổ nhớ `CLAUDE-MASTER/BO-NHO.md`, rồi hai tệp của Bài tập 1 là `cong-ty-cua-toi/ho-so-kinh-doanh.md` và `cong-ty-cua-toi/ban-do-cong-ty.md`. Không thấy hai tệp này thì hỏi người học thư mục đã làm Bài tập 1.
2. Ghi `nguon/ghi-chu-doanh-nghiep.md`: chín đoạn cho chín ngăn, mỗi đoạn mở bằng tên ngăn (Công ty, Thương hiệu, Sản phẩm, Giá trị chào bán, Tiếp thị, Bán hàng, Phục vụ, Con người, Quy tắc kinh doanh), cách nhau một dòng trống. Ngăn nào chưa biết thì bỏ hẳn đoạn đó, không viết «chưa có», không tự nghĩ ra.
3. Đưa người học đọc, hỏi chỗ nào sai. Tên tệp phải có chữ `doanh-nghiep`, vì skill dựa vào đó để biết đây là hồ sơ về mình.

## Bước 3. Lấy lời khách

1. Hỏi người học lấy lời khách ở đâu, đưa đủ bốn cách, không tự bỏ cách nào:
   - A. AI tự đọc Zalo ngay trong app Claude, người học chỉ nêu tên ba khách. Làm theo mục «Đọc thẳng từ Zalo» ngay dưới. Chưa đăng nhập Zalo hay chưa đồng bộ thì vẫn mời A: AI mở Zalo, người học quét mã rồi bấm «Đồng bộ»
   - B. Khách nhắn ở chỗ khác, hoặc có sẵn tệp: tin nhắn Trang, Email, phiếu khảo sát. Người học dán chữ vào ô chat, mỗi lần một khách, hoặc kéo tệp vào, hoặc nói tệp nằm ở đâu. Trước khi dán thì xoá số tài khoản, mã số thuế, số căn cước
   - C. Tường 9 ô và tin Zalo đã lưu từ Bài tập 1 của khoá này, trong thư mục `du-lieu-rieng/`. Nhiều chữ, đọc và soát lâu: người học đang ngồi trong lớp thì hẹn tối làm
   - D. Chưa có tin khách: tập bằng tin mẫu của một xưởng nội thất giả định, làm theo mục «Đang tập bằng tin mẫu» ngay dưới
   Lời khách nằm ở Google Drive, Gmail hay phần mềm khác thì nối trước, theo `noi-kho-du-lieu/LAM-BAI-CUNG-AI.md` của gói bài tập, rồi quay lại chọn B.
   Khách nhắn Zalo thì đề xuất A; không nhờ người học chụp màn hình hay chép tay. Chưa có khách nào thì cũng chọn D để tập, rồi dặn người học: trong tuần hỏi ba người thuộc nhóm muốn bán, chép đúng lời họ, xong làm lại từ Bước 3.
2. Xin phép trước khi mở tệp nào ngoài thư mục đang mở. Chỉ đọc, không sửa, không dời tệp gốc.
3. Ghi `nguon/the-khach.json` đúng khuôn này, mỗi câu khách nói là một thẻ:
   ```json
   {"the": [{"o": "03-PAINS", "chu": "lời khách, giữ nguyên chữ", "nguyen_van": "true"}]}
   ```
   - Mã `o` là một trong chín mã: `01-WHO` khách là ai · `02-JOBS` đang cố làm gì · `03-PAINS` khó chịu gì · `04-GAINS` muốn đạt gì · `05-TRIGGERS` lúc đi tìm · `06-OBJECTIONS` vì sao chưa mua · `07-LANGUAGE` từ họ dùng · `08-BUYING-JOURNEY` chặng mua · `09-VOICE-OF-CUSTOMER` câu vàng.
   - Chỉ lấy lời của khách, bỏ tin của chính người học. Một câu chỉ vào một ô. Không chắc thì chọn ô gần nhất rồi nói cho người học biết.
   - Điều AI tự rút ra, không phải lời khách, thì để `"nguyen_van": "false"`.
4. **Che ngay lúc ghi.** Số điện thoại, Email, địa chỉ, số tài khoản, mã số thuế, số căn cước thay bằng `[đã che]`. Tên khách thay bằng «Khách A», «Khách B». Rào của bộ khung chặn lệnh ghi có số điện thoại hay Email, nên quên che thì lệnh không chạy.

### Đọc thẳng từ Zalo (chọn A)

Lượt này chỉ đọc. Không gõ vào ô soạn tin, chỉ gõ tên vào ô tìm kiếm để mở đúng khách. Không gửi, không thả cảm xúc, không lưu hội thoại ra tệp, không đặt lịch. Skill Zalo có phần tự gửi, lưu tin và đọc 300 tin: ở bài này bỏ qua hết, chỗ nào nói khác mục này thì theo mục này.

1. Dùng skill `tim-9-o-khach-hang`. Máy chưa có thì chép thư mục `tim-9-o-khach-hang/skills/tim-9-o-khach-hang` trong kho hay gói bài tập này vào `~/.claude/skills/`, đúng cách chép ở Bước 1. Đọc mục 0, mục 2 và ba ý đầu của mục 3 trong `SKILL.md`; các mục khác không dùng ở bài này.
2. Người học vừa chọn A là chạy `date` ghi giờ, rồi mở Zalo ngay theo mục 2 của skill, không hỏi thêm câu nào trước. Người học đã làm bài đăng nhập Zalo của lớp CLAUDE MASTER thì thường vào được luôn; Zalo hiện mã QR thì người học tự quét. Bài đó không bấm «Đồng bộ», nên vẫn nhờ người học bấm rồi xác nhận trên điện thoại.
3. Zalo đã mở rồi thì nói gọn trong một tin:
   - phải bấm gì: quét mã nếu Zalo hỏi, bấm «Đồng bộ», xác nhận trên điện thoại;
   - trong lúc chờ thì gõ tên ba khách, đúng như hiện trong Zalo;
   - mở hội thoại thì phía khách thấy «đã xem», và phần chữ AI đọc được gửi tới Claude để xử lý: khách nào từng nhắn số tài khoản hay giấy tờ mà không muốn gửi đi thì chọn khách khác;
   - năm phút mà chưa xong thì nhắn «chưa xong», AI chuyển sang tin mẫu.
4. Người học nhắn «chưa xong» (chưa đủ năm phút cũng tính), hay nhắn lại mà đã quá năm phút từ lúc mở Zalo vẫn chưa vào hoặc chưa đồng bộ xong: không bắt chờ thêm. Đề xuất D trước, tập bằng tin mẫu, lúc khác làm lại A; khách có nhắn ở chỗ khác thì B cũng được. Phiên này không có trình duyệt thì nói ngay và mời chọn lại, không chờ.
5. Đồng bộ xong thì mở từng khách bằng `openSure`, chạy `loadOlder()` một lần, rồi `messages(60)`: chỉ lấy 60 tin gần nhất mỗi khách. Chỉ mở ba người đó, không gom danh sách hội thoại.
6. Xong cả ba thì mở lại «My Documents», trả khung về cỡ cũ bằng `resize_window` với `preset: desktop`, rồi ghi thẻ theo mục 3 và mục 4 ở trên.

### Đang tập bằng tin mẫu (chọn D)

Có hai thư mục đi cạnh nhau, không trộn vào nhau:

- `bo-nao-thu-hai/` là của người học. Phần doanh nghiệp vừa sửa ở Bước 2 giữ nguyên, không chép gì của mẫu vào đây.
- `bo-nao-mau/` là của xưởng mẫu. Lấy trong `references/du-lieu-mau/tap-xep-tin/` của skill: chép `ghi-chu-doanh-nghiep.md` vào `bo-nao-mau/nguon/`. Tệp `tin-khach-mau.md` thì không chép: đưa người học đọc vài dòng, rồi xếp và che từng câu theo mục 3 và 4 ở trên như tin thật, ghi vào `bo-nao-mau/nguon/the-khach.json`. Cho người học xem ba bốn câu, câu nào vào ô nào và vì sao. Nói rõ đây là dữ liệu mẫu.

Các bước sau đổi như thế này: Bước 4 làm cho cả hai thư mục. Bước 5 hỏi về công ty thật của người học. Bỏ Bước 6 và Bước 7, vì hồ sơ mẫu không nộp. Bước 8 viết hai câu trả lời từ `bo-nao-mau/`.

## Bước 4. Chạy lần một

```bash
python3 ~/.claude/skills/hai-ho-so-opc/references/script-chay.py --tu-thu
python3 ~/.claude/skills/hai-ho-so-opc/references/script-chay.py <bo-nao-thu-hai>/nguon <bo-nao-thu-hai>/lan-1
```

Lệnh thứ nhất phải ra dòng cuối `TỰ THỬ ĐẠT`. Chạy xong, mở `lan-1/ho-so-doanh-nghiep.md` đọc lướt chín ngăn: đoạn nào nằm sai ngăn thì sửa ở `nguon/`, không sửa trong `lan-1`. Dòng nào chỉ nói là chưa có, chờ hay để sau thì xoá dòng đó trong `nguon/`. Máy in dòng `ĐOÁN` hay `CHƯA DÙNG ĐƯỢC` thì xử lý trước: ghi tên ngăn cho đoạn máy phải đoán, chép lại tệp máy không đọc được. Cuối hồ sơ khách có mục «Chưa xếp được vào ô nào» thì xếp nốt vào `the-khach.json`.

Đọc kết quả rồi nói với người học bằng lời thường, ngắn gọn: có bao nhiêu câu khách nói, ô nào dày nhất, ô và ngăn nào còn trống, ô nào mỏng (dưới ba câu). Máy in ra những dòng nó coi là chỗ trống; dòng nào thật ra là câu trả lời thì viết rõ hơn trong `nguon/`, lần chạy sau sẽ tính. Bốn lỗi dữ liệu trong trang tổng thì giải nghĩa: chưa có, nằm rải rác, chưa xếp được, lấy chưa đủ. Nói bảng tự chấm là mười điều kiểm, không phải mười ô. Nói luôn: ô trống không phải điểm trừ, đó là việc đi hỏi khách. Đang tập bằng tin mẫu thì nói về hồ sơ doanh nghiệp thật trước (mấy ngăn đã có, ngăn nào trống), rồi mở hồ sơ khách mẫu cho người học thấy chín ô trông ra sao.

## Bước 5. Bồi thêm

1. Hỏi tối đa mười câu, mỗi lần một câu, kèm lựa chọn A, B, C và D là «khác». Hỏi ngăn trống của hồ sơ doanh nghiệp trước, rồi tới ô khách mà người học biết câu trả lời. Đang tập bằng tin mẫu thì chỉ hỏi ngăn trống của công ty thật; ô khách để tới lúc có tin khách.
2. Câu trả lời ghi thêm vào hai tệp trong `nguon/`, theo đúng khuôn ở Bước 2 và Bước 3. Điều người học kể về khách không phải lời khách, nên để `"nguyen_van": "false"`.
3. Chạy lại, kết quả ra `lan-2`. Cho người học thấy đã thêm được gì so với lần một. Người học muốn dừng sớm thì dùng luôn lần một.
4. Mỗi lần chạy là một thư mục mới: `lan-3`, `lan-4`… Thư mục đã có hồ sơ thì máy dừng, không ghi đè. Chạy lại sau Bước 6 thì làm lại bản nộp từ lần chạy mới.

## Bước 6. Làm bản nộp đã che

Hai hồ sơ của lần cuối là bản dùng hằng ngày: giữ nguyên, kể cả giá bán. Lệnh che thay cả số tiền, nên chỉ che trên một bản chép. Làm đúng thứ tự:

```bash
mkdir <bo-nao-thu-hai>/nop-bai
cp <thư mục lần cuối>/ho-so-doanh-nghiep.md <thư mục lần cuối>/ho-so-khach-hang.md <bo-nao-thu-hai>/nop-bai/
python3 ~/.claude/skills/hai-ho-so-opc/references/che-pii.py --tu-thu
python3 ~/.claude/skills/hai-ho-so-opc/references/che-pii.py <bo-nao-thu-hai>/nop-bai
python3 ~/.claude/skills/hai-ho-so-opc/references/che-pii.py --do <bo-nao-thu-hai>/nop-bai
```

Đã có `nop-bai/` từ lần trước thì dùng `nop-bai-02`. Lệnh `--tu-thu` phải báo thước còn chạy đúng, lệnh `--do` phải ra 0. Số 0 chưa đủ: máy không nhận ra mọi tên người và mọi kiểu viết. Lệnh che chỉ bắt được số tiền viết như `350.000đ`; kiểu «6 triệu», «180k», «2 triệu rưỡi», «1,2tr» thì AI tự tìm và thay bằng `[số tiền đã che]`. AI đọc lại trọn hai bản chép, tìm tên người, địa chỉ, biển số, chi tiết đọc lên là đoán ra khách nào, rồi che nốt. Tên hay số của khách còn sót trong `nguon/` và trong bản dùng hằng ngày thì che luôn ở đó; giá bán thì để nguyên. Báo người học đã che những gì, và nói một câu: bản trên máy vẫn còn giá bán để AI dùng khi trả lời khách.

## Bước 7. Tệp nộp bài

1. Người học chưa tự nói tên gọi tắt thì hỏi rồi mới đặt tên tệp; không lấy tên tác giả kho hay tên máy. Nén hai tệp trong `nop-bai/` thành `bo-nao-thu-hai/bo-nao-thu-hai_<tên gọi tắt>.zip`, tên không dấu, ví dụ `bo-nao-thu-hai_Hoa.zip`. Đã có tệp cùng tên thì giữ nguyên tệp cũ, ghi tệp mới vào thư mục `nop-lan-02` cạnh đó.
2. In trọn bảng tự chấm trong ô chat để người học chụp màn hình.
3. In đường dẫn đầy đủ của tệp .zip, rồi mở thư mục có tệp đó: máy Mac chạy `open -R "<đường dẫn tệp>"`, máy Windows chạy `explorer /select,"<đường dẫn tệp>"`.
4. Học viên khoá nộp tệp .zip và ảnh bảng tự chấm ở https://nop-bai.aiboss.vn/nop/opc-bt/2 (trang mở ra ghi «Bài tập 3»). AI không tự gửi gì lên mạng.

## Bước 8. Dùng thử, rồi ghi chỗ để lần sau AI tự tra

1. Xin người học một tin khách đang chờ trả lời, nhất là tin khách còn ngại hay còn so sánh. Người học đã chọn A ở Bước 3 mà trong ba khách có người đang chờ thì nêu sẵn tin đó, hỏi có dùng không, khỏi xin dán. Đang tập bằng tin mẫu thì dùng tin ở cuối tệp `tin-khach-mau.md`, và đọc hai hồ sơ trong `bo-nao-mau/`. Viết hai câu trả lời để so:
   - Câu một viết như người mới vào làm, chưa biết gì về công ty.
   - Câu hai đọc hai hồ sơ rồi mới viết. Dưới câu hai chỉ rõ ý nào lấy từ ngăn hay ô nào, và hồ sơ còn thiếu gì.
   - Chuyện của khách khác chỉ để hiểu, không gán cho khách này. Hồ sơ không có thì không hứa giá, ngày giao hay kết quả.
   - Không gửi cho khách. Người học đọc, sửa, rồi tự gửi.
2. Hỏi người học: «Em ghi một dòng vào sổ nhớ để phiên nào em cũng biết chỗ hai hồ sơ nhé?» Nói sổ nhớ là một tệp trong chỗ làm việc mà AI đọc ở đầu mỗi phiên, và cho xem nguyên dòng sẽ ghi. Đồng ý thì thêm vào mục «Về tôi» của `CLAUDE-MASTER/BO-NHO.md` một dòng chỉ thư mục `bo-nao-thu-hai/`, kèm câu: «bản dùng hằng ngày là hai hồ sơ trong thư mục `lan-` có số lớn nhất, không lấy trong `nop-bai/`». Ghi như vậy thì lần sau chạy thêm, dòng đó vẫn đúng. Sổ đã có dòng cũ chỉ vào một lần chạy cụ thể thì sửa đúng dòng đó. Giữ nguyên các dòng khác. Bộ khung chưa có tệp này thì tạo, chỉ gồm tiêu đề, mục «Về tôi» và dòng đó, không chép các ô `[...]` của bản mẫu. Không dùng bộ khung thì ghi vào `CLAUDE.md` của thư mục đang mở. Đang tập bằng tin mẫu thì vẫn ghi dòng này, và không ghi gì về `bo-nao-mau/`.
3. Hỏi: A nộp bài này trước · B xem bài giảng áp vào việc của mình (Bước 9, nên làm ở nhà) · C làm tiếp Bài tập 4 · D nghỉ. Đang tập bằng tin mẫu thì A đổi thành: làm tiếp với khách thật, quay lại Bước 3. Chọn C thì đọc `bai-tap-4-phong-marketing/LAM-BAI-CUNG-AI.md` trong kho hay gói bài tập, làm ngay trong phiên này.

## Bước 9. Bảng ba cột, làm ở nhà

Làm khi người học chọn B ở cuối Bước 8, hay nói muốn xem bài giảng áp vào việc của mình. Người học nói đang ngồi trong lớp thì hẹn tối làm.

1. Đọc trọn `bai-giang-chu-de-1-hai-ho-so.md` trong thư mục này, từ đầu tới cuối.
2. Chọn 7 tới 10 tính năng trong mục «Danh sách tính năng» cuối bài giảng, hợp với việc kinh doanh của người học nhất. Dòng cần nhất để trên cùng. Lập bảng ba cột Tính năng · Lợi ích · Lợi ích của lợi ích, viết và soát từng dòng đúng như Bước 4 của `bai-tap-1-ban-do-cong-ty/LAM-BAI-CUNG-AI.md`; chỉ lấy cách viết và cách soát ở đó, nguồn chi tiết và chỗ lưu theo mục 3 và mục 4 dưới đây.
3. Chi tiết trong bảng lấy từ hai hồ sơ của lần chạy cuối. Xưởng nội thất và phòng khám trong bài giảng là ví dụ, không phải việc của người học. Người học mới tập bằng tin mẫu thì chỉ lấy hồ sơ doanh nghiệp thật; dòng nào cần lời khách thì ghi «cần hỏi khách».
4. Đưa bảng ngay trong ô chat, lưu vào `bo-nao-thu-hai/bang-ba-cot-chu-de-1.md`. Hỏi: «Dòng nào anh chị muốn có trước nhất?», kèm ba lựa chọn AI đề xuất và D là «khác».
5. Người học chọn xong thì AI đề xuất một việc nhỏ làm trong tuần này cho dòng đó: AI làm phần nào, người học làm phần nào. Hỏi: A làm luôn · B để sau. Việc nào gửi ra ngoài thì người học đọc, duyệt rồi tự gửi.

## Máy chưa có Python

AI làm thay phần việc của hai tệp `.py`; các bước khác giữ nguyên.

1. **Bốn tệp của mỗi lần chạy (thay lệnh ở Bước 4).** Đọc bốn tệp trong `references/ket-qua-mau/` của skill để lấy đúng khuôn, rồi viết bốn tệp cùng tên vào `lan-1/`:
   - Hồ sơ doanh nghiệp đủ chín ngăn, hồ sơ khách đủ chín ô, đúng thứ tự như mẫu. Dòng «Máy dựng từ các tệp…» đổi thành «AI viết từ các tệp trong thư mục nguồn.»
   - Mỗi thẻ trong `the-khach.json` nằm đúng một ô, theo mã `o`, giữ nguyên chữ. Không thêm câu nào không có trong `nguon/`.
   - Ngăn, ô chưa có gì thì ghi `_chưa có dữ liệu — cần bồi_`. Ô có một hoặc hai thẻ thì thêm dòng `_ô mỏng (N thẻ) — cần bồi thêm_`.
2. **Bảng tự chấm làm sau cùng.** Mở lại các tệp vừa ghi và tệp trong `nguon/`, đếm từng dòng, không lấy số từ trí nhớ. So từng thẻ trong `nguon/` với hồ sơ: thẻ nào thiếu thì thêm vào rồi đếm lại. Đủ mười dòng như mẫu, mỗi dòng một con số. Cuối bảng ghi «AI tự đếm, máy chưa có Python.»
3. **Bản nộp (thay lệnh che ở Bước 6).** Chép hai hồ sơ vào `nop-bai/`, sửa thẳng trên bản chép: số điện thoại, Email, số tài khoản, mã số thuế, số căn cước, địa chỉ thành `[đã che]`, mọi số tiền thành `[số tiền đã che]`, tên khách thành «Khách A», «Khách B». Xong thì tìm lại trong `nop-bai/`: dãy từ tám chữ số trở lên (kể cả viết cách hay có dấu chấm), dấu `@`, và số đứng trước `đ`, `k`, `tr`, `nghìn`, `ngàn`, `triệu`, `tỷ`. Phải ra 0, rồi mới đọc soát bằng mắt.
4. **Tệp .zip (Bước 7).** Máy Mac: `zip -j "<tệp .zip>" "<nop-bai>"/*.md`. Máy Windows: `powershell -NoProfile -Command "Compress-Archive -Path '<nop-bai>\*.md' -DestinationPath '<tệp .zip>'"`.
