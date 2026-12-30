# Bài giảng Chủ đề 1: Hai hồ sơ giúp AI hết trả lời chung chung

> Khoá One Person Company, Eroca Thanh dạy ngày 30/12/2026. Bản chữ này để AI của bạn đọc trước khi cùng bạn làm Bài tập 3. Bạn tự đọc cũng được.
> Xưởng nội thất, phòng khám và khách nhắn tin trong bài là ví dụ dựng ra để minh hoạ. Chỗ nào là chuyện thật của Thanh thì có ghi rõ.

**Ý chính của buổi:** AI trả lời chung chung vì chưa được đọc gì về công ty bạn và khách của bạn. Ghi hai điều đó thành hai hồ sơ, AI đọc trước rồi mới viết.

## 1. Vì sao AI trả lời chung chung

### WHAT: bài viết công ty nào dùng cũng được

Mười giờ tối, bạn gõ cho AI: «Tôi có xưởng nội thất, viết cho tôi bài bán hàng.» Nửa phút sau có bài, chữ trôi chảy. Thử xoá tên công ty mình, gõ tên công ty khác vào: bài vẫn đúng. Vậy trong bài chưa có gì là của riêng bạn, và bạn phải ngồi sửa gần hết.

### WHY: dữ liệu về bạn đang kẹt ở bốn chỗ

Thường là một trong bốn chỗ này:

| Chữ | Đang ở đâu | Ví dụ |
|---|---|---|
| A. Chưa có | còn nằm trong đầu bạn | giá nào bớt được, lời nào không được hứa |
| B. Rải rác | mỗi nơi một ít | khách than trong Zalo, xin bảo hành trong Email, bảng giá ở máy nhân viên |
| C. Chưa xếp | gom về rồi, chưa biết thuộc mục nào | cái tủ bỏ chung mọi giấy tờ |
| D. Chưa đủ | mới có một hai câu của khách | chưa biết là chuyện của một người hay nhiều người |

### HOW: nối AI với kho dữ liệu trước

Dữ liệu nằm trong Google Drive, Gmail hay phần mềm khác thì AI chưa đọc được, phải nối trước. Xem bài «1.7. Nối Claude với kho dữ liệu của bạn qua MCP», 3 phút 14 giây, khoá CLAUDE MASTER: https://hoc.aiboss.vn/bai/7. Xem đi xem lại để biết cách nối. Không muốn xem thì bảo AI nối giúp, theo `noi-kho-du-lieu/DOC-TRUOC.md` ở gốc gói bài tập.

### HOW: chọn đích trước, rồi xây từ tầng dữ liệu

Chọn đích ở tầng trên cùng trước để biết đi đâu, rồi xây từ tầng dưới cùng là dữ liệu để đi tới. Hai hồ sơ là hai quyển đầu tiên của tầng dữ liệu: một quyển biết mình, một quyển biết khách.

### VÍ DỤ: hai người mới vào làm

Hai người cùng giỏi, cùng vào làm sáng thứ Hai. Người thứ nhất ngồi bàn trống, chỉ nghe: «Viết bài bán hàng đi». Người thứ hai có sổ bàn giao và hồ sơ khách trên bàn. Hết tuần đầu, người thứ hai làm đúng ý hơn. AI cũng vậy: nó không thiếu thông minh, nó thiếu bối cảnh. Việc nạp đủ thông tin cho AI gọi là kỹ thuật bối cảnh (context engineering).

### VÍ DỤ thử thật: một câu lệnh, hai lần viết

Ngày 24/12/2026, cùng một AI nhận cùng một câu lệnh hai lần: viết ba câu mời khách khảo sát, cho một xưởng nội thất mẫu.

- **Chưa có hồ sơ:** «Nhà mới nhận chìa khóa mà anh chị vẫn chưa biết nên bắt đầu làm nội thất từ đâu?»
- **Đọc hai hồ sơ trước:** «Bạn sợ bản vẽ thì đẹp mà lúc làm lại đội giá, hay sửa tới sửa lui vẫn lệch ý?»

Câu đầu xưởng nào cũng nói được. Câu sau nói trúng điều khách đang ngại. Khác nhau ở hồ sơ, không ở câu lệnh.

## 2. Hồ sơ doanh nghiệp: sổ bàn giao cho AI

### WHAT: quyển sổ cho một người mới làm rất nhanh tay

- Chín ngăn, mỗi ngăn vài câu là dùng được. Viết bằng lời thường, như dặn người mới.
- Ngăn chưa có thì ghi «cần bồi», không đoán. AI đọc rồi sẽ tin, và nói lại với khách y như thật.
- Đây không phải thư mục chứa tài liệu. Hợp đồng, bảng giá cứ nằm chỗ cũ; hồ sơ là phần đã chắt ra.

### WHY: vì sao phải ghi ra tệp

Nó KHÔNG nhớ hết 100% những gì ở ô chat trước. Nó quên phần nào đó, tuỳ mô hình. Phần bạn cũng vậy: hôm qua kể một kiểu, hôm nay vội kể một kiểu. Ghi thành tệp trong một thư mục thì phiên nào mở ở đó cũng đọc đúng một bản.

### HOW: chín ngăn, ba câu hỏi về mình

| Câu hỏi | Ngăn |
|---|---|
| Mình là ai | Công ty · Thương hiệu · Con người |
| Mình bán gì | Sản phẩm · Giá trị chào bán |
| Mình làm ra sao | Tiếp thị · Bán hàng · Phục vụ · Quy tắc kinh doanh |

Sản phẩm là thứ khách nhận về; Giá trị chào bán là lý do khách chọn bạn mà không chọn bên khác. Như xưởng in: in bảng hiệu là sản phẩm, cho xem mẫu màu trước khi in là giá trị chào bán.

Chưa biết bắt đầu từ đâu thì điền hai ngăn trước: Sản phẩm và Quy tắc kinh doanh.

### VÍ DỤ: xưởng nội thất bốn người

| Ngăn | Ghi vậy là đủ |
|---|---|
| Công ty | Thiết kế, thi công nội thất, bốn người |
| Sản phẩm | Căn hộ, văn phòng từ 60 tới 150 m² |
| Giá trị chào bán | Dự toán rõ ngay, sửa trong hai vòng |
| Quy tắc kinh doanh | Không báo giá khi chưa xem mặt bằng |

Ghi «phục vụ tận tâm» thì AI không biết phải làm gì. Ghi «khách nhắn trong giờ làm, trả lời trong 30 phút» thì nó làm theo được.

### VÍ DỤ: ngăn Quy tắc giữ cho AI không hứa hộ bạn

- Nội thất: không báo giá khi chưa xem mặt bằng.
- Kế toán: không nói số thuế khi chưa xem sổ.
- Thực phẩm: không nói công dụng ngoài nhãn đã công bố.
- Tư vấn: không hứa doanh thu với khách.

Tin do AI soạn, người nào bấm gửi thì chủ vẫn chịu trách nhiệm.

### VÍ DỤ của Thanh: giọng viết cũng nằm trong hồ sơ

Chuyện thật: ngăn Thương hiệu có một hồ sơ giọng viết, rút từ bản ghi lời Thanh nói khi dạy. Trong đó có cách xưng hô, chữ dùng, chữ không dùng. AI đọc trước khi viết, Thanh đọc lại, sửa rồi mới đăng. Nguồn giọng của bạn có sẵn trong những tin bạn trả lời khách hay nhất.

## 3. Hồ sơ khách hàng: đọc trước, kê đơn sau

### WHAT: giống quyển bệnh án

Bác sĩ đọc bệnh án rồi mới kê đơn. Bán hàng cũng vậy: đọc hồ sơ khách, biết họ ngại gì, cần gì, rồi mới chào hàng. Hồ sơ khách ghi điều khách nói, không ghi điều mình muốn bán.

### WHY: vì sao phải đúng lời khách

| Mình đoán | Khách nói | Biết ngay phải làm gì |
|---|---|---|
| Khách làm nội thất thích đẹp, giá hợp lý | «đẹp trên hình mà làm ra đội giá» | Đưa bảng dự toán ra trước |
| Khách thuê kế toán cần sổ sách gọn gàng (ví dụ giả sử) | Tới cuối quý mới biết phải đóng bao nhiêu thuế | Báo số thuế tạm tính sớm hơn |

Quy tắc bạch kim: khách muốn gì thì đáp ứng cái đó, không theo cái mình thích.

### HOW: chín ô, bốn câu hỏi về khách

| Câu hỏi | Ô | Ví dụ: một chủ phòng khám nha khoa sắp mở cơ sở hai |
|---|---|---|
| Khách là ai | khách là ai · đang cố làm gì | chủ phòng khám, cố mở cơ sở hai cho sớm |
| Trong lòng có gì | khó chịu gì · muốn đạt gì | đội cũ bàn giao trễ ba tuần; muốn biết từng tuần làm tới đâu |
| Mua chưa | lúc đi tìm · vì sao chưa mua · chặng mua | vừa nhận mặt bằng; muốn xem hai công trình đã làm rồi mới đặt cọc |
| Nói sao | từ họ dùng · câu vàng | «chạy ra công trình canh từng ngày mệt quá» |

Câu vàng là câu khách nói trúng tới mức chép nguyên vào bài được. Bài tập 1 xếp chín ô cho từng khách; bài này gộp nhiều khách vào một hồ sơ, để thấy điều nào nhiều người cùng nói.

### VÍ DỤ: tập xếp ba câu

- «Tiền thuê chạy rồi nên cần làm sớm» vào ô Lúc đi tìm: vì sao hôm nay họ mới nhắn.
- «Lần trước sửa đi sửa lại năm vòng vẫn lệch ý» vào ô Khó chịu gì: chuyện từng làm họ mệt.
- «Bên kia báo rẻ hơn mà không ghi rõ từng món nên mình đang phân vân» vào ô Vì sao chưa mua: điều giữ họ lại.

Một câu vào một ô. Câu nghe vào hai ô đều được thì AI chọn ô gần nhất rồi nói ra cho bạn soát.

### VÍ DỤ của Thanh: tường khách thật

Đếm ngày 23/12/2026: 254 thẻ, của 141 người nhắn hỏi Thanh qua Zalo. Mỗi thẻ là một ý khách nói, tin dài có khi thành hai ba thẻ.

| Ô | Số thẻ |
|---|---|
| Khó chịu gì | 74 |
| Đang cố làm gì | 58 |
| Muốn đạt gì | 36 |
| Vì sao chưa mua | 25 |
| Chặng mua | 24 |
| Câu vàng | 15 |
| Lúc đi tìm | 11 |
| Từ họ dùng | 8 |
| Khách là ai | 3 |

Buổi học này bắt đầu từ ô dày nhất. Ô mỏng nhất cho biết phải hỏi thêm điều gì. Muốn biết khách cần gì thì đếm lời họ nói, khỏi ngồi đoán.

### VÍ DỤ: mỗi câu hay đến từ một ô trong hồ sơ

Lần ngược bài AI viết cho xưởng nội thất ở mục 1:

- Nỗi ngại «đội giá» lấy từ ô Vì sao chưa mua.
- Chữ «sửa tới sửa lui» lấy từ ô Câu vàng.
- «Bảng dự toán chi tiết» lấy từ ngăn Giá trị chào bán.
- «Từ 60 đến 150 m²» lấy từ ngăn Sản phẩm.

Muốn AI viết trúng hơn thì bồi hồ sơ; câu lệnh vẫn ngắn như cũ.

## 4. Làm Bài tập 3

### WHAT: năm bước

Các bước chi tiết cho AI nằm ở `LAM-BAI-CUNG-AI.md` cùng thư mục. Tóm lại:

1. Dán câu lệnh của bài vào phiên «Chỗ làm việc · Bài tập 2». Chưa có phiên thì làm bốn bước: ở thẻ Code của app Claude, bấm New session; bấm chỗ thư mục ngay dưới ô chat, chọn Open folder; cửa sổ hiện ra thì bấm New Folder, đặt tên, bấm Create, rồi bấm Open; thấy tên thư mục dưới ô chat thì dán câu.
2. Đọc và sửa phần doanh nghiệp AI viết sẵn.
3. Đưa lời khách theo bốn cách. Cách A: AI tự đọc Zalo của ba khách bạn nêu tên; bạn bấm «Đồng bộ» và xác nhận trên điện thoại. AI chỉ đọc, không gửi tin nào, phía khách thấy chữ «đã xem». Cách B: tin từ Trang Facebook, Email hay tệp phiếu khảo sát thì dán chữ vào ô chat, mỗi lần một khách, hoặc kéo tệp vào. Trước khi dán, bạn xoá số tài khoản, mã số thuế, số căn cước. Cách C: dùng tin Zalo đã lưu ở Bài tập 1 của khoá này, làm ở nhà. Cách D: tập bằng tin mẫu của ba khách trong thư mục riêng.
4. Trả lời tối đa mười câu AI hỏi thêm, mỗi lần một câu.
5. Nhận hai hồ sơ trong thư mục `bo-nao-thu-hai`.

### WHY: ô trống là câu cần hỏi khách

Ô trống không phải điểm trừ. Đó là câu bạn chưa từng hỏi khách; tuần này hỏi đúng những câu đó. Bảng tự chấm là mười điều AI tự kiểm, không phải mười ô. Đạt chín trên mười là bình thường: dòng hay chưa đạt đòi năm ô, mỗi ô ba câu khách nói, tức ít nhất mười lăm câu.

### HOW: ba dấu cho biết đang làm đúng, và che trước khi gửi

- Dưới ô chat có tên thư mục, không phải «No folder». `bo-nao-thu-hai` là thư mục con nằm bên trong, chứa hai hồ sơ.
- AI nói rõ có bao nhiêu câu khách, ô nào trống.
- Bảng tự chấm đủ mười dòng, mỗi dòng một con số.

Trước khi nộp, AI chép ra một bản riêng, che số điện thoại, Email và số tiền, đổi tên khách thành Khách A, Khách B. Bạn đọc lại một lượt bằng mắt, vì tên người và số tiền viết bằng chữ («sáu triệu») vẫn có lúc sót. Bản dùng hằng ngày giữ nguyên giá bán.

### VÍ DỤ: một tin khách, hai câu trả lời

Đưa một tin khách còn ngại hay còn so sánh. AI viết hai câu trả lời: câu một như người mới vào làm, câu hai sau khi đọc hai hồ sơ, kèm chỗ lấy từng ý. Bạn sửa rồi tự gửi khách. Hai câu gần giống nhau thì xem ô nào còn thiếu.

Thử ngày 24/12/2026 với xưởng nội thất mẫu: câu một viết «…cam kết giá hợp lý, không phát sinh…», tức là hứa liều. Câu hai viết «…có bảng dự toán chi tiết ngay từ đầu…», đúng điều công ty có ghi trong hồ sơ.

Tập bằng tin mẫu thì nói: «Thử hai câu trả lời với tin mẫu nhé.»

Xong hai câu, AI xin ghi một dòng vào sổ nhớ. Sổ nhớ là một tệp trong chỗ làm việc của bạn, phiên nào AI cũng đọc trước; dòng đó chỉ ghi hai hồ sơ nằm ở đâu.

## 5. Giữ hồ sơ sống

### WHAT: đúng, đủ, đều

- **Đúng:** lời thật của khách. Điều tự suy ra thì ghi rõ là tự suy.
- **Đủ:** đủ các góc, về khách và về sản phẩm, cả lời khen lẫn lời chê.
- **Đều:** thêm lời mới, bỏ cái đã lỗi thời. Phần bỏ hay bị quên.

### WHY: một bộ hồ sơ, cả đội AI cùng đọc

Cả đội ở đây là mấy phiên chat, mỗi phiên lo một việc; mới có một phiên cũng dùng được. AI lo bán hàng lấy quy tắc giá và lý do khách ngại. AI lo chăm khách lấy cách phục vụ và điều khách từng khó chịu. AI lo viết bài lấy giọng công ty và câu vàng. Ghi một lần, việc nào cũng dùng; Bài tập 4 mở lại hai hồ sơ này.

### HOW: AI lưu tin Zalo hai lần mỗi ngày

Việc này dùng skill `tim-9-o-khach-hang` cài ở Bài tập 1. Máy chưa có skill đó thì cài từ thư mục cùng tên trong kho rồi mới đặt lịch.

Nói «mở Zalo giúp tôi», AI mở ngay trong app Claude. Tự quét mã QR, bấm «Đồng bộ», bấm đồng ý trên điện thoại, rồi nói: «đặt lịch lưu tin Zalo», kèm tên khách. AI chỉ lưu tin của người bạn nêu tên, lúc 11 giờ sáng và 1 giờ sáng, đủ chín ô thì tự tắt lịch. Máy phải bật, app Claude đang mở, và đừng xoá phiên đã đặt lịch. Lỡ tắt máy đúng giờ thì hôm sau vào lại phiên đó, nói «bật lịch lưu tin», AI lưu bù. Lịch tự hết sau ba mươi ngày; cần nữa thì nói lại câu trên. Tệp nằm trên máy bạn; phần chữ AI đọc được gửi tới Claude để xử lý, như mọi lần chat. Mã QR là chìa khoá vào Zalo của bạn, đừng chụp hay chiếu cho người khác.

### VÍ DỤ: khách ngại một điều, quy trình thêm một bước

Ví dụ giả định của xưởng nội thất: ba khách khác nhau cùng ngại «đẹp trên hình mà làm ra đội giá». Một người nói là chuyện riêng, ba người cùng nói là chuyện của quy trình. AI đọc hồ sơ, đề xuất gửi bảng dự toán trước buổi hẹn. Chủ duyệt, quy trình có thêm một bước. Khách nói, hồ sơ ghi, quy trình sửa: tầng dữ liệu nối lên các tầng trên như vậy.

### Việc vui làm ở nhà: đặt một mật hiệu với AI

Người học chọn một chữ hay một hình làm mật hiệu, rồi nói: «Từ nay tôi gõ "trà đá" thì đọc hai hồ sơ trong thư mục bo-nao-thu-hai, rồi kể ba việc quan trọng nhất công ty tôi nên làm tuần này, mỗi việc một dòng. Ghi vào sổ nhớ.» Đổi mật hiệu khác, việc khác đều được.

- AI ghi vào tệp được đọc ở đầu mỗi phiên: `CLAUDE-MASTER/BO-NHO.md` của bộ khung, hoặc `CLAUDE.md` của thư mục đang mở. Ghi cả mật hiệu, việc phải làm và chỗ có hai hồ sơ. Cho người học xem nguyên dòng rồi mới ghi.
- Lần sau, mở phiên mới trong đúng thư mục đó rồi gõ mật hiệu. AI đọc hai hồ sơ và kể ba việc của công ty mình. Phiên mới không hiểu thì có hai khả năng: phiên mở sai thư mục, hoặc dòng đó chưa nằm trong tệp.
- Người nào mở được tệp này cũng đọc được nghĩa. Mật hiệu dùng cho nhanh và cho vui, không thay mật khẩu.

Đã thử ngày 25/12/2026: sáu phiên mới, hai mô hình, gõ «trà đá», cả sáu lần AI đọc hai hồ sơ rồi kể ba việc của công ty mẫu. Câu lệnh không nói đọc ở đâu thì AI hay trả lời «chưa đủ dữ liệu», nên giữ vế «đọc hai hồ sơ trong thư mục bo-nao-thu-hai».

## Danh sách tính năng, dùng cho bảng ba cột

AI chọn trong danh sách này những dòng hợp với việc kinh doanh của người học nhất.

| Số | Tính năng | Ở mục |
|---|---|---|
| 1 | Hồ sơ doanh nghiệp chín ngăn, AI đọc trước khi làm | 2 |
| 2 | Ngăn Quy tắc: AI không báo giá, không hứa điều chủ chưa duyệt | 2 |
| 3 | Hồ sơ giọng viết, bài sau đỡ phải sửa | 2 |
| 4 | Hồ sơ khách chín ô, ghi bằng lời khách | 3 |
| 5 | Đếm lời khách để biết chuyện nào nhiều người cùng nói | 3 |
| 6 | Bảng tự chấm: ô trống thành câu cần hỏi khách | 4 |
| 7 | Bản nộp đã che, bản dùng hằng ngày giữ giá | 4 |
| 8 | Một tin khách, hai câu trả lời để so, có chỉ chỗ lấy ý | 4 |
| 9 | Một bộ hồ sơ cho cả đội AI | 5 |
| 10 | Lưu tin Zalo hai lần mỗi ngày cho tới khi đủ chín ô | 5 |
| 11 | AI đọc hồ sơ khách rồi đề xuất thêm bước vào quy trình | 5 |
| 12 | Mật hiệu riêng: gõ một chữ, AI làm một việc đã dặn | 5 |
