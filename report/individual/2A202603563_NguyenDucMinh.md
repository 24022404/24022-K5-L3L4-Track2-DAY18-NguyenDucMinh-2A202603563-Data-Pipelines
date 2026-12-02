# Báo cáo cá nhân — Lab 18

## 1. Thông tin

- Họ và tên: Nguyễn Đức Minh
- MSSV: 2A202603563
- Lớp: L3-Track2
- Repo bài nộp: ducminhnwork/K5-L3L4-Track2-DAY18-NguyenDucMinh-2A202603563-Data-Pipelines
- Commit được nộp: a6fc067 (CP5, commit cuối của phần code)
- Python, hệ điều hành và phiên bản dependency thực tế: Python 3.12, Windows, pytest 8.4.2

## 2. Tóm tắt cách làm


Luồng dữ liệu: bảng nguồn → WAL/CDC hoặc outbox → Kafka mô phỏng → sink (merge hoặc append). Đã hoàn thành CP1–CP5 (M1–M5), mỗi checkpoint một commit. Giới hạn: SQLite, Kafka và registry đều là mô phỏng cục bộ, không phải Postgres/Debezium/Kafka thật.

## 3. Kết quả và bằng chứng

Dẫn đến code `../../lab/src/template.py` và log đã tạo trong `../../lab/results`. Không thay hướng dẫn bằng số mẫu của đề nếu chưa chạy ra kết quả đó.

### M1 — Delete Visibility

Lệnh: `python lab/tools/test_lab.py lab/tests/autograder -k m1 -q`. Commit: CP1. Hàm: `run_delete_visibility_drill`. Log: `lab/results/pytest-core.txt`.

Batch chỉ chụp trạng thái cuối nên không thấy dòng đã xóa và trạng thái trung gian, còn CDC hoạt động kiểu ghi chép lại mọi thay đổi. Tombstone là bản ghi đánh dấu đã xóa (value=None), phải kiểm tra trước khi đọc để dữ liệu không bị sai sót.

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Batch không thấy LX-DEL-001 và DELIVERY_FAILED; CDC có delete, tombstone và đủ trạng thái trung gian.

### M2 — Transactional Outbox

Lệnh: `... -k m2 -q`. Commit: CP2. Hàm: `write_order_and_outbox_atomic`, `route_outbox_event`.

Dual write là lỗi hai nơi bị lệch nhau (đơn có nhưng sự kiện không có). Outbox lưu đơn và sự kiện cùng một transaction nên giải quyết được lỗi này. Dùng aggregateid làm key thì các sự kiện của một vận đơn vào cùng một partition.

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Ghi thành công có cả hai bảng; khi lỗi cả hai bảng rỗng; routing đúng topic, key và headers.

### M3 — Crash-and-Replay Proof

Lệnh: `... -k m3 -q`. Commit: CP3. Hàm: `consume_batch_with_sink`, `run_crash_and_replay_proof`. Số liệu ở bảng Phụ lục.

Merge ghi đè theo mã vận đơn nên replay không làm đổi kết quả; append thì luôn thêm dòng nên replay làm thừa dòng (12 lên 16, thừa 4). Ghi sink trước rồi mới commit offset: nếu crash thì sự kiện chỉ bị xử lý lại chứ không bị mất (at-least-once).

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Merge sau replay khớp golden: 5 dòng, 2.650.000 đồng và cùng SHA-256. Append từ 12 lên 16 dòng khi replay 4 thông điệp.

### M4 — Replication Slot Hygiene

Lệnh: `... -k m4 -q`. Commit: CP4. Hàm: `run_slot_hygiene_drill`. Số: lag 50.918 → 0 → 0.

Slot tích lại WAL khi connector dừng mà nguồn vẫn ghi, làm WAL phình to (lag 50.918 byte).

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: Lag vượt 32.768 byte; heartbeat đưa lag về 0; drop slot và reclaim đưa retained WAL về 0.

### M5 — Schema Evolution BACKWARD

Lệnh: `... -k m5 -q`. Commit: CP5. Hàm: `check_schema_evolution_backward`.

Thêm trường cần giá trị mặc định để consumer mới đọc được dữ liệu cũ.

Ghi hành vi quan sát được, lệnh kiểm tra, commit và đường dẫn log. Giải thích bằng kết quả của bạn: v1 và v2 được chấp nhận; v3 và v4 bị từ chối với lý do và tên trường cụ thể.

### Tham khảo Docker/dbt (tùy chọn, không cộng điểm)

Nếu đọc phần tham khảo, giải thích publication, replication slot, Outbox Event Router và dbt đối chiếu với engine của Lab 18. Không cần nộp log pytest stretch; nếu bỏ qua, ghi rõ.

## 4. Quyết định kỹ thuật


Quyết định: ghi sink trước, commit offset sau, và không commit trong `finally`. Đầu vào là các sự kiện chưa commit; nếu crash thì offset chưa tăng nên lần sau replay lại từ đầu, sự kiện không bị mất. Đánh đổi: sự kiện có thể bị xử lý lại, nên sink phải chịu được lặp lại: merge (ghi đè theo mã vận đơn) thì an toàn, append thì thừa dòng (16 so với 12). Đây là engine mô phỏng; Kafka thật cũng dùng offset nhưng chạy phân tán.

## 5. Khó khăn và cách xử lý


Lỗi 1: chạy `git am` với đường dẫn mẫu `/đường/dẫn/p18/*.patch` nên báo không tìm thấy file; sửa bằng cách dùng đúng đường dẫn `p18/*.patch`, sau đó 6 commit được áp dụng. Lỗi 2: chạy test báo `No module named pytest`; sửa bằng `python -m pip install pytest==8.4.2`, sau đó test đạt 10 passed và 18 passed.

## 6. Tự đánh giá và sử dụng AI


Tự đánh giá: đủ CP1–CP5 theo RUBRIC (test M1–M5 đều đạt), chưa làm phần Docker/dbt tham khảo vì không có điểm.

Dùng Claude để viết code các hàm; sau đó tôi tự chạy kiểm tra trên máy local (check_frozen.py, 10 passed và 18 passed).

## 7. Tài liệu tham khảo


Tài liệu đề bài trong repo (`docs/`: student_guide, CHECKPOINTS, RUBRIC) và Claude (dùng để viết code và hỏi khái niệm). Không dùng nguồn ngoài khác.


---
## PHỤ LỤC — Số liệu thật từ lần chạy (số liệu chạy thật)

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