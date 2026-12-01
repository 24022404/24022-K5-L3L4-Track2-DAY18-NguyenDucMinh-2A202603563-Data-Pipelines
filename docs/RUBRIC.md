# Rubric — Lab 18

**100 điểm chính**, không có bonus điểm; stretch Docker/dbt để tham khảo. TA đối chiếu test, code, bằng chứng và giải thích tại lớp; số test xanh không được quy đổi thành các phần điểm bằng nhau. Báo cáo dẫn bằng chứng cho từng tiêu chí, không có điểm báo cáo cộng riêng.

| Tiêu chí | Điểm | Bằng chứng và điều kiện |
|---|---:|---|
| CP1 / M1 — Delete Visibility | 15 | `run_delete_visibility_drill`; log test M1, code/commit và báo cáo. Batch không thấy LX-DEL-001 và DELIVERY_FAILED; CDC có delete, tombstone và đủ trạng thái trung gian. |
| CP2 / M2 — Transactional Outbox | 20 | `write_order_and_outbox_atomic, route_outbox_event`; log test M2, code/commit và báo cáo. Ghi thành công có cả hai bảng; khi lỗi cả hai bảng rỗng; routing đúng topic, key và headers. |
| CP3 / M3 — Crash-and-Replay Proof | 35 | `consume_batch_with_sink, run_crash_and_replay_proof`; log test M3, code/commit và báo cáo. Merge sau replay khớp golden: 5 dòng, 2.650.000 đồng và cùng SHA-256. Append từ 12 lên 16 dòng khi replay 4 thông điệp. |
| CP4 / M4 — Replication Slot Hygiene | 15 | `run_slot_hygiene_drill`; log test M4, code/commit và báo cáo. Lag vượt 32.768 byte; heartbeat đưa lag về 0; drop slot và reclaim đưa retained WAL về 0. |
| CP5 / M5 — Schema Evolution BACKWARD | 15 | `check_schema_evolution_backward`; log test M5, code/commit và báo cáo. v1 và v2 được chấp nhận; v3 và v4 bị từ chối với lý do và tên trường cụ thể. |
| **Tổng điểm chính** | **100** | Hoàn thành và giải thích đủ năm milestone. |

## Điều kiện đạt và mất điểm

Đạt bài khi ít nhất 75/100 điểm chính và M3 đạt đủ cả hai tiêu chí crash/replay. Bonus không thay thế điều kiện bắt buộc.
Thiếu hoặc sai hành vi/bằng chứng của tiêu chí nào thì không đạt phần điểm tương ứng; TA ghi rõ lý do. Log do chạy thật tạo ra; không hard-code output để qua test. Sửa engine, raw-data hoặc bộ test làm kết quả không còn hợp lệ để chấm; khôi phục bản được cấp và chạy lại, báo TA nếu phát hiện lỗi hạ tầng. Sao chép, làm thay và số liệu giả xử lý theo [docs/RULES.md](RULES.md) và quy định lớp.

## Stretch và điểm cộng

S1 Docker/dbt là tham khảo kiến thức, +0, không cần để đạt 100 điểm.
Không tính phát biểu, giơ tay hay pitching thành điểm bonus của lab. Mức bonus của bài không vượt giới hạn +10 trong quy ước chung.

## Điều kiện FROZEN như Lab17

Sửa file khóa trong lab/config/FROZEN.sha256 hoặc sửa manifest để làm thay đổi phép đo/kiểm/chấm bị **0 điểm toàn bài**. Trước khi nộp chạy `python lab/tools/check_frozen.py`; pytest tự dừng nếu phát hiện thay đổi. TA phải đối chiếu bản phát hành tin cậy theo [docs/RULES.md](RULES.md). Việc kiểm hash không cộng điểm và không thay đổi tổng 100 điểm hoặc phần bonus của bài.
