# Day 4 Test Cases

| ID | Business key | Kịch bản | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|
| TC-D4-01 | `D4-HAPPY-001` | Complete `handle_request_task` trước 60 giây | Kết thúc tại `normal_end_event`, không tạo escalation | Tasklist không còn task active; không ghi nhận escalation | `PASS` |
| TC-D4-02 | `D4-TIMEOUT-PROOF-001` | Để `handle_request_task` chờ quá 60 giây | Task gốc bị hủy, `escalation_review_task` xuất hiện | REST trả `taskDefinitionKey=escalation_review_task`; sau complete, task count = 0 và runtime query = `[]` | `PASS` |
