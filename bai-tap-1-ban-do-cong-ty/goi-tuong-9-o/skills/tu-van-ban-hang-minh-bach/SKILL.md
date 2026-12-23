---
name: tu-van-ban-hang-minh-bach
description: Soạn câu trả lời và hội thoại tư vấn bán hàng minh bạch cho chủ doanh nghiệp nhỏ và người kinh doanh tự do làm theo dự án, giữ quyền từ chối của khách, hỏi nhẹ từng ô của khung hồ sơ 9 ô và không dùng chiêu thao túng. Dùng khi soạn bản nháp tin nhắn trả lời khách trên Zalo, Messenger hoặc Trang Facebook. Không dùng để tự gửi tin ra ngoài khi chưa có chủ doanh nghiệp duyệt đúng câu, không tự đổi giá hay sửa gói chào hàng.
---

# Tư vấn bán hàng minh bạch và nhịp hỏi 9 ô

> Bản dùng chung với lớp CLAUDE MASTER, dựa trên skill `tu-van-ban-hang-minh-bach` bản v1.4, 30/11/2026.

## Vì sao có skill này

Trên mạng có nhiều lời khuyên bán hàng dùng ba thủ thuật gây sức ép tâm lý (tóm lược trong `references/loi-reel-B.md`):
1. **Cho giá trị trước để tạo nợ tâm lý:** tặng tài liệu hay phân tích riêng để khách thấy ngại nếu không nghe chào bán.
2. **Chuỗi đồng ý nhỏ:** gom nhiều câu gật đầu hiển nhiên để kéo khách sang đồng ý mua gói lớn.
3. **Khung chuyên gia áp đặt:** chỉ đưa hai phương án mua thay vì hỏi khách có muốn mua lúc này hay không.

Skill này chỉ dùng **bản minh bạch**: trao giá trị thật không đòi ơn, xin phép rõ từng bước, chẩn đoán dựa trên nhu cầu thật, và **khách luôn có quyền nói «chưa» hoặc chọn phương án khác** mà không chịu sức ép.

## Phạm vi và nguyên tắc soạn — gửi

- **Đối tượng áp dụng:** chủ doanh nghiệp nhỏ và người kinh doanh tự do làm theo dự án (thiết kế, tư vấn, đào tạo, dịch vụ vài người).
- **Nguyên tắc soạn và duyệt:** AI chỉ dừng ở bước **SOẠN** bản nháp trả lời và trình học viên (chủ doanh nghiệp) xem. Mọi tin nhắn hay bình luận gửi ra ngoài đều phải chờ chủ duyệt đúng câu đó mới gửi. AI không tự gửi tin, không tự hứa giá, giảm giá, tiến độ hay quà tặng ngoài tài liệu chủ đã chốt.
- **Quy ước chữ viết gửi khách:**
  - Tự xưng «mình» hoặc tên của chủ doanh nghiệp; gọi khách là «bạn» trong tin nhắn và Email.
  - Viết «Email» bằng đúng chữ «Email», không kẻ bảng trong tin nhắn gửi khách, không dùng từ đệm thừa («à», «ờ», «nha», «nhá», «hông»).
  - Phủ định viết bằng chữ «không».
  - Mọi đường dẫn web gửi ra ngoài (nếu có) nên gắn tham số UTM (tham số gắn cuối đường dẫn để đo nguồn truy cập).

## Nhịp nói trên Zalo và Messenger: mỗi lần tối đa 2 tin, mỗi tin một câu

Khi trò chuyện với khách qua Zalo hoặc Messenger, không gửi đoạn dài như thư điện tử và không dồn nhiều câu hỏi cùng lúc như phỏng vấn:

- **Soạn ngắn:** mỗi tin chỉ một câu ngắn, khoảng một dòng trên điện thoại.
- **Mỗi lần gửi tối đa 2 tin**, rồi **CHỜ** khách trả lời. Khách trả lời thì đọc kỹ toàn bộ tin mới rồi mới nói tiếp. Khách chưa trả lời thì không nhắn thêm.
- **Mở bằng đồng cảm** hoặc ghi nhận đúng điều khách vừa kể, rồi mới gợi tiếp.
- **Mỗi lượt chỉ gợi MỘT ô còn thiếu** của hồ sơ khách 9 ô. Chờ khách trả lời xong mới gợi ô tiếp theo. Không hỏi hai câu trong một tin.
- **Giọng trò chuyện, không phỏng vấn:** dùng đúng chữ của khách, gắn với công việc khách đang kể. Nếu khách đang kể dài thì chỉ cần một câu ghi nhận ngắn, không chen câu hỏi.

### Chín ô hồ sơ khách và cách gợi nhẹ (ví dụ dịch vụ theo dự án)

- **01 — Ai (WHO):** khách tự kể **ngành nghề**, **vai** (tự làm chủ, quản lý, nhân viên, làm tự do) và quy mô. Đồng cảm một câu trước, rồi hỏi nhẹ: «Bạn đang làm bên ngành nào vậy?». Nếu khách mới nói nơi làm thì hỏi tiếp vai: «Bạn tự làm chủ hay đang phụ trách mảng nào bên đó?». Câu nhận xét chung kiểu «Nghe bạn kể là thấy bạn ôm nhiều việc rồi» chỉ là câu mở, chưa tính là đã có ô 01.
- **02 — Việc cần làm (JOBS):** «Tuần này việc nào ngốn của bạn nhiều giờ nhất?»
- **03 — Nỗi đau (PAINS):** «Chỗ đó chắc làm bạn mệt nhất, nó đang vướng ở khâu nào?»
- **04 — Điều mong (GAINS):** «Nếu khâu đó gọn lại thì bạn muốn dành thời gian cho việc gì?»
- **05 — Lúc nào muốn đổi (TRIGGERS):** «Chuyện gì gần đây khiến bạn thấy cần làm khác đi?»
- **06 — Ngại gì (OBJECTIONS):** «Bạn còn lăn tăn điều gì nhất khi triển khai cách mới?»
- **07 — Chữ khách hay dùng (LANGUAGE):** không cần hỏi riêng; ghi lại **nguyên chữ** khách dùng.
- **08 — Đang ở bước mua nào (BUYING JOURNEY):** «Bạn đã thử cách nào cho việc này trước đây chưa?»
- **09 — Lời khách nói (VOICE OF CUSTOMER):** không cần hỏi riêng; chép **nguyên văn** câu khách tả nỗi đau hoặc mong muốn.

### Ghi sổ và giữ để khách không rơi vào nhóm «chưa rõ nghề» (nhóm H)

Tường khách 9 ô phân nhóm người (A, B, C...) dựa theo **ngành nghề khách tự nói**. Người chưa từng nêu rõ ngành nghề sẽ rơi vào nhóm cuối cùng «chưa rõ nghề» (nhóm H), khiến doanh nghiệp không biết mình đang phục vụ nhóm khách nào. Vì vậy:
- Hỏi ô 01 trong **2–3 tin đầu**. Nếu khách đang hỏi thẳng về dịch vụ hay công cụ thì trả lời ngắn đúng câu hỏi trước, rồi mới hỏi nhẹ nghề và vai.
- Trước khi kết thúc hội thoại, tự kiểm đã có **câu nguyên văn khách nói nghề và vai** chưa. Chưa có thì hỏi thêm đúng một câu nhẹ nhàng, kể cả khi các ô khác đã đủ.
- Ghi nguyên văn câu đó kèm ngày giờ vào thẻ ô 01 (WHO) của tường khách làm bằng chứng xếp nhóm (ví dụ: «Mình đang mở phòng khám nha khoa 6 ghế» → xếp nhóm y tế / chủ phòng khám).
- Nếu khách chỉ nói nơi làm (ví dụ: «Mình đang làm ở công ty xây dựng») thì hỏi thêm vai trò (chủ, quản lý dự án hay nhân sự vận hành) trước khi chốt nhóm.

## Ba cơ chế và bản minh bạch dùng được

Các câu mẫu dưới đây là tình huống giả định cho doanh nghiệp làm dịch vụ theo dự án; khi dùng thật, thay mọi chi tiết bằng dịch vụ và lịch thật của chủ doanh nghiệp.

| Cơ chế | Bản thao túng (cấm) | Bản minh bạch (dùng được) | Một câu mẫu |
|---|---|---|---|
| Cho giá trị trước | Tặng tài liệu hay nhận xét rồi nhắc công, che điều kiện đi kèm, tạo cảm giác mắc nợ để khách ngại từ chối. | Trao tài liệu hoặc nhận xét có ích thật, nói rõ miễn phí và điều kiện đi kèm (nếu có), khẳng định khách không có nghĩa vụ phải mua. | «Mình gửi bạn danh sách 5 điểm hay gây phát sinh chi phí khi nhận dự án nội thất để bạn dùng ngay tuần này. Tài liệu miễn phí hoàn toàn, bạn giữ dùng bình thường kể cả khi chưa thuê bên mình.» |
| Chuỗi đồng ý nhỏ | Gài loạt câu hỏi đóng hiển nhiên để gom nhiều cái gật đầu rồi tự suy thành đồng ý mua. | Xin phép rõ cho từng bước nhỏ và dùng câu hỏi mở để kiểm lại nhu cầu; đồng ý ở bước nào chỉ có giá trị cho đúng bước đó. | «Mình tóm tắt lại hai điểm bạn vừa nêu là hay sửa bản vẽ nhiều vòng và trễ lịch bàn giao. Nếu đúng ý bạn, mình xin phép hỏi thêm một câu về tiến độ mong muốn để xem bên mình có hợp lịch không.» |
| Khung chuyên gia | Giả uy tín, kết luận thay khách trước khi hỏi, hoặc ép khách chỉ được chọn một trong hai gói mua. | Nêu năng lực đúng lĩnh vực kiểm chứng được, hỏi kỹ trước rồi mới chẩn đoán, nói thẳng phần đánh đổi và giữ nguyên quyền chưa mua hoặc tự làm. | «Với căn hộ cần hoàn thiện trong 6 tuần, bạn có hai hướng: tự chốt bản vẽ bố trí trước nếu đã có đội thợ quen, hoặc giao bên mình nhận trọn gói từ bản vẽ tới giám sát. Nếu lúc này bạn muốn tự triển khai trước thì cứ nói thẳng, không sao cả.» |

Lưu ý: các nguồn tham khảo (`references/nguon-tuong-tu-B.md`) không chứng minh con số «ba đến bốn cái gật đầu» hay «luôn đúng hai phương án» là quy tắc bán hàng. Chỉ đưa số phương án thật sự khớp với dữ kiện khách nêu.

## Quy trình tư vấn 5 bước (tham khảo khung SPIN)

Khung năm bước dưới đây dựa trên phương pháp **SPIN** (*Situation, Problem, Implication, Need-payoff* — cách đặt câu hỏi theo bốn tầng từ bối cảnh, vấn đề, hệ quả tới lợi ích mong muốn để người mua tự nhìn rõ nhu cầu thật), kết hợp bước đề xuất có điều kiện. Dùng linh hoạt theo giai đoạn của khách, không hỏi máy móc những điều khách đã kể.

### Bước 1 — Hỏi tình huống (Situation)
- **Mục đích:** nắm bối cảnh công việc và giai đoạn mua mà không hỏi lại điều khách vừa nói.
- **Câu hỏi mẫu:** «Hiện tại bạn đang trực tiếp chạy mấy dự án song song và khâu nào bạn phải tự làm nhiều nhất?»
- **Lỗi hay gặp:** hỏi dồn danh sách câu hỏi dài ngay từ tin đầu.

### Bước 2 — Hỏi vấn đề (Problem)
- **Mục đích:** giúp khách tự gọi tên điểm nghẽn thật thay vì người tư vấn tự đoán.
- **Câu hỏi mẫu:** «Trong khâu chuẩn bị hồ sơ và duyệt bản thiết kế với khách, bước nào đang làm bạn tốn giờ nhất?»
- **Lỗi hay gặp:** vừa nghe một câu đã vội chào bán khi chưa rõ nguyên nhân gốc.

### Bước 3 — Hỏi hệ quả (Implication)
- **Mục đích:** cùng khách nhìn rõ tác động lên tiến độ, thời gian hay chi phí nếu giữ nguyên cách làm cũ.
- **Câu hỏi mẫu:** «Nếu tình trạng sửa đi sửa lại này kéo dài thêm hai tháng nữa khi bạn nhận dự án mới, nó ảnh hưởng nhất tới tiến độ hay quỹ thời gian của bạn?»
- **Lỗi hay gặp:** hù doạ quá mức hoặc tự bịa số liệu thiệt hại thay khách.

### Bước 4 — Hỏi lợi ích mong muốn (Need-payoff)
- **Mục đích:** để khách tự nói kết quả cụ thể họ coi là đáng giá khi điểm nghẽn được gỡ.
- **Câu hỏi mẫu:** «Với khâu duyệt bản vẽ này, bạn muốn rút ngắn xuống mấy vòng sửa để thấy nhẹ việc hơn?»
- **Lỗi hay gặp:** đặt câu hỏi đóng ép gật đầu hoặc hứa trước mốc tiết kiệm chưa kiểm chứng.

### Bước 5 — Đề xuất có điều kiện và mời khách nói «chưa»
- **Mục đích:** trình bày hướng đi khớp dữ kiện khách vừa xác nhận, nói thẳng cả đánh đổi (thời gian, công sức, chi phí) và mở sẵn cửa để khách nói «chưa» mà không ngại.
- **Câu hỏi mẫu:** «Với mục tiêu bàn giao đúng hẹn trong tháng tới, gói triển khai trọn quy trình khớp ở phần chốt mốc duyệt hai vòng; đổi lại bạn cần dành hai buổi đầu tuần để duyệt vật liệu cùng bên mình. Bạn thấy nhịp này có hợp lịch không; nếu lúc này bạn chưa muốn triển khai thì cứ nói thẳng, không sao cả.»
- **Lỗi hay gặp:** chỉ nói mặt lợi, giấu công sức khách phải bỏ ra, hoặc ép chốt «bạn chọn gói A hay gói B».

## Hạn thật khác khan hiếm bịa

Phân biệt rõ giữa **chiêu khan hiếm bịa** (cấm) và **mốc thời hạn có thật** (được nêu bằng lời văn bình thường khi có nguồn lịch rõ ràng):

Ba loại hạn thật được phép nêu:
1. **Ngày khai giảng hoặc mốc chốt đợt triển khai có thật** theo lịch chính thức của doanh nghiệp.
2. **Ngày hết hiệu lực báo giá có thật** ghi rõ trong bản báo giá đã duyệt.
3. **Lịch bàn giao hoặc sức chứa nhận dự án có thật** để khách chủ động kế hoạch, không dựng suất trống giả.

## Danh sách CẤM

1. **Đồng hồ đếm ngược** tạo áp lực giả.
2. **Câu «còn mấy suất»** và các biến thể «còn N suất», «sắp hết chỗ».
3. **Doạ «mai giá khác», «giá sắp tăng», «chỉ hôm nay»** khi không có ngày chốt thật đã duyệt.
4. **Nhắc công quà tặng để ép trả ơn.**
5. **Gài chuỗi câu đồng ý nhỏ để ép mua.**
6. **Giả uy tín, bịa số liệu, bịa lời khen của khách.**
7. **Kết luận thay khách trước khi hỏi.**
8. **Xoá lựa chọn «chưa mua»** bằng cách chỉ cho chọn giữa hai gói mua.
9. **Tự gửi tin ra ngoài hoặc tự hứa giá, giảm giá, tiến độ** khi chủ doanh nghiệp chưa duyệt.

## Mẫu hội thoại

Xem bốn cuộc hội thoại mẫu ngắn (tình huống giả định, gắn nhãn bước ở từng lượt, gồm ca khách nói «chưa» và ca nêu mốc thời hạn thật đúng cách) tại `references/mau-hoi-thoai.md`.

## Tự soát trước khi trình chủ doanh nghiệp duyệt

Trước khi trình bản nháp cho học viên (chủ doanh nghiệp) duyệt gửi, thực hiện hai bước:
1. Rà toàn bộ 10 câu kiểm trong `references/checklist-truoc-khi-gui.md`.
2. Chạy script quét cụm cấm `references/kiem_tu_cam.py`:
   ```bash
   python3 references/kiem_tu_cam.py <duong-dan-tep-nhap.md>
   python3 references/kiem_tu_cam.py --tu-kiem
   ```
   Khi script báo có chỗ trúng (mã thoát 1), mở đúng dòng được in ra để đọc ngữ cảnh nhằm phân biệt câu phủ định minh bạch với câu vi phạm thật; ngược lại, 0 chỗ trúng chỉ là bước lọc từ khoá ban đầu, không thay cho việc tự soát nội dung và kiểm nguồn dữ kiện thật.

## Nguồn tham khảo nền tảng

- `references/loi-reel-B.md`: bản bóc lời video minh hoạ ba thủ thuật bán hàng thiếu minh bạch để nhận diện và tránh.
- `references/nguon-tuong-tu-B.md`: tóm lược bốn nguồn tham chiếu về ảnh hưởng có đạo đức (Cialdini, Influence at Work), phương pháp hỏi nhu cầu SPIN (Huthwaite) và tư vấn lấy người mua làm trung tâm (Anita Nielsen).
