# Day 07 Report: External Task Lifecycle

## Trạng thái

- Process key: `day-07-document-processing`
- Nền tảng: Camunda Run 7.13, Camunda Modeler 5.49, JDK 11
- Trạng thái: `IN PROGRESS`, gần hoàn tất.
- Đã đạt: BPMN, deploy, happy path, invalid path, failure, retry, incident và recovery.
- Còn thiếu: proof D07-03 xác nhận worker thứ hai không lấy được task khi lock còn hiệu lực.

## Kết quả thực hành

Quy trình gồm External Task `validate-document`, Exclusive Gateway, External
Task `process-document`, nhánh default tới User Task sửa tài liệu, và hai end
event. Worker thủ công đã dùng `fetchAndLock`, sau đó `complete` hoặc
`failure` qua Camunda REST API.

- Happy path: `isValid=true` đi qua xử lý tài liệu và kết thúc `Completed`.
- Invalid path: `isValid=false` đi tới User Task `Request corrected document`
  rồi kết thúc `Rejected`.
- Technical failure: retry giảm `2 → 1 → 0` với `retryTimeout=15000 ms`.
- Incident: Camunda tạo `failedExternalTask` tại `validate_document_task` khi
  retries bằng 0.
- Recovery: reset retries, fetch lại task và hoàn tất process; kết quả cuối có
  `IncidentCount = 0` và `ExternalTaskCount = 0`.

## Evidence đã có

- BPMN có hai topic: `validate-document` và `process-document`.
- Proof fetch-and-lock, happy path, invalid route, retry/failure, incident và
  incident recovery đã được tạo trong gói nộp Day 07.

## TODO để chốt DONE

1. Worker A fetch task với lock 60 giây.
2. Khi lock còn hiệu lực, Worker B fetch cùng topic.
3. Xác nhận Worker B nhận mảng rỗng và bổ sung ảnh proof D07-03.

## Bước tiếp theo

Day 08 thay thao tác REST thủ công bằng Python worker chạy tự động.
