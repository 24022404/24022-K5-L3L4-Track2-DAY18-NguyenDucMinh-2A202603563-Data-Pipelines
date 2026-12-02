# Báo cáo cá nhân — Lab 18

Đổi tên thành MSSV_HoTen.md. Thay hướng dẫn bằng phần trình bày của bạn; không dùng AI viết thay báo cáo hoặc tạo kết quả.

## 1. Thông tin

- Họ và tên: Nguyễn Đức Minh
- MSSV: 2A202603563
- Lớp: L3-Track2
- Repo bài nộp: ducminhnwork/K5-L3L4-Track2-DAY18-NguyenDucMinh-2A202603563-Data-Pipelines
- Commit được nộp: (điền sau khi push: `git rev-parse --short HEAD`)
- Python, hệ điều hành và phiên bản dependency thực tế: (điền: `python --version`, Windows, pytest 8.4.2)

## 2. Tóm tắt cách làm

Mô tả luồng CDC → outbox → sink, bốn lượt đối chứng crash/replay và các checkpoint đã hoàn thành của Lab 18. Nêu giới hạn mô phỏng SQLite/Kafka/WAL cục bộ.

## 3. Kết quả và bằng chứng

Dẫn đến code `../../lab/src/template.py` và log đã tạo trong `../../lab/results`. Không thay hướng dẫn bằng số mẫu của đề nếu chưa chạy ra kết quả đó.

### M1 — Delete Visibility

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Batch không thấy LX-DEL-001 và DELIVERY_FAILED; CDC có delete, tombstone và đủ trạng thái trung gian.

### M2 — Transactional Outbox

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Ghi thành công có cả hai bảng; khi lỗi cả hai bảng rỗng; routing đúng topic, key và headers.

### M3 — Crash-and-Replay Proof

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Merge sau replay khớp golden: 5 dòng, 2.650.000 đồng và cùng SHA-256. Append từ 12 lên 16 dòng khi replay 4 thông điệp.

### M4 — Replication Slot Hygiene

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Lag vượt 32.768 byte; heartbeat đưa lag về 0; drop slot và reclaim đưa retained WAL về 0.

### M5 — Schema Evolution BACKWARD

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: v1 và v2 được chấp nhận; v3 và v4 bị từ chối với lý do và tên trường cụ thể.

### Tham khảo Docker/dbt (tùy chọn, không cộng điểm)

Nếu đọc phần tham khảo, giải thích publication, replication slot, Outbox Event Router và dbt đối chiếu với engine của Lab 18. Không cần nộp log pytest stretch; nếu bỏ qua, ghi rõ.

## 4. Quyết định kỹ thuật

Chọn một quyết định ảnh hưởng kết quả, giải thích đầu vào/đầu ra và đánh đổi. Phân biệt khái niệm production với phần engine mô phỏng.

## 5. Khó khăn và cách xử lý

Ghi lỗi thực tế, cách tái hiện, sửa đổi và kiểm tra lại.

## 6. Tự đánh giá và sử dụng AI

Đối chiếu từng CP với docs/RUBRIC.md, nêu phần chưa đạt. Ghi công cụ AI, mục đích sử dụng và việc bạn đã tự kiểm chứng.

## 7. Tài liệu tham khảo

Liệt kê nguồn và phần tham khảo, hoặc ghi không dùng nguồn ngoài.


---
## PHỤ LỤC — Số liệu thật từ lần chạy (chỉ là dữ liệu; hãy tự viết phần giải thích ở các mục trên bằng lời của bạn)

Log: `lab/results/pytest-core.txt` (10 passed), `lab/results/pytest-edge.txt` (18 passed). `check_frozen.py`: FROZEN OK 17/17.

| M3 | Số dòng | Tổng COD (VND) | SHA-256 (8 ký tự đầu) |
|---|---:|---:|---|
| Golden (merge, không crash) | 5 | 2.650.000 | f5f29671 |
| Merge, crash sau 4 + replay | 5 | 2.650.000 | f5f29671 (khớp golden) |
| Append, không crash | 12 | 7.850.000 | 36500a95 |
| Append, crash sau 4 + replay | 16 | 10.900.000 | dee53df5 |

- Append có sẵn 12 dòng dù không crash (lưu cả lần cập nhật); replay thêm đúng 4 dòng (`replay_extra_rows = 4`).
- M1: batch thấy 9 vận đơn, không có LX-DEL-001, không thấy DELIVERY_FAILED; CDC của LX-HOP-001: CREATED → IN_TRANSIT → DELIVERY_FAILED → COD_COLLECTED, có 1 delete + 1 tombstone.
- M4: lag khi connector dừng = 50.918 byte (> 32.768); sau heartbeat = 0; sau drop slot + reclaim = 0.
- M5: v1, v2 chấp nhận; v3 bị từ chối (`customs_clearance_code`), v4 bị từ chối (`cod_amount_vnd`).
