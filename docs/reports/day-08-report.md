# Day 08 Report: Python External Task Worker

## Trạng thái

- Nền tảng: Camunda Platform 7.13, Python standard library và Camunda REST API.
- Trạng thái: các scenario trình bày đã hoàn thành; worker chạy 11 unit test đạt.

## Kết quả thực hành

Day 08 chuyển External Task lifecycle ở Day 07 từ thao tác REST thủ công sang
một Python worker độc lập. Worker lấy task theo topic, xử lý business logic,
rồi trả kết quả về Camunda bằng `complete` hoặc báo lỗi kỹ thuật bằng
`failure`.

- Worker ID: `day-08-python-worker`.
- Topics: `validate-document` và `process-document`.
- Happy path: xác thực tài liệu thành công, xử lý xong và process kết thúc.
- Invalid input: thiếu `documentId` trả `isValid=false` để Camunda route tới
  User Task sửa tài liệu, không làm worker crash.
- Controlled failure: `DOC-FAIL` giảm retries `2 → 1 → 0` và tạo
  `failedExternalTask` incident.
- Incident recovery: sửa input, reset retries, chạy lại worker; incident và
  External Task runtime đều về 0.

## Kiến trúc rút ra

Camunda giữ vai trò điều phối process, còn Python worker xử lý logic kỹ thuật
theo topic. Boundary này phù hợp cho OCR, AI/RAG, data processing hoặc các
service cần scale và vận hành độc lập.

## Evidence

- Tài liệu trình bày Day 08 được nộp cục bộ với các scenario nêu trên.
- Kết quả unit test: `11/11`.
- Không công bố credential, URL local, payload nhạy cảm hoặc thông tin cá nhân.
