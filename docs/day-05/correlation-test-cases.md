# Day 05 — Correlation Test Cases

## Môi trường

- Camunda Run 7.13
- Process chính: `day-05-message-subprocess`
- Called process: `day-05-archive-request`
- Signal process: `day-05-signal-listener`

## Kết quả kiểm thử

| ID | Input/thao tác | Kỳ vọng | Kết quả thực tế | Status |
|---|---|---|---|---|
| TC-D5-01 | Gửi `leave-confirmed-message` với business key `D5-MSG-001` | Chỉ instance 001 tiếp tục | Instance 001 tới `archive_request_call`; instance 002 vẫn chờ | PASS |
| TC-D5-02 | Gửi cùng message với business key `D5-MSG-002` | Instance 002 tiếp tục sau đó | Instance 002 tới Call Activity và hoàn tất | PASS |
| TC-D5-03 | Gửi một `leave-broadcast-signal` | Hai listener đang chờ cùng kết thúc | `D5-SIGNAL-001` và `D5-SIGNAL-002` đều có `Finished = 1` | PASS |
| TC-D5-04 | Main process tới `archive_request_call` | Called process riêng được tạo | Definition `day-05-archive-request:1:...` được tạo và có task `archive_request_task` | PASS |

## Ghi chú

- Message correlation sử dụng **Message Name**, không dùng Message ID trong BPMN XML.
- Business key giúp chọn đúng main process instance.
- Signal là broadcast và không chọn listener theo business key.
- Signal chỉ tác động tới listener đang chờ tại thời điểm signal được gửi.
