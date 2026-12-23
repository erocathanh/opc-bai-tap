# Báo cáo phân loại hội thoại Zalo gần nhất — BẢN MẪU

> Khuôn báo cáo của skill. Bản chạy thật lưu trong `du-lieu-rieng/zalo/` của dự án học viên, không đưa lên web công khai và không đẩy lên kho git.

> Đọc lúc `<HH:MM DD/MM/YYYY>` · trình duyệt trong app Claude Desktop (`chat.zalo.me`) hoặc dữ liệu mẫu.
> Phạm vi: `<N>` hội thoại ở «Ưu tiên» + `<M>` tin riêng ở «Khác» trong 7 ngày. Mỗi hội thoại đọc tối đa 15 tin. Chỉ đọc.

## 1. Khách đang hỏi (cần bạn trả lời)

| # | Hội thoại | Vai / Ngành nghề | Tin cuối của họ | Mức | Gợi ý trả lời (chờ bạn duyệt) |
|---|---|---|---|---|---|
| 1 | Khách A (riêng) | Chủ doanh nghiệp nhỏ (đã rõ ô 01) | 09:15: hỏi tiến độ triển khai dự án trong tháng tới | CAO | Phương án 1 |
| 2 | Khách B (riêng) | Chưa nêu nghề (thiếu ô 01) | 10:05: chia sẻ vướng mắc sửa bản vẽ nhiều vòng | CAO | Phương án 1 |

### Gợi ý tin nhắn theo khung 9 ô (chỉ gửi khi bạn duyệt đúng câu)

**#1 Khách A**
- Phương án 1 (đề xuất — ngắn gọn, đồng cảm + gợi 1 ô thiếu):
  - Tin 1: Nghe bạn chia sẻ ca trước bị trễ tiến độ làm ảnh hưởng lịch khai trương chắc áp lực lắm.
  - Tin 2: Để mình ước lượng sát lịch cho cơ sở mới, bạn dự định chốt ngày khai trương khoảng tuần nào?
- Phương án 2 (ấm áp, cụ thể hơn): ...
- Phương án 3 (gợi mở nhẹ): ...
- Vì sao đề xuất phương án 1: đồng cảm đúng nỗi đau khách vừa nói và chỉ gợi một ô còn thiếu (mốc thời điểm), không dồn câu hỏi.
- Lưu ý trước khi gửi: kiểm tra lịch triển khai thật của bên bạn trước khi hẹn mốc.

## 2. Chưa chắc (cần bạn xác nhận — AI không đoán)

| # | Hội thoại | Dòng xem trước / Tin gần nhất | Vì sao chưa chắc | Bạn chốt (Khách / Bỏ qua) |
|---|---|---|---|---|
| 3 | Khách C (mục Khác) | «Đợt trước bên anh D có nhắc tới bên mình, hôm nào rảnh hỏi thăm chút chuyện văn phòng» | Chưa rõ là khách hỏi báo giá hay đối tác làm quen | [Chờ bạn xác nhận] |

## 3. Đang chờ người kia trả lời

| # | Hội thoại | Ghi chú |
|---|---|---|
| 4 | Khách D (riêng) | Tin cuối là của bạn (đã gửi tóm tắt hai hướng triển khai, đang chờ khách phản hồi). |

## 4. Không phải khách (bỏ qua)

| # | Hội thoại | Loại |
|---|---|---|
| 5 | Nhóm gia đình mẫu | Việc riêng gia đình, không đọc sâu |
| 6 | Ngân hàng X | Thông báo tự động, không mở thêm |

## 5. Ô còn thiếu cần bổ sung vào hồ sơ 9 ô

- Khách B chưa nói rõ ngành nghề và vai trò (ô 01): cần hỏi nhẹ một câu ở lượt kế tiếp để không rơi vào nhóm «chưa rõ nghề» (nhóm H).
